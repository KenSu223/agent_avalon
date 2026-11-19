# Claude backend for PaperOrchestra (added for this project; not part of upstream).
#
# Every LLM call in PaperOrchestra goes through utils/gemini_utils.py. When the
# requested model name starts with "claude", gemini_utils dispatches here and the
# call is served by the Claude Code CLI in headless mode:
#
#   claude -p --safe-mode --model <model> --effort <effort> --system-prompt <sys>
#          --tools <none | Read | WebSearch,WebFetch> --output-format json
#
# --safe-mode disables CLAUDE.md, skills, plugins, hooks and MCP servers, and the
# subprocess runs in an empty working directory, so the agent sees nothing except
# the prompt PaperOrchestra builds (no project files, no drafts).
#
# Mapping of upstream Gemini features:
#   * text parts            -> prompt text (order preserved)
#   * inline images / PDFs  -> written to a per-call temp dir; the prompt points the
#                              model at the file and the Read tool is enabled
#   * google_search tool    -> Claude WebSearch + WebFetch tools
#   * system_instruction    -> --system-prompt
#   * temperature           -> not supported by the CLI; ignored (logged)
#   * image generation      -> diagrams are rendered from model-written matplotlib
#                              code (see generate_diagram_with_claude)

import base64
import io
import json
import mimetypes
import os
import re
import shutil
import subprocess
import tempfile
import threading
import time
import uuid
from datetime import datetime

CLAUDE_BIN = os.environ.get("PO_CLAUDE_BIN", "claude")
CLAUDE_EFFORT = os.environ.get("PO_CLAUDE_EFFORT", "xhigh")
CLAUDE_MAX_PARALLEL = int(os.environ.get("PO_CLAUDE_MAX_PARALLEL", "6"))
CLAUDE_TIMEOUT_SEC = int(os.environ.get("PO_CLAUDE_TIMEOUT_SEC", "5400"))
CLAUDE_MAX_OUTPUT_TOKENS = os.environ.get("PO_CLAUDE_MAX_OUTPUT_TOKENS", "128000")
CALL_LOG_DIR = os.environ.get("PO_CALL_LOG_DIR", "")
NEUTRAL_CWD = os.environ.get("PO_CLAUDE_CWD", "")

DEFAULT_SYSTEM_PROMPT = (
    "You are an expert AI research assistant working inside an automated paper-writing "
    "pipeline. Follow the user's instructions exactly and return output in exactly the "
    "format requested (e.g. a ```json``` or ```latex``` block when asked). Do not ask "
    "clarifying questions; make the best decision from the provided materials."
)

WEB_SEARCH_NOTE = (
    "\n\nTOOLS: You have a WebSearch tool and a WebFetch tool. Wherever these instructions "
    "mention 'Google Search', use WebSearch (and WebFetch to open a result page when you "
    "need to confirm an exact title, author list or year). Only report papers you have "
    "confirmed exist."
)

ATTACHMENT_NOTE = (
    "\n\nTOOLS: Some inputs are attached as files (images or PDFs). Each attachment is "
    "referenced in the prompt by its absolute path. Use the Read tool to open EVERY "
    "attached file before answering; treat them as if they had been shown inline."
)

_semaphore = threading.Semaphore(CLAUDE_MAX_PARALLEL)
_log_lock = threading.Lock()

# Live-call gate (used to freeze a figure at its last recorded version): while
# live_gate.frozen is True in the current thread, a call that cannot be served
# from the replay pool raises FrozenLiveCall instead of contacting the model.
live_gate = threading.local()


class FrozenLiveCall(Exception):
    pass

LIMIT_MAX_WAIT_SEC = int(os.environ.get("PO_LIMIT_MAX_WAIT_SEC", str(24 * 3600)))
_LIMIT_RE = re.compile(
    r"usage limit|limit reached|hit your (?:usage )?limit|limit will reset|resets? at|"
    r"rate[_ ]limit|too many requests|\b429\b|overloaded|\b529\b", re.I)
