"""Issue #16 (defect kaydı ve doğrulama) ve #19 (retest) testleri. TC-93 ... TC-108."""
import sqlite3

import pytest

import defect_flow as F
import migrate
from conftest import _tmp, as_user, db_one, make_task

FORM = {"title": "Toplam yanlış", "description": "1) Ürün ekle 2) Toplama bak",
        "severity": "Major", "priority": "High"}


def _open_defect(client, assignee="2"):
    """Admin oturumunda task açar, Testing'e alır, QA ile defect açar; (tid, did) döner."""
    tid = make_task(client, assignee_id=assignee)
    as_user(client, "dev1", "dev123")
    client.post(f"/tasks/{tid}/move", data={"target": "Testing", "note": ""})
    as_user(client, "qa1", "qa123")
    client.post(f"/tasks/{tid}/defect", data=FORM)
    did = db_one("SELECT MAX(id) FROM defects WHERE task_id=?", tid)[0]
    return tid, did


def _dmove(client, did, target, note=""):
    return client.post(f"/defects/{did}/move", data={"target": target, "note": note})


# ---------- Birim testleri (Flask'sız) ----------
@pytest.mark.parametrize("target,note,ok", [
    ("Test Bekliyor", "Null kontrolü eklendi", True),
    ("Test Bekliyor", "   ", False),
    ("Kapandı", "", False),
    ("Tekrar Açıldı", None, False),
    ("Kapandı", "x" * (F.MAX_NOTE + 1), False),
    ("Kapandı", "x" * F.MAX_NOTE, True),
    ("İnceleniyor", "", True),
])
def test_validate_move_note_rules(target, note, ok):
    """TC-93: düzeltme/retest notu zorunluluğu ve uzunluk sınırı."""
    assert (F.validate_move_note(target, note) == []) is ok


def test_note_kind_and_task_move_kind():
    """TC-94: hangi geçiş hangi notu ister; task toplu geçişleri doğru sınıflanır."""
    assert F.note_kind("Test Bekliyor") == "fix"
    assert F.note_kind("Kapandı") == F.note_kind("Tekrar Açıldı") == "retest"
    assert F.note_kind("İnceleniyor") is None
    assert F.RETEST_RESULT == {"Kapandı": "Geçti", "Tekrar Açıldı": "Kaldı"}
    assert F.task_move_note_kind("Fix", "Retest") == "fix"
    assert F.task_move_note_kind("Retest", "QA Approved") == "retest"
    assert F.task_move_note_kind("Testing", "QA Approved") == "retest"
    assert F.task_move_note_kind("Development", "Testing") is None
    assert F.task_move_note_kind("Retest", "Rejected") is None


def test_defect_log_gaps():
    """TC-95: Defect Log satırı önem, durum ve (düzeltilmişse) düzeltme notu taşımalı."""
    ok = {"severity": "Major", "status": "Kapandı", "fix_note": "Düzeltildi"}
    assert F.defect_log_gaps(ok) == []
    assert F.defect_log_gaps({**ok, "fix_note": None}) == ["düzeltme notu"]
    assert F.defect_log_gaps({**ok, "status": "Açık", "fix_note": None}) == []
    assert F.defect_log_gaps({"severity": "?", "status": "?", "fix_note": ""}) == \
        ["önem", "durum"]


# ---------- Entegrasyon testleri ----------
def test_fix_without_note_is_rejected(admin):
    """TC-96: developer notsuz 'Test Bekliyor' yapamaz; durum ve zaman damgası değişmez."""
    _, did = _open_defect(admin)
    as_user(admin, "dev1", "dev123")
    _dmove(admin, did, "İnceleniyor")
    r = admin.post(f"/defects/{did}/move", data={"target": "Test Bekliyor", "note": " "},
                   follow_redirects=True)
    assert "Düzeltme notu boş bırakılamaz." in r.get_data(as_text=True)
    assert db_one("SELECT status, fixed_at, fix_note FROM defects WHERE id=?", did) == \
        ("İnceleniyor", None, None)


def test_close_and_reopen_need_retest_note(admin):
    """TC-97: QA notsuz kapatamaz ve tekrar açamaz; retest kaydı oluşmaz."""
    _, did = _open_defect(admin)
    as_user(admin, "dev1", "dev123")
    _dmove(admin, did, "İnceleniyor")
    _dmove(admin, did, "Test Bekliyor", "Hesap düzeltildi")
    as_user(admin, "qa1", "qa123")
    for target in ("Kapandı", "Tekrar Açıldı"):
        assert _dmove(admin, did, target).status_code == 302
    assert db_one("SELECT status FROM defects WHERE id=?", did)[0] == "Test Bekliyor"
    assert db_one("SELECT COUNT(*) FROM retests")[0] == 0


