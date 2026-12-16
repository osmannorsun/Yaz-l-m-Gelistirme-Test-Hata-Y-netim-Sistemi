"""Eski veritabanını güncel şemaya (sürüm 3) taşır; mevcut kayıtlar korunur.

Sürüm 1 -> 2:

SQLite'ta CHECK kısıtı sonradan değiştirilemez; bu yüzden ``users`` ve ``defects``
tabloları yeniden oluşturulur (yeni tablo -> veri kopyala -> eskiyi sil -> adı değiştir).
Eski durum adları şöyle eşlenir: Open -> Açık, Fixed -> Test Bekliyor, Closed -> Kapandı.
Eski kayıtlarda kapanış zamanı tutulmadığı için ``closed_at`` boş kalır.

Sürüm 2 -> 3 (Issue #16/#19): ``defects`` tablosuna ``fix_note`` sütunu eklenir
(ALTER TABLE ADD COLUMN, veri kopyalamaya gerek yok). Eski kayıtlarda not boş kalır.
``retests`` tablosu yeni olduğu için ``schema.sql`` içindeki CREATE IF NOT EXISTS ile kurulur.
"""

_USERS_V2 = """CREATE TABLE users_new(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  username TEXT UNIQUE NOT NULL,
  full_name TEXT NOT NULL,
  password_hash TEXT NOT NULL,
  role TEXT NOT NULL CHECK(role IN ('admin','developer','qa','ops'))
);"""

_DEFECTS_V2 = """CREATE TABLE defects_new(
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
  closed_at TEXT
);"""

_COPY_DEFECTS = """INSERT INTO defects_new(id, task_id, title, description, severity, priority,
    status, assignee_id, reporter_id, environment, created_at, fixed_at)
  SELECT d.id, d.task_id, d.title, d.description, d.severity, 'Medium',
    CASE d.status WHEN 'Open' THEN 'Açık' WHEN 'Fixed' THEN 'Test Bekliyor' ELSE 'Kapandı' END,
    (SELECT t.assignee_id FROM tasks t WHERE t.id = d.task_id),
    d.reporter_id, 'Test', d.created_at, d.fixed_at
  FROM defects d;"""


def _table_sql(con, name):
    """Tablonun CREATE ifadesini döndürür; tablo yoksa None."""
    row = con.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name=?",
                      (name,)).fetchone()
    return row[0] if row else None


def needs_upgrade(con):
    """Eski şemalı tablolardan biri varsa True döner."""
    users, defects = _table_sql(con, "users"), _table_sql(con, "defects")
    return bool((users and "'ops'" not in users) or (defects and "module_id" not in defects)
                or (defects and "fix_note" not in defects))


def upgrade(con):
    """Gerekiyorsa tabloları yeniden oluşturur. Yapılan işlemlerin listesini döndürür."""
    done = []
    users, defects = _table_sql(con, "users"), _table_sql(con, "defects")
    con.execute("PRAGMA foreign_keys=OFF")
    if users and "'ops'" not in users:
        con.executescript("BEGIN;" + _USERS_V2 + """
            INSERT INTO users_new(id, username, full_name, password_hash, role)
              SELECT id, username, full_name, password_hash, role FROM users;
            DROP TABLE users;
            ALTER TABLE users_new RENAME TO users;
            COMMIT;""")
        done.append("users")
    if defects and "module_id" not in defects:
        con.executescript("BEGIN;" + _DEFECTS_V2 + _COPY_DEFECTS + """
            DROP TABLE defects;
            ALTER TABLE defects_new RENAME TO defects;
            COMMIT;""")
        done.append("defects")
    defects = _table_sql(con, "defects")
    if defects and "fix_note" not in defects:
        con.execute("ALTER TABLE defects ADD COLUMN fix_note TEXT")
        con.commit()
        done.append("defects.fix_note")
    con.execute("PRAGMA foreign_keys=ON")
    return done