_RESET_EPOCH_RE = re.compile(r"\|\s*(\d{10})\b")
_RESET_CLOCK_RE = re.compile(r"reset[s]?\s*(?:at\s*)?(\d{1,2})(?::(\d{2}))?\s*([ap]\.?m\.?)", re.I)


def _limit_wait_seconds(text: str):
    """Seconds to wait if `text` is a usage-limit/overload error, else None."""
    if not text or not _LIMIT_RE.search(text):
        return None
    now = time.time()
    m = _RESET_EPOCH_RE.search(text)
    if m and int(m.group(1)) > now:
        return int(m.group(1)) - now + 90
    m = _RESET_CLOCK_RE.search(text)
    if m:
        hour = int(m.group(1)) % 12 + (12 if m.group(3).lower().startswith("p") else 0)
        minute = int(m.group(2) or 0)
        t = datetime.now().replace(hour=hour, minute=minute, second=0, microsecond=0)
        if t.timestamp() <= now:
            t = t.fromtimestamp(t.timestamp() + 86400)
        return t.timestamp() - now + 90
    if re.search(r"usage limit|limit reached|hit your|limit will reset", text, re.I):
        return 600   # subscription limit without a parseable time: poll every 10 min
    return 120       # transient rate limit / overload

# ---------------------------------------------------------------------------
# Replay cache (resume support). PO_REPLAY_DIRS lists call-log directories of an
# earlier run. Each logged, successful response is served at most ONCE for an
# identical request (same model, effort, tools, system prompt and prompt), so a
# restarted run re-uses finished work without spending new calls, and the
# pipeline's own outer retry loop still gets fresh answers. Calls that attach
# files (images/PDFs) are keyed on their text with attachment paths normalised;
# in this pipeline that text always changes when the attachment changes (the
# figure description or paper source is part of the prompt).
# ---------------------------------------------------------------------------
import hashlib

_replay_lock = threading.Lock()
_replay_pool = None


_ATTACH_RE = re.compile(r"/\S*?po_attach_[^/\s]+/")


def _request_key(model, effort, tools, system_prompt, prompt):
    # Attachment temp-dir paths differ between runs; normalise them so a call
    # with the same text and the same attachment slots maps to the same key.
    prompt = _ATTACH_RE.sub("<ATTACH>/", prompt)
    h = hashlib.sha256()
    for part in (model, effort, tools or "", system_prompt or "", prompt):
        h.update(part.encode("utf-8", errors="replace"))
        h.update(b"\x00")
    return h.hexdigest()


_FRAG_RE = re.compile(r"[\[\]{},\n]")


def _bag_key(model, effort, tools, system_prompt, prompt):
    # Order-insensitive fallback key. Literature enrichment runs in parallel, so
    # the collected-paper list (and the bib built from it) can come out in a
    # different order after a restart. The prompt then differs only by a
    # permutation of list/bib entries; splitting on JSON/BibTeX delimiters and
    # sorting the fragments maps such permutations to the same key, while any
    # change of content still changes it.
    prompt = _ATTACH_RE.sub("<ATTACH>/", prompt)
    frags = sorted(f.strip() for f in _FRAG_RE.split(prompt) if f.strip())
    return _request_key(model, effort, tools, system_prompt, "\x01".join(frags))


_FENCE_LINE_RE = re.compile(r"^[ \t]*```([A-Za-z0-9_+-]*)[ \t]*$")
_GLUED_OPEN_RE = re.compile(r"^(.*\S)```([A-Za-z0-9_+-]+)[ \t]*$")


