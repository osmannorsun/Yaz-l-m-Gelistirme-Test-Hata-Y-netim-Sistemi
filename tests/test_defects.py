"""Issue #28/#29/#32 - Defect yaşam döngüsü, liste/filtre ve canlı defect (entegrasyon)."""
from conftest import as_user, db_one, make_task

FORM = {"title": "Buton çalışmıyor", "description": "1) Aç 2) Tıkla", "severity": "Major",
        "priority": "High"}


def _task_in_testing(client):
    tid = make_task(client)
    as_user(client, "dev1", "dev123")
    client.post(f"/tasks/{tid}/move", data={"target": "Testing", "note": ""})
    as_user(client, "qa1", "qa123")
    return tid


def test_defect_saved_with_priority_assignee_module(admin):
    tid = _task_in_testing(admin)
    r = admin.post(f"/tasks/{tid}/defect", data={**FORM, "module_id": ""})
    assert r.status_code == 302
    row = db_one("SELECT priority, assignee_id, status, environment FROM defects "
                 "WHERE task_id=?", tid)
    assert row == ("High", 2, "Açık", "Test")      # atanan: task'taki developer (dev1)


def test_required_fields_cannot_be_empty(admin):
    tid = _task_in_testing(admin)
    for missing in ("title", "description", "severity", "priority"):
        data = {**FORM, missing: ""}
        assert admin.post(f"/tasks/{tid}/defect", data=data).status_code == 302
    assert db_one("SELECT COUNT(*) FROM defects")[0] == 0
    assert db_one("SELECT status FROM tasks WHERE id=?", tid)[0] == "Testing"


def test_defect_lifecycle_dev_then_qa_closes(admin):
    tid = _task_in_testing(admin)
    admin.post(f"/tasks/{tid}/defect", data=FORM)
    did = db_one("SELECT id FROM defects")[0]
    as_user(admin, "dev1", "dev123")
    assert admin.post(f"/defects/{did}/move", data={"target": "İnceleniyor"}).status_code == 302
    # Issue #16: düzeltme notu zorunlu; test notu gönderir ve saklandığını da denetler.
    assert admin.post(f"/defects/{did}/move", data={"target": "Test Bekliyor",
                                                    "note": "Null kontrolü eklendi"}
                      ).status_code == 302
    assert db_one("SELECT fixed_at IS NOT NULL, fix_note FROM defects WHERE id=?",
                  did) == (1, "Null kontrolü eklendi")
    as_user(admin, "qa1", "qa123")
    assert admin.post(f"/defects/{did}/move", data={"target": "Kapandı",
                                                    "note": "Adımlar tekrarlandı, geçti"}
                      ).status_code == 302
    assert db_one("SELECT status, closed_at IS NOT NULL FROM defects WHERE id=?",
                  did) == ("Kapandı", 1)


def test_developer_cannot_close_defect_directly(admin):
    tid = _task_in_testing(admin)
    admin.post(f"/tasks/{tid}/defect", data=FORM)
    did = db_one("SELECT id FROM defects")[0]
    as_user(admin, "dev1", "dev123")
    assert admin.post(f"/defects/{did}/move", data={"target": "Kapandı"}).status_code == 403
    assert db_one("SELECT status FROM defects WHERE id=?", did)[0] == "Açık"


def test_other_developer_cannot_move_defect(admin):
    tid = _task_in_testing(admin)
    admin.post(f"/tasks/{tid}/defect", data=FORM)
    did = db_one("SELECT id FROM defects")[0]
    as_user(admin, "dev2", "dev123")
    assert admin.post(f"/defects/{did}/move", data={"target": "İnceleniyor"}).status_code == 403


def test_reopen_in_retest_sends_task_back_to_defect(seeded):
    # Örnek veri: #6 Test Bekliyor, bağlı task Retest durumunda
    as_user(seeded, "qa1", "qa123")
    # Issue #19 ile retest notu zorunlu oldu.
    assert seeded.post("/defects/6/move", data={"target": "Tekrar Açıldı",
                                                "note": "Hata yeniden oluştu"}).status_code == 302
    assert db_one("SELECT status FROM defects WHERE id=6")[0] == "Tekrar Açıldı"
    tid = db_one("SELECT task_id FROM defects WHERE id=6")[0]
    assert db_one("SELECT status FROM tasks WHERE id=?", tid)[0] == "Defect"


def test_task_flow_still_syncs_defect_status(admin):
    """Eski task akışı yeni durum adlarıyla çalışır: Fix->Retest = Test Bekliyor."""
    tid = _task_in_testing(admin)
    admin.post(f"/tasks/{tid}/defect", data=FORM)
    as_user(admin, "dev1", "dev123")
    admin.post(f"/tasks/{tid}/move", data={"target": "Fix", "note": ""})
    # Issue #16: açık defect'i etkileyen Fix -> Retest geçişinde not zorunlu, defect'e işlenir.
    admin.post(f"/tasks/{tid}/move", data={"target": "Retest", "note": "Toplam hesabı düzeldi"})
    assert db_one("SELECT status, fix_note FROM defects WHERE task_id=?", tid) == \
        ("Test Bekliyor", "Toplam hesabı düzeldi")


