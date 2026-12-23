"""Issue #17 - Kod inceleme bulgularının (B-01 ... B-10) düzeltme testleri. TC-109 ... TC-122."""
import os
import re
import sqlite3
import subprocess
import sys

import pytest

import app as app_module
import reset
import security
import task_flow
from conftest import ROOT, _tmp, as_user, db_one, make_task

PROJECT_PY = ["app.py", "ai.py", "charts.py", "defect_flow.py", "defects.py", "migrate.py",
              "reporting.py", "reset.py", "security.py", "seed.py", "task_flow.py",
              "timeutil.py", "tools", "tests"]


def test_b01_flake8_clean():
    """TC-109 (B-01): proje kodu ve testler flake8 (satır sınırı 100) ile bulgusuz."""
    pytest.importorskip("flake8")
    out = subprocess.run([sys.executable, "-m", "flake8", "--max-line-length=100",
                          *PROJECT_PY], cwd=ROOT, capture_output=True, text=True)
    assert out.stdout == "" and out.returncode == 0


def test_b02_secret_key_not_hardcoded():
    """TC-110 (B-02): sabit 'degistir-beni' yok; env yoksa her seferinde rastgele anahtar."""
    assert security.resolve_secret_key({"SECRET_KEY": "gizli"}) == "gizli"
    a, b = security.resolve_secret_key({}), security.resolve_secret_key({"SECRET_KEY": " "})
    assert a != b and len(a) == 64
    assert app_module.app.secret_key != "degistir-beni"
    with open(os.path.join(ROOT, "app.py"), encoding="utf-8") as fh:
        assert "degistir-beni" not in fh.read()


@pytest.mark.parametrize("value,expected", [
    (None, False), ("", False), ("0", False), ("hayır", False),
    ("1", True), ("true", True), ("EVET", True),
])
def test_b03_debug_off_by_default(value, expected):
    """TC-111 (B-03): debug yalnızca TASKFLOW_DEBUG ile açılır; app.run sabit True değil."""
    env = {} if value is None else {"TASKFLOW_DEBUG": value}
    assert security.debug_enabled(env) is expected
    with open(os.path.join(ROOT, "app.py"), encoding="utf-8") as fh:
        assert "debug=True" not in fh.read()


def test_b04_csrf_unit_rules():
    """TC-112 (B-04): jeton karşılaştırma ve metot kuralları."""
    t = security.new_token()
    assert security.tokens_match(t, t) and not security.tokens_match(t, t + "x")
    assert not security.tokens_match(None, None) and not security.tokens_match(t, "")
    assert security.csrf_ok("GET", None, None) and security.csrf_ok("head", None, None)
    assert not security.csrf_ok("POST", t, None) and security.csrf_ok("POST", t, t)


def test_b04_post_without_token_is_rejected(admin):
    """TC-113 (B-04): jetonsuz/yanlış jetonlu POST 400 döner ve veritabanını değiştirmez."""
    tid = make_task(admin)
    r = admin.post(f"/tasks/{tid}/assign", data={"assignee_id": "3"}, csrf=False)
    assert r.status_code == 400
    r = admin.post(f"/tasks/{tid}/assign", data={"assignee_id": "3", "csrf_token": "sahte"},
                   csrf=False)
    assert r.status_code == 400
    assert db_one("SELECT assignee_id FROM tasks WHERE id=?", tid)[0] == 2
    before = db_one("SELECT COUNT(*) FROM tasks")[0]
    admin.post("/tasks/new", data={"title": "x", "priority": "Low", "assignee_id": ""},
               csrf=False)
    assert db_one("SELECT COUNT(*) FROM tasks")[0] == before


def test_b04_login_requires_token(client):
    """TC-114 (B-04): giriş formu da jeton ister; formdaki gizli alanla giriş başarılı olur."""
    r = client.post("/login", data={"username": "admin", "password": "admin123"}, csrf=False)
    assert r.status_code == 400
    html = client.get("/login").get_data(as_text=True)
    token = re.search(r'name="csrf_token" value="([^"]+)"', html).group(1)
    r = client.post("/login", data={"username": "admin", "password": "admin123",
                                    "csrf_token": token}, csrf=False)
    assert r.status_code == 302 and r.headers["Location"].endswith("/")


def test_b04_every_post_form_has_token(seeded):
    """TC-115 (B-04): ekranlardaki her POST formunda CSRF alanı var."""
    pages = ["/tasks/new", "/tasks/3", "/defects/6", "/defects/live", "/defects/2"]
    for url in pages:
        html = seeded.get(url).get_data(as_text=True)
        forms = re.findall(r'<form method="post".*?</form>', html, flags=re.S)
        assert forms, url
        assert all('name="csrf_token"' in f for f in forms), url
    as_user(seeded, "qa1", "qa123")
    html = seeded.get("/tasks/3").get_data(as_text=True)
    assert html.count('name="csrf_token"') == html.count('<form method="post"')