def _merge_reopened_fences(text: str) -> str:
    """Repair an answer that was split by the output-token cap. Claude Code
    continues in a new message, and the model often re-opens the code block
    instead of continuing it: a second ```latex line inside the open block,
    sometimes glued to the cut-off line ("...the 12-system CPA```latex"), or a
    close immediately followed by a re-open of the same language. Parsers then
    stop at the second fence and see a truncated block. This merges such
    pieces back into one block. Used only for answers stitched from several
    messages (see run_claude / replay)."""
    out, open_lang, pending_close = [], None, None   # pending_close: (index, lang)
    for line in text.split("\n"):
        m = _FENCE_LINE_RE.match(line)
        g = None if m else _GLUED_OPEN_RE.match(line)
        if g and open_lang is not None:
            out.append(g.group(1))        # keep the cut-off text, drop the fence
            pending_close = None
            continue
        if m:
            lang = m.group(1)
            if lang:
                if open_lang is not None:
                    continue              # re-opened while open: merge
                if pending_close is not None and pending_close[1] == lang:
                    del out[pending_close[0]:]   # drop the close and blank lines after it
                    open_lang, pending_close = lang, None
                    continue
                open_lang = lang
                out.append(line)
                continue
            if open_lang is not None:     # closing fence
                out.append(line)
                pending_close = (len(out) - 1, open_lang)
                open_lang = None
                continue
            open_lang = ""                # bare opening fence
            out.append(line)
            continue
        out.append(line)
        if line.strip():
            pending_close = None
    return "\n".join(out)


def _take_replay(model, effort, tools, system_prompt, prompt):
    """Serve a logged answer: exact match first (oldest first), else the most
    recent unused answer whose prompt is a reordering of this one."""
    pool, bags = _load_replay_pool(), _replay_bags
    for rec in pool.get(_request_key(model, effort, tools, system_prompt, prompt), []):
        if not rec["used"]:
            rec["used"] = True
            return rec["response"]
    for rec in reversed(bags.get(_bag_key(model, effort, tools, system_prompt, prompt), [])):
        if not rec["used"]:
            rec["used"] = True
            print(f"[claude_utils] replay (order-insensitive match): {rec['file']}")
            return rec["response"]
    return None


_replay_bags = {}


def _load_replay_pool():
    global _replay_pool
    if _replay_pool is not None:
        return _replay_pool
    pool = {}
    dirs = [d for d in os.environ.get("PO_REPLAY_DIRS", "").split(",") if d.strip()]
    files = []
    for d in dirs:
        if os.path.isdir(d):
            files += [os.path.join(d, f) for f in os.listdir(d)
                      if f.endswith(".json") and f[:2].isdigit()]
    for f in sorted(files):  # chronological (call ids start with a timestamp)
        try:
            rec = json.load(open(f, encoding="utf-8"))
        except Exception:
            continue
        if rec.get("is_error") or rec.get("replayed") or not (rec.get("response") or "").strip():
            continue  # replayed copies are skipped so each original answer is served once
        args = (rec.get("model", ""), rec.get("effort", ""), rec.get("tools", ""),
                rec.get("system_prompt", ""), rec.get("prompt", ""))
        resp = rec["response"]
        if (rec.get("stitched_turns") or 0) > 1:
            resp = _merge_reopened_fences(resp)   # repair answers logged before the fix
        entry = {"response": resp, "used": False, "file": os.path.basename(f)}
        pool.setdefault(_request_key(*args), []).append(entry)
        _replay_bags.setdefault(_bag_key(*args), []).append(entry)
    _replay_pool = pool
    if dirs:
        print(f"[claude_utils] replay pool: {sum(len(v) for v in pool.values())} responses from {len(files)} logs")
    return pool


def is_claude_model(model_name) -> bool:
    return isinstance(model_name, str) and model_name.lower().startswith("claude")


def _neutral_cwd() -> str:
    global NEUTRAL_CWD
    if not NEUTRAL_CWD:
        NEUTRAL_CWD = tempfile.mkdtemp(prefix="po_claude_cwd_")
    os.makedirs(NEUTRAL_CWD, exist_ok=True)
    return NEUTRAL_CWD


