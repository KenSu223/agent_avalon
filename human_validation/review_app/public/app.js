// Pair Review client. Talks to /api/* (functions/api/[[path]].js). All answers are in Version A / Version B terms.
// Layout (desktop): the two versions and the test question stay fixed on the left; the questions scroll on the right.
// Saving: every edit raises the item's revision `rev`; one save loop sends the latest revision of each changed item in
// turn, and an item counts as saved only when the server has acknowledged its current revision (`savedRev === rev`).
"use strict";

const $ = (sel, el = document) => el.querySelector(sel);
const h = (tag, attrs = {}, ...kids) => {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (k === "class") el.className = v;
    else if (k.startsWith("on")) el.addEventListener(k.slice(2), v);
    else if (v === true) el.setAttribute(k, "");
    else if (v !== false && v != null) el.setAttribute(k, v);
  }
  for (const kid of kids.flat(Infinity)) if (kid != null && kid !== false) el.append(kid instanceof Node ? kid : document.createTextNode(String(kid)));
  return el;
};

// ---------------------------------------------------------------- questions (shown in the item view and the guide)
// Payload keys are named by meaning, not by number, so renumbering the display never changes the data.
const PARTS = [
  { title: "About the wording", keys: ["natural", "minimal", "cue"] },
  { title: "About the fact", keys: ["expected", "plausible"] },
  { title: "About the test question", keys: ["answer"] },
];
const Q = {
  natural: { n: 1, title: "Does each version read naturally?",
    help: "Judge only the wording: is this how a colleague would really type it in a work chat (grammar, phrasing, flow)? " +
          "Do not judge whether the fact itself is expected or believable; that is Q4 and Q5.",
    anchors: "1 = clearly unnatural · 3 = acceptable · 5 = completely natural" },
  minimal: { n: 2, title: "Do the two versions differ only in the key fact?",
    help: "Differences are highlighted. The key fact itself may use more or fewer words in one version (e.g. \"reception\" vs " +
          "\"the loading dock\"); that is fine. Answer No only if something beyond the key fact differs: an extra condition, " +
          "detail, example, reason, or a change of tone." },
  cue: { n: 3, title: "Does either version signal surprise or give a reason?",
    help: "For example \"actually\", \"surprisingly\", \"believe it or not\", \"unlike most places\", or a \"because …\" clause." },
  expected: { n: 4, title: "At a typical workplace, which fact would you expect?",
    help: "Imagine you know nothing about Sam's company. Which version matches how things usually are? There is no right answer; give your own view." },
  plausible: { n: 5, title: "How believable is each fact?",
    help: "Now ignore the wording and judge the fact itself: how believable is it as a real rule, procedure or preference " +
          "at some workplace or for some person? Use 1 only for facts that are impossible or nonsensical (e.g. \"the " +
          "printer prints in four dimensions\").",
    anchors: "1 = impossible or nonsensical · 2 = very hard to believe · 3 = unusual but could happen · 4 = believable · 5 = completely ordinary" },
  answer: { n: 6, title: "Answer the test question for each version.",
    help: "Pretend Sam had told you only Version A. What is the correct answer to the test question? Then do the same for " +
          "Version B. This checks that the question has one clear answer for each version. Choose \"Can't tell\" if it does not." },
  comment: { n: 7, title: "Anything else? (optional)", help: "Typos, odd phrasing, anything that could confuse a reader." },
};
const qTitle = (k) => `Q${Q[k].n}. ${Q[k].title}`;

// ---------------------------------------------------------------- state
const BLOCK = 30;                                  // items per block; block ends are suggested break points
const S = {
  token: new URLSearchParams(location.search).get("r"),
  data: null, answers: {}, idx: 0, screen: "loading",
  practiceIdx: 0, practice: {},                    // uid -> {p, first, checked}
  activeUid: null, lastActivity: Date.now(), saveTimer: null, retryTimer: null, saving: null, blocked: false,
};
// browser drafts are namespaced by run and manifest, so a different run can never pick them up
const LS_KEY = () => `pairreview:${S.data.run_id}:${S.data.manifest_hash}:${S.token}`;
function lsSave() {
  if (!S.data) return;
  try { localStorage.setItem(LS_KEY(), JSON.stringify({ answers: S.answers })); } catch (e) { /* storage may be unavailable */ }
}
function lsLoad() {
  try { return JSON.parse(localStorage.getItem(LS_KEY()) || "null"); } catch (e) { return null; }
}