def test_defect_list_pagination_and_count(seeded):
    html = seeded.get("/defects").get_data(as_text=True)
    assert "<b>13</b> kayıt" in html and "Sayfa 1 / 2" in html
    html2 = seeded.get("/defects?page=2").get_data(as_text=True)
    assert "Sayfa 2 / 2" in html2 and html2.count("<tr><td>#") == 3


def test_defect_list_five_filters_combined(seeded):
    url = "/defects?status=Açık&severity=Critical&priority=High&module=2&assignee=3"
    html = seeded.get(url).get_data(as_text=True)
    assert "<b>1</b> kayıt" in html and "Adet 0 girilince" in html


def test_each_filter_works_alone(seeded):
    expected = {
        "status=Kapandı": "SELECT COUNT(*) FROM defects WHERE status='Kapandı'",
        "severity=Minor": "SELECT COUNT(*) FROM defects WHERE severity='Minor'",
        "priority=Low": "SELECT COUNT(*) FROM defects WHERE priority='Low'",
        "module=4": "SELECT COUNT(*) FROM defects WHERE module_id=4",
        "assignee=2": "SELECT COUNT(*) FROM defects WHERE assignee_id=2",
        "q=sepet": "SELECT COUNT(*) FROM defects WHERE title LIKE '%sepet%'",
    }
    for query, sql in expected.items():
        html = seeded.get("/defects?" + query).get_data(as_text=True)
        assert f"<b>{db_one(sql)[0]}</b> kayıt" in html, query


def test_zero_result_search_and_injection_attempt(seeded):
    html = seeded.get("/defects?q=yokboylebirsey").get_data(as_text=True)
    assert "<b>0</b> kayıt" in html and "bulunamadı" in html
    html = seeded.get("/defects?q=' OR 1=1 --").get_data(as_text=True)
    assert "<b>0</b> kayıt" in html


def test_ops_creates_live_defect(seeded):
    as_user(seeded, "ops1", "ops123")
    assert seeded.get("/defects/live").status_code == 200
    r = seeded.post("/defects/live", data={**FORM, "task_id": "1", "priority": "High"})
    assert r.status_code == 302
    row = db_one("SELECT environment, status, priority, reporter_id FROM defects "
                 "ORDER BY id DESC LIMIT 1")
    assert row == ("Canlı Ortam", "Açık", "High", 5)


def test_live_defect_requires_live_task_and_fields(seeded):
    as_user(seeded, "ops1", "ops123")
    before = db_one("SELECT COUNT(*) FROM defects")[0]
    seeded.post("/defects/live", data={**FORM, "task_id": "5"})        # Fix durumunda task
    seeded.post("/defects/live", data={**FORM, "task_id": "1", "title": ""})
    assert db_one("SELECT COUNT(*) FROM defects")[0] == before


def test_non_ops_roles_cannot_open_live_form(seeded):
    for user, pw in (("dev1", "dev123"), ("qa1", "qa123")):
        as_user(seeded, user, pw)
        assert seeded.get("/defects/live").status_code == 403
        assert seeded.post("/defects/live", data=FORM).status_code == 403


def test_ops_has_no_other_privileges(seeded):
    as_user(seeded, "ops1", "ops123")
    assert seeded.get("/tasks/new").status_code == 403
    assert seeded.post("/tasks/7/defect", data=FORM).status_code == 403
    assert seeded.post("/defects/3/move", data={"target": "İnceleniyor"}).status_code == 403


def test_defect_pages_require_login(client):
    for url in ("/defects", "/defects/1", "/defects/live"):
        assert client.get(url).status_code == 302


def test_unknown_defect_returns_404(admin):
    assert admin.get("/defects/999").status_code == 404


def test_admin_assigns_defect_only_to_developers(seeded):
    assert seeded.post("/defects/3/assign", data={"assignee_id": "3"}).status_code == 302
    assert db_one("SELECT assignee_id FROM defects WHERE id=3")[0] == 3
    assert seeded.post("/defects/3/assign", data={"assignee_id": "4"}).status_code == 400
    assert seeded.post("/defects/3/assign", data={"assignee_id": ""}).status_code == 302
    assert db_one("SELECT assignee_id FROM defects WHERE id=3")[0] is None


def test_only_admin_can_assign_defect(seeded):
    as_user(seeded, "qa1", "qa123")
    assert seeded.post("/defects/3/assign", data={"assignee_id": "2"}).status_code == 403


def test_add_defect_rejects_non_developer_assignee_and_bad_module(admin):
    tid = _task_in_testing(admin)
    admin.post(f"/tasks/{tid}/defect", data={**FORM, "assignee_id": "4"})      # qa kullanıcısı
    admin.post(f"/tasks/{tid}/defect", data={**FORM, "module_id": "999"})
    assert db_one("SELECT COUNT(*) FROM defects")[0] == 0


def test_sensitive_text_is_escaped_in_pages(seeded):
    as_user(seeded, "ops1", "ops123")
    seeded.post("/defects/live", data={**FORM, "task_id": "1", "title": "<b>x</b>"})
    html = seeded.get("/defects").get_data(as_text=True)
    assert "&lt;b&gt;x&lt;/b&gt;" in html and "<b>x</b>" not in html