def _flatten(contents):
    if contents is None:
        return []
    if isinstance(contents, (str, bytes)):
        return [contents]
    if isinstance(contents, (list, tuple)):
        out = []
        for c in contents:
            out.extend(_flatten(c))
        return out
    parts = getattr(contents, "parts", None)  # google.genai types.Content
    if parts is not None and not hasattr(contents, "inline_data"):
        return _flatten(list(parts))
    return [contents]


def _ext_for_mime(mime: str) -> str:
    if not mime:
        return ".bin"
    if mime == "image/jpeg":
        return ".jpg"
    if mime == "application/pdf":
        return ".pdf"
    return mimetypes.guess_extension(mime) or ".bin"


def _sniff_mime(data: bytes, declared: str) -> str:
    # Upstream sometimes labels JPEGs as image/png; use the real type so Read works.
    if data[:4] == b"%PDF":
        return "application/pdf"
    if data[:3] == b"\xff\xd8\xff":
        return "image/jpeg"
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return "image/png"
    return declared or "application/octet-stream"


def contents_to_prompt(contents, attach_dir):
    """Converts Gemini-style contents into (prompt_text, attachment_paths)."""
    chunks, attachments = [], []
    for item in _flatten(contents):
        if isinstance(item, str):
            chunks.append(item)
            continue
        if isinstance(item, bytes):
            item_text = item.decode("utf-8", errors="replace")
            chunks.append(item_text)
            continue
        text = getattr(item, "text", None)
        inline = getattr(item, "inline_data", None)
        if text:
            chunks.append(text)
        elif inline is not None and getattr(inline, "data", None):
            data = inline.data
            if isinstance(data, str):
                data = base64.b64decode(data)
            mime = _sniff_mime(data, getattr(inline, "mime_type", ""))
            idx = len(attachments) + 1
            path = os.path.join(attach_dir, f"attachment_{idx}{_ext_for_mime(mime)}")
            with open(path, "wb") as fh:
                fh.write(data)
            attachments.append(path)
            kind = "PDF document" if mime == "application/pdf" else "image"
            chunks.append(
                f"[ATTACHMENT {idx}: {kind} at {path} -- open it with the Read tool]"
            )
        else:
            chunks.append(str(item))
    return "\n\n".join(chunks), attachments


def _wants_web_search(generation_configs) -> bool:
    for tool in (generation_configs or {}).get("tools", []) or []:
        if getattr(tool, "google_search", None) is not None:
            return True
        if isinstance(tool, dict) and ("google_search" in tool or "web_search" in tool):
            return True
    return False


def _log_call(record: dict, prompt: str, system_prompt: str, response: str):
    if not CALL_LOG_DIR:
        return
    os.makedirs(CALL_LOG_DIR, exist_ok=True)
    call_id = record["call_id"]
    with open(os.path.join(CALL_LOG_DIR, f"{call_id}.json"), "w", encoding="utf-8") as fh:
        json.dump(
            {**record, "system_prompt": system_prompt, "prompt": prompt, "response": response},
            fh,
            indent=1,
            ensure_ascii=False,
        )
    with _log_lock:
        with open(os.path.join(CALL_LOG_DIR, "calls.jsonl"), "a", encoding="utf-8") as fh:
            fh.write(json.dumps(record, ensure_ascii=False) + "\n")


def _child_env():
    env = dict(os.environ)
    env["CLAUDE_CODE_MAX_OUTPUT_TOKENS"] = str(CLAUDE_MAX_OUTPUT_TOKENS)
    # Do not let the nested CLI think it is a child of the desktop session.
    for k in list(env):
        if k.startswith("CLAUDE_CODE_") and k not in (
            "CLAUDE_CODE_MAX_OUTPUT_TOKENS", "CLAUDE_CODE_OAUTH_TOKEN"):
            env.pop(k, None)
    env.pop("CLAUDECODE", None)
    return env