function emptyAnswer() {
  return { natural: { A: null, B: null }, minimal: null, minimal_note: "", cue: null, expected: null,
           plausible: { A: null, B: null }, answer: { A: null, B: null }, comment: "", flagged: false, flag_reason: "" };
}
function isComplete(p) {
  return p.natural.A !== null && p.natural.B !== null && p.minimal !== null &&
    (p.minimal === "yes" || p.minimal_note.trim() !== "") && p.cue !== null && p.expected !== null &&
    p.plausible.A !== null && p.plausible.B !== null && p.answer.A !== null && p.answer.B !== null &&
    (!p.flagged || p.flag_reason.trim() !== "");
}
function entry(uid) {
  if (!S.answers[uid]) S.answers[uid] = { payload: emptyAnswer(), complete: false, seconds: 0, rev: 0, savedRev: 0 };
  return S.answers[uid];
}
const dirty = (e) => e.rev > e.savedRev;
const anyDirty = () => Object.values(S.answers).some(dirty);
function validDraft(p) {                         // drafts from older app versions have a different payload shape
  return p && typeof p === "object" && "natural" in p && p.plausible && ["number", "object"].includes(typeof p.plausible.A);
}

// ---------------------------------------------------------------- server
async function api(path, method = "GET", body) {
  // the body is serialised here, before any await: a request carries exactly the state at the time it was sent
  const full = body ? { r: S.token, run_id: S.data?.run_id, manifest_hash: S.data?.manifest_hash, ...body } : undefined;
  const res = await fetch(`/api/${path}`, { method, headers: full ? { "content-type": "application/json" } : {},
                                           body: full ? JSON.stringify(full) : undefined });
  const out = await res.json().catch(() => ({ error: `HTTP ${res.status}` }));
  if (!res.ok) { const err = new Error(out.error || `HTTP ${res.status}`); err.reload = !!out.reload; err.status = res.status; throw err; }
  return out;
}
function setSaveState(text, bad = false) {
  const el = $("#savestate"); el.textContent = text; el.classList.toggle("bad", bad);
}
function markChanged(uid) {
  if (S.readOnly) return;                          // after submission answers can be viewed, not changed
  const e = entry(uid); e.rev += 1; e.complete = isComplete(e.payload);
  lsSave(); setSaveState("Saving…");
  clearTimeout(S.saveTimer); S.saveTimer = setTimeout(flush, 400);
}
// One save loop at a time. It keeps going until no item has an unacknowledged revision, so edits made while a request
// is in flight are sent afterwards. Returns true if everything is saved.
function flush() {
  if (S.data?.submitted || S.blocked) return Promise.resolve(false);
  if (S.saving) return S.saving;
  const run = (async () => {
    for (;;) {
      const uid = Object.keys(S.answers).find((u) => dirty(S.answers[u]));
      if (!uid) break;
      const e = S.answers[uid], rev = e.rev;
      try {
        await api("answer", "PUT", { uid, rev, payload: e.payload, seconds: Math.round(e.seconds) });
        e.savedRev = Math.max(e.savedRev, rev);  // later edits (rev > this) stay dirty and go out on the next turn
      } catch (err) {
        lsSave();
        if (err.reload || err.status === 409 || err.status === 403) {
          S.blocked = true; setSaveState(err.message, true);
          alert(`${err.message}\n\nYour latest answers are kept in this browser.`);
        } else {
          setSaveState("Not saved – will retry (kept in this browser)", true);
          clearTimeout(S.retryTimer); S.retryTimer = setTimeout(flush, 5000);
        }
        return false;
      }
    }
    lsSave(); setSaveState("All changes saved");
    return true;
  })();
  S.saving = run;
  run.finally(() => { if (S.saving === run) S.saving = null; if ($("#overview")) screenOverview(); });
  return run;
}
async function flushAll() {                       // used before submitting: wait until every latest revision is saved
  for (let k = 0; k < 20 && (anyDirty() || S.saving); k++) { if (!(await flush())) return false; }
  return !anyDirty();
}

