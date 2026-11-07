-- D1 schema for the pair-review app (v0.3). Every row belongs to one run; answers are stored in A/B terms together with
-- the hash of the exact stimulus shown and the run's manifest hash. Decoding to C/I uses keys/<run>.json locally.

-- latest answer per run, reviewer and assignment (only a higher revision replaces it)
CREATE TABLE IF NOT EXISTS answers (
  run_id        TEXT NOT NULL,
  reviewer      TEXT NOT NULL,
  uid           TEXT NOT NULL,
  stim_hash     TEXT NOT NULL,       -- hash of the question, options and A/B texts as displayed
  manifest_hash TEXT NOT NULL,
  payload       TEXT NOT NULL,       -- JSON, validated by the API
  complete      INTEGER NOT NULL,    -- 1 if every required field is answered
  rev           INTEGER NOT NULL,    -- client revision of this answer
  seconds       REAL NOT NULL,       -- active time on the item, cumulative
  app_version   TEXT NOT NULL,
  guideline_version TEXT NOT NULL,
  created_at    TEXT NOT NULL,
  updated_at    TEXT NOT NULL,
  PRIMARY KEY (run_id, reviewer, uid)
);

-- append-only history of every save request, including ones that arrived late and were not applied
CREATE TABLE IF NOT EXISTS answer_log (
  id       INTEGER PRIMARY KEY AUTOINCREMENT,
  run_id   TEXT NOT NULL,
  reviewer TEXT NOT NULL,
  uid      TEXT NOT NULL,
  rev      INTEGER NOT NULL,
  payload  TEXT NOT NULL,
  seconds  REAL NOT NULL,
  at       TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS reviewer_state (
  run_id           TEXT NOT NULL,
  reviewer         TEXT NOT NULL,
  first_seen_at    TEXT,
  last_seen_at     TEXT,
  training_done_at TEXT,
  training_result  TEXT,             -- JSON: per practice item, the first attempt and the final (correct) answers
  submitted_at     TEXT,
  PRIMARY KEY (run_id, reviewer)
);