def test_full_fix_retest_cycle_keeps_every_record(admin):
    """TC-98: kaldı -> yeniden düzeltme -> geçti; iki retest kaydı ve son düzeltme notu."""
    _, did = _open_defect(admin)
    as_user(admin, "dev1", "dev123")
    _dmove(admin, did, "İnceleniyor")
    _dmove(admin, did, "Test Bekliyor", "İlk düzeltme")
    as_user(admin, "qa1", "qa123")
    _dmove(admin, did, "Tekrar Açıldı", "Negatif adette hâlâ hatalı")
    as_user(admin, "dev1", "dev123")
    _dmove(admin, did, "İnceleniyor")
    _dmove(admin, did, "Test Bekliyor", "Adet 1'den küçük olamaz")
    as_user(admin, "qa1", "qa123")
    _dmove(admin, did, "Kapandı", "Tüm adımlar geçti")
    con = sqlite3.connect(_tmp.name)
    rows = con.execute("SELECT r.result, r.note, u.username FROM retests r "
                       "JOIN users u ON u.id=r.user_id WHERE defect_id=? ORDER BY r.id",
                       (did,)).fetchall()
    notes = [r[0] for r in con.execute("SELECT note FROM history WHERE note LIKE ?",
                                       (f"Defect #{did} düzeltme notu:%",))]
    con.close()
    assert rows == [("Kaldı", "Negatif adette hâlâ hatalı", "qa1"),
                    ("Geçti", "Tüm adımlar geçti", "qa1")]
    assert db_one("SELECT status, fix_note FROM defects WHERE id=?", did) == \
        ("Kapandı", "Adet 1'den küçük olamaz")
    assert len(notes) == 2          # iki düzeltme notu da geçmişte durur


def test_detail_page_shows_fix_and_retests_escaped(admin):
    """TC-99: detay sayfası düzeltme notunu ve retest tablosunu gösterir; metin kaçışlanır."""
    _, did = _open_defect(admin)
    as_user(admin, "dev1", "dev123")
    _dmove(admin, did, "İnceleniyor")
    _dmove(admin, did, "Test Bekliyor", "<script>alert(1)</script>")
    as_user(admin, "qa1", "qa123")
    html = admin.get(f"/defects/{did}").get_data(as_text=True)
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in html and "<script>alert" not in html
    assert "Henüz retest yapılmadı." in html and "required" in html
    _dmove(admin, did, "Kapandı", "Geçti notu")
    html = admin.get(f"/defects/{did}").get_data(as_text=True)
    assert "Retest kayıtları (1)" in html and "Geçti notu" in html


def test_task_bulk_fix_requires_note_when_defects_open(admin):
    """TC-100: açık defect varken Fix -> Retest notsuz yapılamaz; task ve defect değişmez."""
    tid, did = _open_defect(admin)
    as_user(admin, "dev1", "dev123")
    admin.post(f"/tasks/{tid}/move", data={"target": "Fix", "note": ""})
    r = admin.post(f"/tasks/{tid}/move", data={"target": "Retest", "note": ""},
                   follow_redirects=True)
    assert "Düzeltme notu boş bırakılamaz." in r.get_data(as_text=True)
    assert db_one("SELECT status FROM tasks WHERE id=?", tid)[0] == "Fix"
    assert db_one("SELECT status FROM defects WHERE id=?", did)[0] == "Açık"


def test_task_approval_closes_defects_with_retest_record(admin):
    """TC-101: QA Approved notla açık defect'leri kapatır ve her biri için 'Geçti' kaydı açar."""
    tid, did = _open_defect(admin)
    con = sqlite3.connect(_tmp.name)              # aynı task'a ikinci açık defect
    con.execute("INSERT INTO defects(task_id,title,description,assignee_id) "
                "VALUES(?,?,?,2)", (tid, "İkinci hata", "adımlar"))
    con.commit()
    con.close()
    as_user(admin, "dev1", "dev123")
    admin.post(f"/tasks/{tid}/move", data={"target": "Fix", "note": ""})
    admin.post(f"/tasks/{tid}/move", data={"target": "Retest", "note": "İki hata düzeltildi"})
    as_user(admin, "qa1", "qa123")
    assert admin.post(f"/tasks/{tid}/move",
                      data={"target": "QA Approved", "note": ""}).status_code == 302
    assert db_one("SELECT status FROM tasks WHERE id=?", tid)[0] == "Retest"   # notsuz red
    admin.post(f"/tasks/{tid}/move", data={"target": "QA Approved", "note": "Regresyon temiz"})
    assert db_one("SELECT COUNT(*) FROM defects WHERE task_id=? AND status='Kapandı' "
                  "AND fix_note='İki hata düzeltildi'", tid)[0] == 2
    assert db_one("SELECT COUNT(*), MIN(result), MIN(note) FROM retests") == \
        (2, "Geçti", "Regresyon temiz")


def test_task_without_defects_needs_no_note(admin):
    """TC-102: defect'i olmayan task'ta onay için not gerekmez (eski akış bozulmaz)."""
    tid = make_task(admin)
    as_user(admin, "dev1", "dev123")
    admin.post(f"/tasks/{tid}/move", data={"target": "Testing", "note": ""})
    as_user(admin, "qa1", "qa123")
    admin.post(f"/tasks/{tid}/move", data={"target": "QA Approved", "note": ""})
    assert db_one("SELECT status FROM tasks WHERE id=?", tid)[0] == "QA Approved"


