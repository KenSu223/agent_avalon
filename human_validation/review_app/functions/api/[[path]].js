// Pair-review API (Cloudflare Pages Function, D1 binding DB). One deployment serves exactly one run (bundle.run_id).
//   GET  /api/session?r=TOKEN      items for this reviewer + saved answers + state
//   PUT  /api/answer               {r, run_id, manifest_hash, uid, rev, payload, seconds}
//   POST /api/training             {r, run_id, manifest_hash, result: [{uid, first, final}]}
//   POST /api/submit               {r, run_id, manifest_hash}
// The bundle holds only Version A / Version B texts; which one is congruent is never sent to or stored by the server.
// Every stored row carries the run id, the manifest hash and the hash of the exact stimulus the reviewer saw.
import bundle from "../../data/bundle.json";

const RUN = bundle.run_id, MANIFEST = bundle.manifest_hash;
const now = () => new Date().toISOString();
const json = (obj, status = 200) =>
  new Response(JSON.stringify(obj), { status, headers: { "content-type": "application/json", "cache-control": "no-store" } });

function reviewerFor(token) {
  return token && Object.prototype.hasOwnProperty.call(bundle.reviewers, token) ? bundle.reviewers[token] : null;
}

const oneOf = (v, allowed) => v === null || allowed.includes(v);
const str = (v, max) => typeof v === "string" && v.length <= max;

// Returns [cleanPayload, complete] or throws a message. Keys are named by meaning (see PARTS/Q in public/app.js).
function validate(p, item) {
  if (!p || typeof p !== "object") throw "payload must be an object";
  const scale = [1, 2, 3, 4, 5];
  const opts = [...item.options, "cant_tell"];
  const pair = (o) => ({ A: o?.A ?? null, B: o?.B ?? null });
  const q = {
    natural: pair(p.natural),
    minimal: p.minimal ?? null,
    minimal_note: p.minimal_note ?? "",
    cue: p.cue ?? null,
    expected: p.expected ?? null,
    plausible: pair(p.plausible),
    answer: pair(p.answer),
    comment: p.comment ?? "",
    flagged: !!p.flagged,
    flag_reason: p.flag_reason ?? "",
  };
  if (!oneOf(q.natural.A, scale) || !oneOf(q.natural.B, scale)) throw "natural must be 1-5";
  if (!oneOf(q.minimal, ["yes", "no"])) throw "minimal";
  if (!str(q.minimal_note, 1000)) throw "minimal_note";
  if (!oneOf(q.cue, ["none", "A", "B", "both"])) throw "cue";
  if (!oneOf(q.expected, ["A", "B", "both", "neither"])) throw "expected";
  if (!oneOf(q.plausible.A, scale) || !oneOf(q.plausible.B, scale)) throw "plausible must be 1-5";
  if (!oneOf(q.answer.A, opts) || !oneOf(q.answer.B, opts)) throw "answer";
  if (!str(q.comment, 2000) || !str(q.flag_reason, 1000)) throw "comment too long";
  const complete =
    q.natural.A !== null && q.natural.B !== null && q.minimal !== null &&
    (q.minimal === "yes" || q.minimal_note.trim().length > 0) && q.cue !== null && q.expected !== null &&
    q.plausible.A !== null && q.plausible.B !== null && q.answer.A !== null && q.answer.B !== null &&
    (!q.flagged || q.flag_reason.trim().length > 0);
  return [q, complete];
}

// Practice: only the objective questions are graded; training counts as done only when the final answers to all of
// them are correct (the first attempt is stored as well).
function practiceCorrect(item, p) {
  const e = item.expect;
  return !!p && p.minimal === e.minimal && p.cue === e.cue && p.answer?.A === e.answer.A && p.answer?.B === e.answer.B;
}

async function touch(db, reviewer) {
  const t = now();
  await db.prepare(
    "INSERT INTO reviewer_state (run_id, reviewer, first_seen_at, last_seen_at) VALUES (?1, ?2, ?3, ?3) " +
    "ON CONFLICT(run_id, reviewer) DO UPDATE SET last_seen_at = ?3").bind(RUN, reviewer, t).run();
  return db.prepare("SELECT * FROM reviewer_state WHERE run_id = ?1 AND reviewer = ?2").bind(RUN, reviewer).first();
}