# ---------------------------------------------------------------------------
# Availability probe. The wording of usage-limit errors differs across Claude
# Code versions ("usage limit reached", "spend limit reached · resets ...",
# "Out of usage credits", "rate limited", ...), so we do NOT rely on parsing it.
# After ANY failed call we send a tiny probe to the same model: if the probe
# fails too, the account/API is unavailable and we poll until it answers again
# (e.g. after the 5-hour window resets), then re-issue the original call. A
# parseable reset time is only used to sleep closer to the reset before polling.
# ---------------------------------------------------------------------------
PROBE_INTERVAL_SEC = int(os.environ.get("PO_PROBE_INTERVAL_SEC", "300"))
_probe_lock = threading.Lock()
_last_probe_ok = [0.0]


def probe_api(model_name: str):
    """Returns (ok, message) for a minimal request to `model_name`."""
    cmd = [CLAUDE_BIN, "-p", "--safe-mode", "--model", model_name, "--effort", "low",
           "--system-prompt", "Reply with exactly the word OK.", "--output-format", "json",
           "--no-session-persistence", "--tools", ""]
    try:
        proc = subprocess.run(cmd, input="Reply with exactly the word OK.", capture_output=True,
                              text=True, timeout=180, cwd=_neutral_cwd(), env=_child_env())
    except Exception as e:  # noqa: BLE001
        return False, f"probe exception: {e}"
    data = None
    for line in reversed(proc.stdout.strip().splitlines()):
        try:
            data = json.loads(line)
            break
        except json.JSONDecodeError:
            continue
    if not data:
        return False, (proc.stderr or proc.stdout)[-300:]
    ok = (not data.get("is_error")) and "OK" in (data.get("result") or "").upper()
    return ok, (data.get("result") or "")[-300:]


def wait_until_api_available(model_name: str, label: str = "", hint_text: str = "") -> float:
    """Blocks until a probe succeeds. Returns seconds waited. Thread-safe: one
    thread polls while the others wait for it."""
    with _probe_lock:
        if time.time() - _last_probe_ok[0] < 90:
            return 0.0
        waited = 0.0
        first = _limit_wait_seconds(hint_text) if hint_text else None
        if first and first > PROBE_INTERVAL_SEC:
            # Sleep to just before the announced reset, then poll.
            first = max(first - 300, 0)
            _note_wait(label, first, hint_text)
            time.sleep(first)
            waited += first
        while True:
            ok, msg = probe_api(model_name)
            if ok:
                _last_probe_ok[0] = time.time()
                if waited:
                    print(f"[claude_utils] API available again after {waited/60:.0f} min; resuming")
                return waited
            if waited >= LIMIT_MAX_WAIT_SEC:
                raise RuntimeError(f"Claude API unavailable for {waited/3600:.1f} h; last: {msg}")
            _note_wait(label, PROBE_INTERVAL_SEC, msg)
            time.sleep(PROBE_INTERVAL_SEC)
            waited += PROBE_INTERVAL_SEC


def _note_wait(label, seconds, message):
    resume_at = datetime.fromtimestamp(time.time() + seconds).strftime("%H:%M")
    print(f"[claude_utils] Claude unavailable ({label}): {str(message)[-160:]!r}; "
          f"next check in {seconds/60:.0f} min (~{resume_at})")
    if CALL_LOG_DIR:
        os.makedirs(CALL_LOG_DIR, exist_ok=True)
        with _log_lock:
            with open(os.path.join(CALL_LOG_DIR, "limit_waits.jsonl"), "a") as fh:
                fh.write(json.dumps({"time": datetime.now().isoformat(timespec="seconds"),
                                     "label": label, "wait_sec": seconds,
                                     "message": str(message)[-300:]}) + "\n")


