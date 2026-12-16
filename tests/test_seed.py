"""Issue #34/#35 - Sabit proje, örnek veri ve veritabanı geçişi."""
import sqlite3

import migrate
import seed
from conftest import _tmp, db_one

OLD_SCHEMA = """
CREATE TABLE users(id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE NOT NULL,
  full_name TEXT NOT NULL, password_hash TEXT NOT NULL,
  role TEXT NOT NULL CHECK(role IN ('admin','developer','qa')));
CREATE TABLE tasks(id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, description TEXT,
  priority TEXT NOT NULL DEFAULT 'Medium', status TEXT NOT NULL DEFAULT 'Development',
  assignee_id INTEGER REFERENCES users(id), creator_id INTEGER REFERENCES users(id),
  created_at TEXT DEFAULT CURRENT_TIMESTAMP, updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
  live_at TEXT);
CREATE TABLE defects(id INTEGER PRIMARY KEY AUTOINCREMENT,
  task_id INTEGER NOT NULL REFERENCES tasks(id), title TEXT NOT NULL, description TEXT,
  severity TEXT NOT NULL DEFAULT 'Major',
  status TEXT NOT NULL DEFAULT 'Open' CHECK(status IN ('Open','Fixed','Closed')),
  reporter_id INTEGER REFERENCES users(id), created_at TEXT DEFAULT CURRENT_TIMESTAMP,
  fixed_at TEXT);
CREATE TABLE history(id INTEGER PRIMARY KEY AUTOINCREMENT, task_id INTEGER NOT NULL
  REFERENCES tasks(id), user_id INTEGER REFERENCES users(id), from_status TEXT,
  to_status TEXT, note TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
"""


def _count(table):
    return db_one("SELECT COUNT(*) FROM " + table)[0]


def test_seed_loads_fixed_project(seeded):
    assert _count("projects") == 1
    assert _count("modules") >= 3
    assert _count("test_scenarios") >= 3
    assert _count("roles") == 4
    assert db_one("SELECT COUNT(*) FROM users WHERE role='ops'")[0] == 1


def test_seed_is_idempotent(seeded):
    before = {t: _count(t) for t in ("projects", "modules", "test_scenarios", "tasks",
                                     "defects", "users", "roles")}
    con = sqlite3.connect(_tmp.name)
    assert seed.seed_demo(con) is False
    con.commit()
    con.close()
    assert before == {t: _count(t) for t in before}


def test_seed_defects_are_realistic_and_varied(seeded):
    assert _count("defects") >= 10
    con = sqlite3.connect(_tmp.name)
    statuses = {r[0] for r in con.execute("SELECT DISTINCT status FROM defects")}
    con.close()
    assert statuses == {"Açık", "İnceleniyor", "Test Bekliyor", "Tekrar Açıldı", "Kapandı"}
    assert db_one("SELECT COUNT(DISTINCT severity), COUNT(DISTINCT priority) FROM defects") \
        == (3, 4)
    assert db_one("SELECT COUNT(*) FROM defects WHERE title='' OR description='' "
                  "OR module_id IS NULL OR assignee_id IS NULL")[0] == 0


def test_reset_then_seed_restores_same_counts(seeded):
    before = (_count("tasks"), _count("defects"), _count("modules"))
    con = sqlite3.connect(_tmp.name)
    seed.reset_all(con)
    assert seed.seed_demo(con) is True
    con.commit()
    con.close()
    assert before == (_count("tasks"), _count("defects"), _count("modules"))


def _columns(con, table):
    """Tablonun (ad, tür) sütun listesi."""
    return [r[1:3] for r in con.execute("PRAGMA table_info(" + table + ")")]


def _old_db(path):
    con = sqlite3.connect(path)
    con.executescript(OLD_SCHEMA)
    con.execute("INSERT INTO users(username,full_name,password_hash,role) "
                "VALUES('dev1','Ali','x','developer')")
    con.execute("INSERT INTO tasks(title,assignee_id) VALUES('T1',1)")
    for status in ("Open", "Fixed", "Closed"):
        con.execute("INSERT INTO defects(task_id,title,status) VALUES(1,?,?)",
                    ("d-" + status, status))
    con.commit()
    return con


def test_migration_maps_old_statuses_and_keeps_rows(tmp_path):
    con = _old_db(str(tmp_path / "old.db"))
    assert migrate.needs_upgrade(con)
    # Şema v3 (Issue #16) ile v1 -> v2 geçişinden sonra fix_note sütunu da eklenir.
    assert migrate.upgrade(con) == ["users", "defects", "defects.fix_note"]
    rows = con.execute("SELECT title, status, assignee_id, priority, environment "
                       "FROM defects ORDER BY id").fetchall()
    assert rows == [("d-Open", "Açık", 1, "Medium", "Test"),
                    ("d-Fixed", "Test Bekliyor", 1, "Medium", "Test"),
                    ("d-Closed", "Kapandı", 1, "Medium", "Test")]
    con.execute("INSERT INTO users(username,full_name,password_hash,role) "
                "VALUES('ops1','Z','x','ops')")                  # 'ops' artık kabul edilir
    assert not migrate.needs_upgrade(con)
    assert migrate.upgrade(con) == []                            # ikinci çalıştırma etkisiz


def test_migrated_columns_match_fresh_schema(tmp_path):
    old = _old_db(str(tmp_path / "old.db"))
    migrate.upgrade(old)
    fresh = sqlite3.connect(str(tmp_path / "fresh.db"))
    with open("schema.sql", encoding="utf-8") as fh:
        fresh.executescript(fh.read())
    for table in ("users", "defects"):
        assert _columns(old, table) == _columns(fresh, table), table


def test_seed_command_line_entry(tmp_path, monkeypatch):
    db_file = str(tmp_path / "cli.db")
    monkeypatch.setenv("TASKFLOW_DB", db_file)
    seed.main([])
    seed.main(["--reset"])
    con = sqlite3.connect(db_file)
    assert con.execute("SELECT COUNT(*) FROM defects").fetchone()[0] == len(seed.DEFECTS)
    con.close()


def test_project_page_lists_seed_data(seeded):
    html = seeded.get("/project").get_data(as_text=True)
    assert "E-Ticaret Demo Projesi" in html and "TS-08" in html
    assert "Operasyon" in html and "Kullanıcı Girişi" in html


def test_project_page_without_seed_shows_hint(admin):
    html = admin.get("/project").get_data(as_text=True)
    assert "python seed.py" in html


def test_init_db_with_demo_loads_seed_on_first_run(tmp_path, monkeypatch):
    import app as app_module
    monkeypatch.setattr(app_module, "DB", str(tmp_path / "first.db"))
    app_module.init_db(with_demo=True)
    app_module.init_db(with_demo=True)           # ikinci açılış veriyi çoğaltmaz
    con = sqlite3.connect(str(tmp_path / "first.db"))
    assert con.execute("SELECT COUNT(*) FROM projects").fetchone()[0] == 1
    assert con.execute("SELECT COUNT(*) FROM defects").fetchone()[0] == len(seed.DEFECTS)
    con.close()
