-- Şema sürümü 3 (v2: Issue #28-#35; v3: Issue #16/#19 düzeltme notu ve retest kayıtları)
CREATE TABLE IF NOT EXISTS roles(
  name TEXT PRIMARY KEY,
  title TEXT NOT NULL,
  description TEXT
);
CREATE TABLE IF NOT EXISTS users(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  username TEXT UNIQUE NOT NULL,
  full_name TEXT NOT NULL,
  password_hash TEXT NOT NULL,
  role TEXT NOT NULL CHECK(role IN ('admin','developer','qa','ops'))
);
CREATE TABLE IF NOT EXISTS projects(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT UNIQUE NOT NULL,
  description TEXT
);
CREATE TABLE IF NOT EXISTS modules(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  project_id INTEGER NOT NULL REFERENCES projects(id),
  name TEXT NOT NULL,
  UNIQUE(project_id, name)
);
CREATE TABLE IF NOT EXISTS test_scenarios(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  module_id INTEGER NOT NULL REFERENCES modules(id),
  code TEXT UNIQUE NOT NULL,
  title TEXT NOT NULL,
  expected TEXT
);
CREATE TABLE IF NOT EXISTS tasks(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  title TEXT NOT NULL,
  description TEXT,
  priority TEXT NOT NULL DEFAULT 'Medium',
  status TEXT NOT NULL DEFAULT 'Development',
  assignee_id INTEGER REFERENCES users(id),
  creator_id INTEGER REFERENCES users(id),
  created_at TEXT DEFAULT CURRENT_TIMESTAMP,
  updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
  live_at TEXT
);
CREATE TABLE IF NOT EXISTS defects(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  task_id INTEGER NOT NULL REFERENCES tasks(id),
  title TEXT NOT NULL,
  description TEXT,
  severity TEXT NOT NULL DEFAULT 'Major' CHECK(severity IN ('Minor','Major','Critical')),
  priority TEXT NOT NULL DEFAULT 'Medium'
    CHECK(priority IN ('Low','Medium','High','Critical')),
  status TEXT NOT NULL DEFAULT 'Açık'
    CHECK(status IN ('Açık','İnceleniyor','Test Bekliyor','Tekrar Açıldı','Kapandı')),
  module_id INTEGER REFERENCES modules(id),
  assignee_id INTEGER REFERENCES users(id),
  reporter_id INTEGER REFERENCES users(id),
  environment TEXT NOT NULL DEFAULT 'Test' CHECK(environment IN ('Test','Canlı Ortam')),
  ai_analysis TEXT,
  created_at TEXT DEFAULT CURRENT_TIMESTAMP,
  fixed_at TEXT,
  closed_at TEXT,
  fix_note TEXT
);
CREATE TABLE IF NOT EXISTS retests(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  defect_id INTEGER NOT NULL REFERENCES defects(id),
  user_id INTEGER REFERENCES users(id),
  result TEXT NOT NULL CHECK(result IN ('Geçti','Kaldı')),
  note TEXT NOT NULL,
  created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS history(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  task_id INTEGER NOT NULL REFERENCES tasks(id),
  user_id INTEGER REFERENCES users(id),
  from_status TEXT, to_status TEXT, note TEXT,
  created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_defects_status ON defects(status);
CREATE INDEX IF NOT EXISTS idx_defects_module ON defects(module_id);
CREATE INDEX IF NOT EXISTS idx_defects_assignee ON defects(assignee_id);
CREATE INDEX IF NOT EXISTS idx_defects_task ON defects(task_id);
CREATE INDEX IF NOT EXISTS idx_defects_created ON defects(created_at);
CREATE INDEX IF NOT EXISTS idx_retests_defect ON retests(defect_id);
PRAGMA user_version = 3;
