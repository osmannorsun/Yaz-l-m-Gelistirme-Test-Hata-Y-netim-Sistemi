"""Saat dilimi tutarlılığı: veritabanı UTC, ekran/CSV/rapor yerel saat. TC-135 ... TC-139."""
import sqlite3
from datetime import date, datetime, timedelta, timezone

import seed
import timeutil
from conftest import _tmp, as_user, make_task

IST = timezone(timedelta(hours=3))


def test_to_local_converts_utc_text():
    """TC-135: UTC metni yerel saate çevrilir; boş/bozuk değer çökertmez."""
    assert timeutil.to_local("2026-12-16 20:22:03", IST) == "2026-12-16 23:22:03"
    assert timeutil.to_local("2026-12-16 22:30:00", IST) == "2026-12-17 01:30:00"
    assert timeutil.to_local(None) is None and timeutil.to_local("") is None
    assert timeutil.to_local("bozuk", IST) == "bozuk"
    assert timeutil.sqlite_offset(IST) == "+180 minutes"


def test_local_zone_default_and_fallback():
    """TC-136: varsayılan İstanbul (UTC+3); geçersiz ad sabit UTC+3'e düşer, uygulama çökmez."""
    at = datetime(2026, 7, 1, tzinfo=timezone.utc)
    assert timeutil.local_zone({}).utcoffset(at.replace(tzinfo=None)) == timedelta(hours=3)
    assert timeutil.local_zone({"TASKFLOW_TZ": "Yok/Boyle"}) is timeutil.FALLBACK
    assert timeutil.sqlite_offset(timeutil.local_zone({"TASKFLOW_TZ": "UTC"})) == "+0 minutes"


def test_seed_writes_utc_like_the_app():
    """TC-137: örnek veri UTC yazar; uygulamanın yazdığı CURRENT_TIMESTAMP ile aynı saat dilimi."""
    con = sqlite3.connect(":memory:")
    with open("schema.sql", encoding="utf-8") as fh:
        con.executescript(fh.read())
    seed.seed_demo(con)
    newest = con.execute("SELECT MAX(created_at) FROM history").fetchone()[0]
    db_now = con.execute("SELECT CURRENT_TIMESTAMP").fetchone()[0]
    con.close()
    gap = datetime.fromisoformat(db_now) - datetime.fromisoformat(newest)
    assert timedelta(0) <= gap < timedelta(days=4)          # en yeni örnek kayıt 3 gün önce


def test_pages_and_csv_show_local_time(admin):
    """TC-138: detay, geçmiş ve CSV'de saat yerel gösterilir (UTC 22:30 -> 01:30 ertesi gün)."""
    tid = make_task(admin)
    con = sqlite3.connect(_tmp.name)
    con.execute("INSERT INTO defects(task_id,title,description,created_at) "
                "VALUES(?,?,?,?)", (tid, "Gece hatası", "adım", "2026-12-16 22:30:00"))
    con.execute("UPDATE history SET created_at='2026-12-16 22:30:00' WHERE task_id=?", (tid,))
    con.commit()
    con.close()
    expected = timeutil.to_local("2026-12-16 22:30:00")
    did = 1
    assert ("Açılış: " + expected) in admin.get(f"/defects/{did}").get_data(as_text=True)
    assert expected in admin.get(f"/tasks/{tid}").get_data(as_text=True)
    assert expected in admin.get("/reports/export.csv").get_data(as_text=True)
    assert "2026-12-16 22:30:00" not in admin.get(f"/defects/{did}").get_data(as_text=True)


def test_report_day_uses_local_date(admin):
    """TC-139: UTC'de 16 Aralık 22:30 olan kayıt, yerel günü olan 17 Aralık'ta sayılır."""
    tid = make_task(admin)
    con = sqlite3.connect(_tmp.name)
    con.execute("INSERT INTO defects(task_id,title,created_at) VALUES(?,?,?)",
                (tid, "Gece", "2026-12-16 22:30:00"))
    con.commit()
    con.close()
    local_day = timeutil.to_local("2026-12-16 22:30:00")[:10]
    other_day = (date.fromisoformat(local_day) - timedelta(days=1)).isoformat()
    as_user(admin, "admin", "admin123")
    hit = admin.get(f"/reports/export.csv?start={local_day}&end={local_day}")
    miss = admin.get(f"/reports/export.csv?start={other_day}&end={other_day}")
    assert "Gece" in hit.get_data(as_text=True)
    assert "Gece" not in miss.get_data(as_text=True)