export async function onRequest({ request, env, params }) {
  const route = (params.path || []).join("/");
  const url = new URL(request.url);
  const db = env.DB;
  try {
    if (route === "session" && request.method === "GET") {
      const rv = reviewerFor(url.searchParams.get("r"));
      if (!rv) return json({ error: "Unknown review link. Please check the link you were sent." }, 404);
      const state = await touch(db, rv.reviewer);
      const rows = await db.prepare(
        "SELECT uid, payload, complete, seconds, rev FROM answers WHERE run_id = ?1 AND reviewer = ?2 AND manifest_hash = ?3")
        .bind(RUN, rv.reviewer, MANIFEST).all();
      const answers = {};
      for (const r of rows.results) answers[r.uid] = { payload: JSON.parse(r.payload), complete: !!r.complete, seconds: r.seconds, rev: r.rev };
      return json({
        run_id: RUN, manifest_hash: MANIFEST, reviewer: rv.reviewer, name: rv.name || "",
        app_version: bundle.app_version, guideline_version: bundle.guideline_version,
        items: rv.items, practice: bundle.practice, answers,
        training_done: !!state.training_done_at, submitted: !!state.submitted_at,
      });
    }

    const body = request.method === "GET" ? {} : await request.json().catch(() => ({}));
    const rv = reviewerFor(body.r);
    if (!rv) return json({ error: "unknown token" }, 404);
    if (body.run_id !== RUN || body.manifest_hash !== MANIFEST)
      return json({ error: "This review has been updated. Please reload the page.", reload: true }, 409);
    const state = await touch(db, rv.reviewer);

    if (route === "answer" && request.method === "PUT") {
      if (!state.training_done_at) return json({ error: "Please complete the practice items first." }, 403);
      if (state.submitted_at) return json({ error: "Answers were already submitted and are locked." }, 409);
      const item = rv.items.find((i) => i.uid === body.uid);
      if (!item) return json({ error: "item not assigned to this reviewer" }, 400);
      const seconds = Number(body.seconds), rev = Number(body.rev);
      if (!Number.isFinite(seconds) || seconds < 0 || seconds > 86400) return json({ error: "seconds" }, 400);
      if (!Number.isInteger(rev) || rev < 1) return json({ error: "rev" }, 400);
      let clean, complete;
      try { [clean, complete] = validate(body.payload, item); } catch (m) { return json({ error: `invalid answer: ${m}` }, 400); }
      const t = now(), p = JSON.stringify(clean);
      // a save only replaces the stored answer if it is newer (higher revision); late, out-of-order requests are ignored
      await db.batch([
        db.prepare(
          "INSERT INTO answers (run_id, reviewer, uid, stim_hash, manifest_hash, payload, complete, rev, seconds, " +
          "app_version, guideline_version, created_at, updated_at) VALUES (?1, ?2, ?3, ?4, ?5, ?6, ?7, ?8, ?9, ?10, ?11, ?12, ?12) " +
          "ON CONFLICT(run_id, reviewer, uid) DO UPDATE SET payload = excluded.payload, complete = excluded.complete, " +
          "rev = excluded.rev, seconds = excluded.seconds, stim_hash = excluded.stim_hash, manifest_hash = excluded.manifest_hash, " +
          "app_version = excluded.app_version, guideline_version = excluded.guideline_version, updated_at = excluded.updated_at " +
          "WHERE excluded.rev > answers.rev")
          .bind(RUN, rv.reviewer, body.uid, item.stim_hash, MANIFEST, p, complete ? 1 : 0, rev, seconds,
                bundle.app_version, bundle.guideline_version, t),
        db.prepare("INSERT INTO answer_log (run_id, reviewer, uid, rev, payload, seconds, at) VALUES (?1, ?2, ?3, ?4, ?5, ?6, ?7)")
          .bind(RUN, rv.reviewer, body.uid, rev, p, seconds, t),
      ]);
      const stored = await db.prepare("SELECT rev, complete FROM answers WHERE run_id = ?1 AND reviewer = ?2 AND uid = ?3")
        .bind(RUN, rv.reviewer, body.uid).first();
      return json({ ok: true, rev: stored.rev, complete: !!stored.complete, stale: stored.rev > rev, saved_at: t });
    }

    if (route === "training" && request.method === "POST") {
      const result = Array.isArray(body.result) ? body.result : [];
      const raw = JSON.stringify(result);
      if (raw.length > 50000) return json({ error: "too large" }, 400);
      const final = Object.fromEntries(result.map((x) => [x?.uid, x?.final]));
      const wrong = bundle.practice.filter((it) => !practiceCorrect(it, final[it.uid])).map((it) => it.uid);
      if (wrong.length) return json({ error: `Practice not finished: ${wrong.join(", ")}` }, 400);
      if (!state.training_done_at)
        await db.prepare("UPDATE reviewer_state SET training_done_at = ?3, training_result = ?4 WHERE run_id = ?1 AND reviewer = ?2")
          .bind(RUN, rv.reviewer, now(), raw).run();
      return json({ ok: true });
    }

    if (route === "submit" && request.method === "POST") {
      if (state.submitted_at) return json({ ok: true, submitted_at: state.submitted_at });
      if (!state.training_done_at) return json({ error: "Please complete the practice items first." }, 403);
      const rows = await db.prepare(
        "SELECT uid, stim_hash, complete FROM answers WHERE run_id = ?1 AND reviewer = ?2 AND manifest_hash = ?3")
        .bind(RUN, rv.reviewer, MANIFEST).all();
      const have = new Map(rows.results.map((r) => [r.uid, r]));
      const missing = rv.items.filter((it) => { const r = have.get(it.uid); return !r || !r.complete || r.stim_hash !== it.stim_hash; });
      if (missing.length) return json({ error: `${missing.length} item(s) are not complete yet.` }, 400);
      const t = now();
      await db.prepare("UPDATE reviewer_state SET submitted_at = ?3 WHERE run_id = ?1 AND reviewer = ?2").bind(RUN, rv.reviewer, t).run();
      return json({ ok: true, submitted_at: t });
    }

    return json({ error: "not found" }, 404);
  } catch (e) {
    console.error(`[pair-review] ${request.method} /api/${route} failed:`, e && e.stack || e);   // visible in wrangler / CF logs
    return json({ error: "server error", detail: String(e && e.message || e) }, 500);
  }
}