def run_claude(prompt: str, model_name: str, system_prompt: str = None,
               tools: str = "", add_dirs=None, label: str = "") -> str:
    """Runs one headless Claude Code call and returns the final text."""
    sys_prompt = system_prompt or DEFAULT_SYSTEM_PROMPT
    if tools and "WebSearch" in tools:
        sys_prompt = sys_prompt + WEB_SEARCH_NOTE
    if tools and "Read" in tools:
        sys_prompt = sys_prompt + ATTACHMENT_NOTE

    cmd = [
        CLAUDE_BIN, "-p", "--safe-mode",
        "--model", model_name,
        "--effort", CLAUDE_EFFORT,
        "--system-prompt", sys_prompt,
        "--output-format", "stream-json", "--verbose",
        "--no-session-persistence",
        "--tools", tools or "",
    ]
    if tools:
        cmd += ["--allowedTools", tools]
    for d in add_dirs or []:
        cmd += ["--add-dir", d]

    env = _child_env()

    call_id = datetime.now().strftime("%Y%m%d_%H%M%S_") + uuid.uuid4().hex[:8]
    if True:
        with _replay_lock:
            replayed = _take_replay(model_name, CLAUDE_EFFORT, tools or "", sys_prompt, prompt)
        if replayed is not None:
            _log_call({"call_id": call_id, "label": label, "model": model_name,
                       "effort": CLAUDE_EFFORT, "tools": tools, "replayed": True,
                       "is_error": False, "prompt_chars": len(prompt)},
                      prompt, sys_prompt, replayed)
            return replayed
    if getattr(live_gate, "frozen", False):
        raise FrozenLiveCall(label)
    waited_total = 0.0
    while True:
        t0 = time.time()
        timed_out = False
        with _semaphore:
            try:
                proc = subprocess.run(
                    cmd, input=prompt, capture_output=True, text=True,
                    timeout=CLAUDE_TIMEOUT_SEC, cwd=_neutral_cwd(), env=env,
                )
            except subprocess.TimeoutExpired as e:
                timed_out = True
                proc = subprocess.CompletedProcess(cmd, -9, stdout=(e.stdout or b"").decode("utf-8", "replace")
                                                   if isinstance(e.stdout, bytes) else (e.stdout or ""),
                                                   stderr=f"timeout after {CLAUDE_TIMEOUT_SEC}s")
        elapsed = time.time() - t0

        # stream-json: one JSON event per line. Collect the text of every assistant
        # message (in order) and keep the final "result" event for metadata. If the
        # model hits the output-token cap, Claude Code continues in a new turn and the
        # "result" field only holds that last segment; for tool-free calls we
        # therefore return the concatenation of all assistant text instead.
        data, texts, seen = None, [], set()
        msgs, by_id = [], {}   # assistant messages in order: {"texts": [...], "tool": bool}
        for line in proc.stdout.splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                ev = json.loads(line)
            except json.JSONDecodeError:
                continue
            if ev.get("type") == "assistant":
                msg = ev.get("message") or {}
                mid = msg.get("id") or f"_anon{len(msgs)}"
                if mid not in by_id:
                    by_id[mid] = {"texts": [], "tool": False}
                    msgs.append(by_id[mid])
                for bi, block in enumerate(msg.get("content") or []):
                    if block.get("type") == "tool_use":
                        by_id[mid]["tool"] = True
                    if block.get("type") == "text" and block.get("text"):
                        key = (msg.get("id"), bi, block["text"][:64], len(block["text"]))
                        if key not in seen:
                            seen.add(key)
                            texts.append(block["text"])
                            by_id[mid]["texts"].append(block["text"])
            elif ev.get("type") == "result":
                data = ev
        # Final answer = the trailing run of assistant messages with no tool call in
        # between. When the model hits the output-token cap, Claude Code continues
        # in a new message, so the answer is split across that run (the CLI's
        # "result" only holds the last piece). Text written before a tool call
        # (e.g. "let me open the attachment") is not part of the answer.
        tail_run = []
        for m in reversed(msgs):
            if m["tool"] and tail_run:
                break
            if m["tool"]:
                continue  # trailing tool-only message (should not happen)
            tail_run.insert(0, "".join(m["texts"]))
        tail_run = [t for t in tail_run if t]

        failed = timed_out or data is None or data.get("is_error") or not (data.get("result") or texts)
        if not failed:
            break
        # Any failure: is Claude itself unavailable (usage limit, outage, auth)?
        # If a probe succeeds, this was an ordinary error -> raise below (normal retries).
        hint = ((data or {}).get("result") or "") + "\n" + (proc.stderr or "")
        ok, _ = probe_api(model_name)
        if ok:
            break
        waited_total += wait_until_api_available(model_name, label, hint)
        # loop: re-issue exactly the same call

    record = {
        "call_id": call_id,
        "label": label,
        "model": model_name,
        "effort": CLAUDE_EFFORT,
        "tools": tools,
        "returncode": proc.returncode,
        "elapsed_sec": round(elapsed, 1),
        "prompt_chars": len(prompt),
    }
    if data is None:
        record["error"] = f"no result event; stderr={proc.stderr[-2000:]}"
        _log_call(record, prompt, sys_prompt, proc.stdout[-5000:])
        raise RuntimeError(f"Claude CLI returned unparseable output: {proc.stderr[-1000:]}")

    record.update({
        "is_error": data.get("is_error"),
        "num_turns": data.get("num_turns"),
        "total_cost_usd": data.get("total_cost_usd"),
        "usage": data.get("usage"),
        "model_usage": data.get("modelUsage"),
        "stop_reason": data.get("stop_reason"),
    })
    result = data.get("result") or ""
    if len(tail_run) > 1:
        result = _merge_reopened_fences("".join(tail_run))
        record["stitched_turns"] = len(tail_run)
    elif not result and texts:
        result = texts[-1]
    if (data.get("num_turns") or 0) > 1 and CALL_LOG_DIR:
        # keep the raw event stream of multi-turn calls so an answer can be
        # recovered later without re-running the call
        try:
            os.makedirs(os.path.join(CALL_LOG_DIR, "streams"), exist_ok=True)
            with open(os.path.join(CALL_LOG_DIR, "streams", call_id + ".jsonl"), "w") as fh:
                fh.write(proc.stdout)
        except Exception:
            pass
    _log_call(record, prompt, sys_prompt, result)
    if data.get("is_error") or not result.strip():
        raise RuntimeError(f"Claude CLI error: {result[:1000] or proc.stderr[-1000:]}")
    return result