@pytest.mark.parametrize("form,msg", [
    ({"title": "T", "priority": "Acil", "assignee_id": ""}, "Geçersiz öncelik değeri."),
    ({"title": "  ", "priority": "Low", "assignee_id": ""}, "Başlık boş bırakılamaz."),
    ({"title": "T", "priority": "Low", "assignee_id": "4"}, "developer olmalıdır"),
    ({"title": "T", "priority": "Low", "assignee_id": "abc"}, "developer olmalıdır"),
    ({"title": "T" * 201, "priority": "Low", "assignee_id": ""}, "en fazla 200"),
])
def test_b05_b06_new_task_validated_on_server(admin, form, msg):
    """TC-116 (B-05/B-06): geçersiz öncelik, boş başlık, developer olmayan atama reddedilir."""
    before = db_one("SELECT COUNT(*) FROM tasks")[0]
    r = admin.post("/tasks/new", data={**form, "description": ""})
    assert r.status_code == 400 and msg in r.get_data(as_text=True)
    assert db_one("SELECT COUNT(*) FROM tasks")[0] == before


def test_b05_validate_task_form_unit():
    """TC-117 (B-05/B-06): Flask'sız task formu doğrulaması."""
    ok = {"title": "Görev", "priority": "High", "assignee_id": "2"}
    assert task_flow.validate_task_form(ok, {2, 3}) == []
    assert task_flow.validate_task_form({**ok, "assignee_id": ""}, {2, 3}) == []
    assert task_flow.validate_task_form({**ok, "assignee_id": "9"}, {2, 3}) == \
        ["Atanan kişi bir developer olmalıdır."]
    assert task_flow.allowed_task_moves("Development", "developer", False) == []
    assert task_flow.allowed_task_moves("Development", "developer", True) == ["Testing"]
    assert task_flow.allowed_task_moves("QA Approved", "admin", False) == ["Live"]


def test_b06_assign_only_to_developer(admin):
    """TC-118 (B-06): task yalnızca developer'a atanabilir; qa/ops id'si 400 döner."""
    tid = make_task(admin, assignee_id="2")
    for bad in ("4", "5", "1", "999", "x"):
        assert admin.post(f"/tasks/{tid}/assign", data={"assignee_id": bad}).status_code == 400
    assert db_one("SELECT assignee_id FROM tasks WHERE id=?", tid)[0] == 2
    assert admin.post(f"/tasks/{tid}/assign", data={"assignee_id": ""}).status_code == 302
    assert db_one("SELECT assignee_id FROM tasks WHERE id=?", tid)[0] is None
    assert admin.post("/tasks/999/assign", data={"assignee_id": "2"}).status_code == 404


def test_b07_live_sets_live_at_only_on_live(admin):
    """TC-119 (B-07): parametreli sorguya dönüşen Live geçişi live_at'i yalnızca Live'da yazar."""
    tid = make_task(admin)
    as_user(admin, "dev1", "dev123")
    admin.post(f"/tasks/{tid}/move", data={"target": "Testing", "note": ""})
    as_user(admin, "qa1", "qa123")
    admin.post(f"/tasks/{tid}/move", data={"target": "QA Approved", "note": ""})
    assert db_one("SELECT live_at FROM tasks WHERE id=?", tid)[0] is None
    as_user(admin, "admin", "admin123")
    admin.post(f"/tasks/{tid}/move", data={"target": "Live", "note": ""})
    assert db_one("SELECT status, live_at IS NOT NULL FROM tasks WHERE id=?", tid) == ("Live", 1)
    with open(os.path.join(ROOT, "app.py"), encoding="utf-8") as fh:
        assert 'execute(f"' not in fh.read()


def test_b09_reset_asks_for_confirmation(seeded):
    """TC-120 (B-09): onaysız reset hiçbir şey silmez; EVET ya da --yes ile siler."""
    env = {"TASKFLOW_DB": _tmp.name}
    tasks = db_one("SELECT COUNT(*) FROM tasks")[0]
    assert reset.main([], ask=lambda _: "hayır", environ=env) == 1
    assert db_one("SELECT COUNT(*) FROM tasks")[0] == tasks > 0
    assert reset.main([], ask=lambda _: " evet ", environ=env) == 0
    assert db_one("SELECT COUNT(*) FROM tasks")[0] == 0
    assert db_one("SELECT COUNT(*) FROM retests")[0] == 0
    assert db_one("SELECT COUNT(*) FROM users")[0] == 5           # kullanıcılar kalır
    assert reset.main(["--yes"], ask=lambda _: pytest.fail("sormamalı"), environ=env) == 0


def test_b09_reset_on_empty_database(tmp_path):
    """TC-121 (B-09): tabloları olmayan boş veritabanında reset çökmez."""
    path = str(tmp_path / "bos.db")
    sqlite3.connect(path).close()
    assert reset.main(["--yes"], environ={"TASKFLOW_DB": path}) == 0


def test_b10_assign_history_names_old_and_new(admin):
    """TC-122 (B-10): atama geçmiş notunda eski ve yeni kişi adı yazar."""
    tid = make_task(admin, assignee_id="2")
    admin.post(f"/tasks/{tid}/assign", data={"assignee_id": "3"})
    admin.post(f"/tasks/{tid}/assign", data={"assignee_id": ""})
    con = sqlite3.connect(_tmp.name)
    notes = [r[0] for r in con.execute("SELECT note FROM history WHERE task_id=? AND note "
                                       "LIKE 'Atanan%' ORDER BY id", (tid,))]
    con.close()
    assert notes == ["Atanan kişi değiştirildi: Ali Yılmaz → Ayşe Demir",
                     "Atanan kişi değiştirildi: Ayşe Demir → Atanmamış"]