def test_seed_defect_log_is_complete(seeded):
    """TC-103: örnek veride her defect önem, durum ve (düzeltilmişse) not taşır."""
    con = sqlite3.connect(_tmp.name)
    con.row_factory = sqlite3.Row
    rows = con.execute("SELECT * FROM defects").fetchall()
    closed = con.execute("SELECT COUNT(*) FROM defects d WHERE status='Kapandı' AND "
                         "EXISTS(SELECT 1 FROM retests r WHERE r.defect_id=d.id "
                         "AND r.result='Geçti')").fetchone()[0]
    reopened = con.execute("SELECT COUNT(*) FROM retests r JOIN defects d ON d.id=r.defect_id "
                           "WHERE d.status='Tekrar Açıldı' AND r.result='Kaldı'").fetchone()[0]
    con.close()
    assert [F.defect_log_gaps(r) for r in rows] == [[]] * len(rows)
    assert closed == db_one("SELECT COUNT(*) FROM defects WHERE status='Kapandı'")[0] > 0
    assert reopened == 1


def test_csv_defect_log_has_fix_and_retest_columns(seeded):
    """TC-104: CSV (Defect Log) düzeltme notu ve son retest sütunlarını taşır."""
    body = seeded.get("/reports/export.csv").get_data(as_text=True)
    header = body.lstrip("﻿").splitlines()[0].split(";")
    assert header[-2:] == ["Düzeltme notu", "Son retest"]
    assert "Kart numarasına Luhn kontrolü eklendi." in body
    assert "Geçti: Tekrarlama adımları yeniden uygulandı" in body


def test_csv_neutralises_formula_in_fix_note(admin):
    """TC-105: düzeltme notundaki formül CSV'de etkisizleştirilir."""
    _, did = _open_defect(admin)
    as_user(admin, "dev1", "dev123")
    _dmove(admin, did, "İnceleniyor")
    _dmove(admin, did, "Test Bekliyor", "=CMD()")
    as_user(admin, "admin", "admin123")
    body = admin.get("/reports/export.csv").get_data(as_text=True)
    assert "'=CMD()" in body and ";=CMD()" not in body


def test_ops_and_other_dev_cannot_record_fix(seeded):
    """TC-106: ops ve task'a atanmamış developer düzeltme/retest kaydı yazamaz (403)."""
    as_user(seeded, "ops1", "ops123")
    assert _dmove(seeded, 6, "Kapandı", "not").status_code == 403
    as_user(seeded, "dev2", "dev123")           # #10 İnceleniyor, dev1'e atanmış
    assert db_one("SELECT status, assignee_id FROM defects WHERE id=10") == ("İnceleniyor", 2)
    assert _dmove(seeded, 10, "Test Bekliyor", "not").status_code == 403
    assert db_one("SELECT fix_note FROM defects WHERE id=10")[0] is None
    assert db_one("SELECT COUNT(*) FROM retests WHERE defect_id=6")[0] == 0


def test_migration_v2_to_v3_keeps_rows(tmp_path):
    """TC-107: v2 veritabanına fix_note eklenir, kayıtlar korunur, ikinci çalıştırma etkisiz."""
    path = str(tmp_path / "v2.db")
    con = sqlite3.connect(path)
    with open("schema.sql", encoding="utf-8") as fh:
        con.executescript(fh.read())
    v2_defects = migrate._DEFECTS_V2.replace("defects_new", "defects")
    con.executescript("DROP TABLE defects;" + v2_defects)
    con.execute("INSERT INTO users(username,full_name,password_hash,role) "
                "VALUES('u','U','x','qa')")
    con.execute("INSERT INTO tasks(title) VALUES('t')")
    con.execute("INSERT INTO defects(task_id,title,status,fixed_at) "
                "VALUES(1,'eski','Kapandı','2026-01-01')")
    con.commit()
    assert migrate.needs_upgrade(con)
    assert migrate.upgrade(con) == ["defects.fix_note"]
    assert con.execute("SELECT title, status, fix_note FROM defects").fetchall() == \
        [("eski", "Kapandı", None)]
    assert not migrate.needs_upgrade(con) and migrate.upgrade(con) == []
    con.close()


def test_old_fixed_defect_without_note_is_labelled(admin):
    """TC-108: notsuz eski kayıt detayda 'eski kayıt' olarak gösterilir, sayfa çökmez."""
    _, did = _open_defect(admin)
    con = sqlite3.connect(_tmp.name)
    con.execute("UPDATE defects SET status='Kapandı', fixed_at='2026-01-01' WHERE id=?", (did,))
    con.commit()
    con.close()
    html = admin.get(f"/defects/{did}").get_data(as_text=True)
    assert "Not girilmemiş (eski kayıt)" in html