def call_claude_with_contents(contents, model_name, max_retries=5, base_interval_sec=5,
                              result_parsing_func=None, generation_configs=None,
                              check_parsed_response_not_none=True):
    """Drop-in replacement for gemini_utils.call_gemini_with_contents."""
    generation_configs = dict(generation_configs or {})
    system_prompt = generation_configs.get("system_instruction")
    web = _wants_web_search(generation_configs)

    raw_response, parsed_response = None, None
    for attempt in range(max_retries):
        attach_dir = tempfile.mkdtemp(prefix="po_attach_")
        try:
            prompt, attachments = contents_to_prompt(contents, attach_dir)
            tools = []
            if web:
                tools += ["WebSearch", "WebFetch"]
            if attachments:
                tools += ["Read"]
            raw_response = run_claude(
                prompt=prompt,
                model_name=model_name,
                system_prompt=system_prompt,
                tools=",".join(tools),
                add_dirs=[attach_dir] if attachments else None,
                label=getattr(result_parsing_func, "__name__", "call"),
            )
            parsed_response = (
                result_parsing_func(raw_response) if result_parsing_func else raw_response
            )
            if check_parsed_response_not_none:
                assert parsed_response is not None, (
                    f"Parsed response is None, raw response:\n{raw_response[:3000]}"
                )
            return {"raw_response": raw_response, "parsed_response": parsed_response}
        except FrozenLiveCall:
            raise
        except Exception as e:  # noqa: BLE001
            print(f"Warning: Claude call failed on attempt {attempt + 1}/{max_retries}: {e}")
            if attempt + 1 == max_retries:
                raise
            delay = base_interval_sec * (2 ** attempt)
            time.sleep(delay)
        finally:
            shutil.rmtree(attach_dir, ignore_errors=True)
    return {"raw_response": raw_response, "parsed_response": parsed_response}