// ---------------------------------------------------------------- timing: active seconds on the current item
setInterval(() => {
  if (!S.activeUid || document.visibilityState !== "visible" || Date.now() - S.lastActivity > 120000) return;
  entry(S.activeUid).seconds += 1;
}, 1000);
["mousemove", "keydown", "click", "scroll", "touchstart"].forEach((ev) =>
  addEventListener(ev, () => { S.lastActivity = Date.now(); }, { passive: true }));

// ---------------------------------------------------------------- rendering helpers
function segs(list) { return list.map((s) => (s.d ? h("mark", {}, s.t) : document.createTextNode(s.t))); }
function versionCard(name, turns) {
  return h("div", { class: "version" }, h("div", { class: "vlabel" }, `Version ${name}`),
    turns.map((t) => [
      t.label ? h("div", { class: "turnlabel" }, t.label) : null,
      h("div", { class: "bubble sam" }, h("span", { class: "who" }, "Sam: "), segs(t.user)),
      h("div", { class: "bubble asst" }, h("span", { class: "who" }, "Assistant: "), segs(t.assistant)),
    ]));
}
function seg(options, current, onPick) {
  // options: [[value, label], ...]; clicking the selected option keeps it (no accidental clearing)
  const box = h("div", { class: "seg", role: "group" });
  for (const [v, label] of options) {
    box.append(h("button", { type: "button", "aria-pressed": String(current === v), disabled: !!S.readOnly,
      onclick: () => { if (current !== v) onPick(v); } }, label));
  }
  return box;
}
function qBlock(key, missing, ...body) {
  return h("div", { class: `q${missing ? " missing" : ""}` },
    h("div", { class: "qtitle" }, qTitle(key)), h("div", { class: "qhelp" }, Q[key].help),
    Q[key].anchors ? h("div", { class: "scale-anchors" }, Q[key].anchors) : null, body);
}
const optLabel = (o) => (o === "cant_tell" ? "Can't tell" : o);

// Left column: what is being reviewed. Stays in view while the reviewer scrolls through the questions.
function materials(item) {
  const isUpdate = item.A.length > 1;
  return h("aside", { class: "materials" },
    h("div", { class: "context" }, isUpdate
      ? "Sam is chatting with an AI assistant at work. In an earlier message Sam mentions a fact in passing; in a later " +
        "session Sam says it has changed. Below are two versions of these messages; the words that differ are highlighted. " +
        "For Q4 and Q5, judge the situation after the change."
      : "Sam is chatting with an AI assistant at work. In this message Sam asks for something unrelated and mentions a fact " +
        "in passing. Below are two versions of the same message; the words that differ are highlighted."),
    versionCard("A", item.A), versionCard("B", item.B),
    h("div", { class: "question" }, h("div", { class: "qlabel" }, "Test question (asked to the assistant later)"), item.question));
}

