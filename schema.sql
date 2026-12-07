CREATE TABLE IF NOT EXISTS groups (
  code       INTEGER PRIMARY KEY,
  prompt     TEXT    NOT NULL,
  result     REAL,
  created_at INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS answers (
  id         INTEGER PRIMARY KEY AUTOINCREMENT,
  code       INTEGER NOT NULL,
  answer     TEXT    NOT NULL,
  created_at INTEGER NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_answers_code ON answers(code);