# ---------------------------------------------------------------------------
# Diagram rendering (replacement for Gemini image generation)
# ---------------------------------------------------------------------------

DIAGRAM_CODE_SYSTEM_PROMPT = (
    "You are an expert scientific illustrator who draws publication-quality method "
    "diagrams for NLP/ML papers using Python and matplotlib only (matplotlib.patches, "
    "FancyBboxPatch, FancyArrowPatch, annotate). You write a single self-contained "
    "script. Requirements: clean flat style, consistent muted colour palette, readable "
    "font sizes (>= 9 pt at the final size), no overlapping text or arrows, no figure "
    "title, axes hidden (ax.axis('off')), and the figure size must match the requested "
    "aspect ratio. Do NOT call plt.show() or plt.savefig(); the caller saves the figure."
)


def _extract_python_code(code_text: str) -> str:
    """Return the program from a model answer. Long answers can hit the output
    cap; the model then continues in a new turn and often re-opens a fresh
    ```python fence, so one program arrives as several consecutive fenced
    pieces. Taking only the first piece drops most of the program (it then
    defines helpers but draws nothing). We keep everything between the first
    opening fence and the last fence, and delete the fence lines themselves."""
    start = re.search(r"```(?:python|py)?[ \t]*\n", code_text)
    if not start:
        return code_text.strip()
    body = code_text[start.end():]
    end = body.rfind("```")
    if end != -1:
        body = body[:end]
    body = re.sub(r"(?m)^[ \t]*```(?:python|py)?[ \t]*$\n?", "", body)
    # a fence glued to the end of a code line ("...z=z)```python")
    body = re.sub(r"```(?:python|py)?", "\n", body)
    return body.strip()


def _exec_matplotlib_code(code_text: str):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    code = _extract_python_code(code_text)
    code = code.replace("plt.show()", "")
    plt.close("all")
    plt.rcdefaults()
    try:
        exec(code, {"__name__": "__po_diagram__"})  # noqa: S102 (model-written plot code)
        if not plt.get_fignums():
            return None
        buf = io.BytesIO()
        plt.savefig(buf, format="jpeg", bbox_inches="tight", dpi=300)
        plt.close("all")
        return base64.b64encode(buf.getvalue()).decode("utf-8")
    except Exception as e:  # noqa: BLE001
        print(f"Error executing diagram code: {e}")
        plt.close("all")
        return None


_exec_lock = threading.Lock()  # matplotlib's pyplot state is global


def generate_diagram_with_claude(model_name, prompt, aspect_ratio="16:9",
                                 generation_configs=None, max_retries=3):
    """Renders a diagram by asking Claude for matplotlib code and executing it."""
    style_brief = (generation_configs or {}).get("system_instruction", "")
    user_prompt = (
        f"Draw the following diagram. Target aspect ratio (width:height) = {aspect_ratio}.\n\n"
        f"{prompt}\n\n"
        + (f"Additional visual guidance from the art director:\n{style_brief}\n\n" if style_brief else "")
        + "Return only the Python code in a ```python``` block."
    )
    for attempt in range(max_retries):
        try:
            code_text = run_claude(
                prompt=user_prompt,
                model_name=model_name,
                system_prompt=DIAGRAM_CODE_SYSTEM_PROMPT,
                tools="",
                label="diagram_code",
            )
            with _exec_lock:
                img = _exec_matplotlib_code(code_text)
            if img:
                return img
            user_prompt += "\n\nThe previous script failed to produce a figure. Fix it."
        except FrozenLiveCall:
            raise
        except Exception as e:  # noqa: BLE001
            print(f"Warning: Claude diagram generation failed ({attempt + 1}/{max_retries}): {e}")
    return None