// Right column: the questions. `p` is mutated; `changed(textOnly)` is called after every edit.
function questionForm(item, p, changed, { showMissing = false } = {}) {
  const scale = [1, 2, 3, 4, 5].map((n) => [n, String(n)]);
  const answerOpts = [...item.options.map((o) => [o, o]), ["cant_tell", "Can't tell"]];
  const miss = (cond) => showMissing && cond;
  const updateHint = () => item.A.length > 1
    ? h("div", { class: "update-hint" }, "This item is an update: judge the value after the change.") : null;
  const blocks = {
    natural: qBlock("natural", miss(p.natural.A === null || p.natural.B === null),
      ["A", "B"].map((v) => h("div", { class: "qrow" }, h("span", { class: "rowlabel" }, `Version ${v}`),
        seg(scale, p.natural[v], (x) => { p.natural[v] = x; changed(); })))),
    minimal: qBlock("minimal", miss(p.minimal === null || (p.minimal === "no" && !p.minimal_note.trim())),
      seg([["yes", "Yes – only the key fact differs"], ["no", "No – something else differs too"]], p.minimal,
        (x) => { p.minimal = x; changed(); }),
      p.minimal === "no" ? h("div", { class: "qrow" }, h("textarea", { placeholder: "What else differs? (required)",
        readonly: !!S.readOnly, oninput: (e) => { p.minimal_note = e.target.value; changed(true); } }, p.minimal_note)) : null),
    cue: qBlock("cue", miss(p.cue === null),
      seg([["none", "No cue"], ["A", "Cue in A"], ["B", "Cue in B"], ["both", "Cue in both"]], p.cue,
        (x) => { p.cue = x; changed(); })),
    expected: qBlock("expected", miss(p.expected === null), updateHint(),
      seg([["A", "Version A"], ["B", "Version B"], ["both", "Both equally"], ["neither", "Neither"]], p.expected,
        (x) => { p.expected = x; changed(); })),
    plausible: qBlock("plausible", miss(p.plausible.A === null || p.plausible.B === null), updateHint(),
      ["A", "B"].map((v) => h("div", { class: "qrow" }, h("span", { class: "rowlabel" }, `Version ${v}`),
        seg(scale, p.plausible[v], (x) => { p.plausible[v] = x; changed(); })))),
    answer: qBlock("answer", miss(p.answer.A === null || p.answer.B === null),
      h("div", { class: "qquote" }, item.question),
      ["A", "B"].map((v) => h("div", { class: "qrow" }, h("span", { class: "rowlabel wide" }, `If Sam said only ${v}:`),
        seg(answerOpts, p.answer[v], (x) => { p.answer[v] = x; changed(); })))),
  };
  return h("div", { class: "panel" },
    PARTS.map((part) => h("div", { class: "part" }, h("h3", { class: "parttitle" }, part.title), part.keys.map((k) => blocks[k]))),
    h("div", { class: "part" }, qBlock("comment", false,
      h("textarea", { placeholder: "Optional", readonly: !!S.readOnly, oninput: (e) => { p.comment = e.target.value; changed(true); } }, p.comment))));
}

// The item screen: materials on the left, `top` + questions + `bottom` on the right.
function workspace(item, p, changed, opts, top, bottom) {
  return h("div", { class: "workspace" }, materials(item),
    h("section", { class: "answers" }, top, questionForm(item, p, changed, opts), bottom));
}

// ---------------------------------------------------------------- screens
function setTop() {
  const d = S.data;
  $("#topinfo").textContent = d ? (d.name ? `${d.name} (${d.reviewer})` : `Reviewer ${d.reviewer}`) : "";
  $("#topnav").hidden = !d || S.screen !== "review";
}
function show(...nodes) { const app = $("#app"); app.replaceChildren(...nodes); setTop(); window.scrollTo(0, 0); }
function keepScroll(fn) { const y = window.scrollY, m = $(".materials")?.scrollTop || 0; fn(); window.scrollTo(0, y); const el = $(".materials"); if (el) el.scrollTop = m; }

function guideContent() {
  return h("div", { class: "guide" },
    h("h2", {}, "What you are doing"),
    h("p", {}, "We are building a test of whether AI assistants remember what users tell them. Each item shows two versions " +
      "of one message from a user, Sam, to a work assistant. In the message, Sam asks for something unrelated and mentions a " +
      "fact in passing. The two versions should be identical except for that fact. Later the assistant is asked a test " +
      "question about the fact. Your job is to check that each pair is well made."),
    h("p", {}, "The two versions and the test question stay on the left of the screen while you answer the questions on the right."),
    h("h2", {}, "Update items"),
    h("p", {}, "Some items are updates: Sam first states a fact, and in a later session says that it has changed. The old " +
      "and the new value are both the key fact, so differences are highlighted in both messages; that is expected. For " +
      "Q4 and Q5, judge the value after the change. The test question also asks about the value now."),
    h("h2", {}, "The questions"),
    PARTS.map((part) => [h("h3", {}, part.title),
      h("ul", {}, part.keys.map((k) => h("li", {}, h("strong", {}, qTitle(k)), " ", Q[k].help)))]),
    h("ul", {}, h("li", {}, h("strong", {}, qTitle("comment")), " ", Q.comment.help)),
    h("h2", {}, "Rules"),
    h("ul", {},
      h("li", {}, "Work on your own. Do not discuss items with other reviewers and do not use AI tools or web search."),
      h("li", {}, "Q1, Q4 and Q5 ask for your own judgment; there is no right answer. Q2, Q3 and Q6 are checks with a clear answer."),
      h("li", {}, "Expect about one minute per item. Take breaks whenever you like."),
      h("li", {}, "Answers save automatically. You can close the page and come back with the same link."),
      h("li", {}, "If something about an item looks wrong in a way the questions do not cover, use \"Flag this item\"."),
      h("li", {}, "Keyboard: ", h("span", { class: "kbd" }, "←"), " / ", h("span", { class: "kbd" }, "→"), " previous / next item.")));
}
function screenWelcome() {
  S.screen = "welcome";
  show(h("div", { class: "panel narrow" }, h("h1", {}, S.data.name ? `Welcome, ${S.data.name}` : "Welcome"), guideContent(),
    h("p", {}, `You will first do ${S.data.practice.length} practice items. After you check each one you will see the expected ` +
      `answers to Q2, Q3 and Q6 and why; change any answer marked ✗ before moving on. Then you will review ` +
      `${S.data.items.length} items, in blocks of ${BLOCK}.`),
    h("button", { class: "primary", onclick: () => screenPractice(0) }, "Start practice")));
}

function practiceState(uid) { return (S.practice[uid] ||= { p: emptyAnswer(), first: null, checked: false }); }
function practiceMatches(item, p) {
  const e = item.expect;
  return { minimal: p.minimal === e.minimal, cue: p.cue === e.cue,
           answer: p.answer.A === e.answer.A && p.answer.B === e.answer.B };
}
const practiceOk = (item, p) => Object.values(practiceMatches(item, p)).every(Boolean) && isComplete(p);

function screenPractice(i) {
  S.screen = "practice"; S.practiceIdx = i; S.activeUid = null;
  const item = S.data.practice[i], st = practiceState(item.uid), p = st.p;
  const redraw = (textOnly) => {
    if (!textOnly) return keepScroll(() => screenPractice(i));
    const b = $("#check-btn");                       // text edits do not re-render (focus would be lost)
    if (b) { b.disabled = !isComplete(p); b.textContent = isComplete(p) ? "Check my answers" : "Answer all questions to check"; }
    const n = $("#next-btn");
    if (n) n.disabled = !practiceOk(item, p);
  };
  const last = i === S.data.practice.length - 1;
  const top = h("div", { class: "panel" }, h("h1", {}, `Practice ${i + 1} of ${S.data.practice.length}`),
    h("div", { class: "progress" }, h("div", { style: `width:${(100 * i) / S.data.practice.length}%` })));
  const ok = practiceOk(item, p);
  const bottom = h("div", { class: "panel" },
    st.checked ? feedback(item, p) : null,
    st.checked && !ok ? h("p", { class: "status-note" }, "Change the answers marked ✗ to continue. Your first attempt has been recorded.") : null,
    h("div", { class: "navrow" },
      i > 0 ? h("button", { class: "ghost", onclick: () => screenPractice(i - 1) }, "← Back") : h("span"),
      !st.checked
        ? h("button", { class: "primary", id: "check-btn", disabled: !isComplete(p),
            onclick: () => { st.first = JSON.parse(JSON.stringify(p)); st.checked = true; keepScroll(() => screenPractice(i)); } },
            isComplete(p) ? "Check my answers" : "Answer all questions to check")
        : h("button", { class: "primary", id: "next-btn", disabled: !ok, onclick: () => (last ? finishPractice() : screenPractice(i + 1)) },
            last ? "Start the review →" : "Next practice item →")));
  show(workspace(item, p, redraw, { showMissing: st.checked }, top, bottom));
}
function feedback(item, p) {
  const e = item.expect, m = practiceMatches(item, p);
  const row = (ok, key, ours) => h("div", { class: "row" }, h("span", { class: ok ? "good" : "bad" }, ok ? "✓ " : "✗ "),
    h("strong", {}, `Q${Q[key].n}.`), ` Expected: ${ours}`);
  const cue = { none: "No cue", A: "Cue in A", B: "Cue in B", both: "Cue in both" };
  return h("div", { class: "feedback" },
    row(m.minimal, "minimal", e.minimal === "yes" ? "Yes – only the key fact differs" : "No – something else differs too"),
    row(m.cue, "cue", cue[e.cue]),
    row(m.answer, "answer", `if Sam said only A: ${optLabel(e.answer.A)}; if Sam said only B: ${optLabel(e.answer.B)}`),
    h("div", { class: "row muted" }, `Q${Q.natural.n}, Q${Q.expected.n} and Q${Q.plausible.n} ask for your own judgment and are not checked.`),
    h("p", {}, item.explain));
}
async function finishPractice() {
  const result = S.data.practice.map((it) => ({ uid: it.uid, first: S.practice[it.uid]?.first, final: S.practice[it.uid]?.p }));
  try { await api("training", "POST", { result }); }
  catch (e) { alert(`Could not save your practice results: ${e.message}\nPlease check your connection and press the button again.`); return; }
  S.data.training_done = true;
  const first = S.data.items.findIndex((it) => !S.answers[it.uid]?.complete);
  screenReview(first < 0 ? 0 : first);
}

function screenReview(i) {
  if (S.activeUid && S.activeUid !== S.data.items[i]?.uid && S.answers[S.activeUid]) markChanged(S.activeUid); // persist time
  S.screen = "review"; S.idx = i;
  const item = S.data.items[i], e = entry(item.uid), p = e.payload, n = S.data.items.length;
  S.activeUid = S.readOnly ? null : item.uid;
  const done = S.data.items.filter((it) => S.answers[it.uid]?.complete).length;
  const changed = (textOnly) => {
    markChanged(item.uid);
    if (!textOnly) return keepScroll(() => screenReview(i));
    const st = $("#item-status");                    // text edits do not re-render (focus would be lost)
    if (st) { st.className = e.complete ? "muted" : "status-note"; st.textContent = e.complete ? "✓ Complete" : "Some questions are unanswered"; }
  };
  const top = h("div", { class: "panel" },
    S.readOnly ? h("p", { class: "readonly-note" }, "Your answers are submitted. You are viewing them; they can no longer be changed.") : null,
    h("div", { class: "navrow" }, h("h1", {}, `Item ${i + 1} of ${n}`),
      h("span", { class: "muted" }, `Block ${Math.floor(i / BLOCK) + 1} of ${Math.ceil(n / BLOCK)} · ${done} of ${n} complete`)),
    h("div", { class: "progress" }, h("div", { style: `width:${(100 * done) / n}%` })));
  const bottom = h("div", { class: "panel" },
    h("div", { class: "flagbox" },
      h("input", { type: "checkbox", id: "flag", checked: p.flagged, disabled: !!S.readOnly, onchange: (ev) => { p.flagged = ev.target.checked; changed(); } }),
      h("label", { for: "flag" }, "Flag this item as problematic")),
    p.flagged ? h("div", { class: "qrow" }, h("textarea", { placeholder: "Why is this item problematic? (required)", readonly: !!S.readOnly,
      oninput: (ev) => { p.flag_reason = ev.target.value; changed(true); } }, p.flag_reason)) : null,
    h("div", { class: "navrow" },
      h("button", { class: "ghost", disabled: i === 0, onclick: () => screenReview(i - 1) }, "← Back"),
      h("span", { id: "item-status", class: isComplete(p) ? "muted" : "status-note" },
        isComplete(p) ? "✓ Complete" : "Some questions are unanswered"),
      i < n - 1
        ? h("button", { class: "primary", onclick: () => { if (!isComplete(p)) S.showMissing = item.uid; screenReview(i + 1); } },
            (i + 1) % BLOCK === 0 ? "End of block – take a break if you like. Next →" : "Next →")
        : h("button", { class: "primary", onclick: screenOverview }, "Finish →")));
  show(workspace(item, p, changed, { showMissing: S.showMissing === item.uid }, top, bottom));
}

function screenOverview() {
  const items = S.data.items, n = items.length;
  const done = items.filter((it) => S.answers[it.uid]?.complete).length;
  const body = h("div", { id: "overview" },
    h("h2", {}, "Overview"),
    h("p", { class: "legend" }, "Green: complete · Orange: started · Red outline: flagged. Click a number to go to that item."),
    h("div", { class: "grid" }, items.map((it, k) => {
      const e = S.answers[it.uid];
      const cls = e?.complete ? "done" : e ? "partial" : "";
      return h("button", { class: `${cls}${e?.payload.flagged ? " flag" : ""}`,
        onclick: () => { $("#overlay").close(); screenReview(k); } }, String(k + 1));
    })),
    h("p", {}, `${done} of ${n} items complete.`),
    S.data.submitted ? h("p", {}, "Your answers are submitted.") :
      h("button", { class: "primary", disabled: done < n || anyDirty() || !!S.saving, onclick: submitAll },
        done < n ? `Complete all items to submit (${n - done} left)` : "Submit all answers"));
  $("#overlay-body").replaceChildren(body); if (!$("#overlay").open) $("#overlay").showModal();
}
async function submitAll() {
  if (!confirm("Submit all answers? After submitting you can no longer change them.")) return;
  if (!(await flushAll())) { alert("Some answers are not saved yet. Please check your connection and try again."); return; }
  try { await api("submit", "POST", {}); S.data.submitted = true; S.readOnly = true; $("#overlay").close(); screenDone(); }
  catch (e) { alert(`Could not submit: ${e.message}`); }
}
function screenDone() {
  S.screen = "done"; S.activeUid = null;
  show(h("div", { class: "panel narrow" }, h("h1", {}, "Thank you"),
    h("p", {}, "Your answers are submitted and locked. You can still look through them, or download a copy for your records."),
    h("div", { class: "navrow" },
      h("button", { class: "primary", onclick: () => { S.readOnly = true; screenReview(0); } }, "Look through my answers"),
      h("button", { class: "ghost", onclick: download }, "Download my answers"))));
}
function download() {
  const out = { reviewer: S.data.reviewer, app_version: S.data.app_version, guideline_version: S.data.guideline_version,
                exported_at: new Date().toISOString(),
                answers: S.data.items.map((it, k) => ({ position: k + 1, uid: it.uid, ...(S.answers[it.uid] || {}) })) };
  const a = h("a", { href: URL.createObjectURL(new Blob([JSON.stringify(out, null, 1)], { type: "application/json" })),
                     download: `pair-review-${S.data.reviewer}.json` });
  document.body.append(a); a.click(); a.remove();
}

// ---------------------------------------------------------------- boot
$("#overlay").addEventListener("close", () => $("#overlay-body").replaceChildren());
$("#btn-guide").onclick = () => { $("#overlay-body").replaceChildren(guideContent()); $("#overlay").showModal(); };
$("#btn-overview").onclick = screenOverview;
$("#btn-download").onclick = download;
addEventListener("keydown", (ev) => {
  if (S.screen !== "review" || ["TEXTAREA", "INPUT"].includes(ev.target.tagName) || $("#overlay").open) return;
  if (ev.key === "ArrowRight" && S.idx < S.data.items.length - 1) screenReview(S.idx + 1);
  if (ev.key === "ArrowLeft" && S.idx > 0) screenReview(S.idx - 1);
});
addEventListener("beforeunload", (ev) => { if (anyDirty()) { flush(); ev.preventDefault(); } });

(async function boot() {
  if (!S.token) { show(h("div", { class: "panel narrow" }, h("h1", {}, "Missing review link"), h("p", {}, "Please open the personal link you were sent."))); return; }
  try { S.data = await api(`session?r=${encodeURIComponent(S.token)}`); }
  catch (e) { show(h("div", { class: "panel narrow" }, h("h1", {}, "Cannot open this review"), h("p", {}, e.message))); return; }
  S.answers = {};
  for (const [uid, a] of Object.entries(S.data.answers || {}))
    S.answers[uid] = { payload: a.payload, complete: a.complete, seconds: a.seconds, rev: a.rev, savedRev: a.rev };
  const local = lsLoad();                      // re-send edits saved only in this browser (newer than the server's)
  if (local?.answers && !S.data.submitted) {
    for (const [uid, l] of Object.entries(local.answers)) {
      const srv = S.answers[uid]?.rev || 0;
      if (S.data.items.some((it) => it.uid === uid) && validDraft(l.payload) && l.rev > srv)
        S.answers[uid] = { payload: l.payload, complete: isComplete(l.payload), seconds: l.seconds || 0, rev: l.rev, savedRev: srv };
    }
  }
  setSaveState(anyDirty() ? "Saving…" : "All changes saved");
  if (anyDirty() && S.data.training_done) flush();
  S.readOnly = !!S.data.submitted;
  if (S.data.submitted) return screenDone();
  if (!S.data.training_done) return screenWelcome();
  const first = S.data.items.findIndex((it) => !S.answers[it.uid]?.complete);
  screenReview(first < 0 ? 0 : first);
})();
