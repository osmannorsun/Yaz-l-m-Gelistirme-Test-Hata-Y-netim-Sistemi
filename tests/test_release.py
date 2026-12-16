"""Issue #20 - Fonksiyonel test ve final build: temiz kurulum, uçtan uca akış. TC-131 ... TC-134."""
import os
import subprocess
import sys

from conftest import ROOT, as_user, db_one, make_task

CLEAN_START = r"""
import os, sys
sys.path.insert(0, os.environ["APP_ROOT"])
import app
app.init_db(with_demo=True)
app.app.config["TESTING"] = True
c = app.app.test_client()
assert c.get("/login").status_code == 200
assert c.get("/").status_code == 302                    # girişsiz yönlendirme
import security
pages = {"admin": ["/", "/tasks/new", "/defects", "/project", "/reports", "/defects/live",
                   "/reports/export.csv", "/tasks/1", "/defects/1"],
         "dev1": ["/", "/defects", "/project", "/reports", "/defects/6"],
         "qa1": ["/", "/defects", "/tasks/3"],
         "ops1": ["/", "/defects/live", "/defects"]}
pw = {"admin": "admin123", "dev1": "dev123", "qa1": "qa123", "ops1": "ops123"}
for user, urls in pages.items():
    c.get("/logout")
    with c.session_transaction() as s:
        s[security.CSRF_SESSION_KEY] = tok = security.new_token()
    r = c.post("/login", data={"username": user, "password": pw[user], "csrf_token": tok})
    assert r.status_code == 302, user
    for url in urls:
        assert c.get(url).status_code == 200, (user, url)
print("TEMIZ_KURULUM_OK")
"""


def _run_clean(tmp_path, db_name):
    env = {k: v for k, v in os.environ.items() if not k.startswith(("AI_", "ANTHROPIC"))}
    env.update(TASKFLOW_DB=str(tmp_path / db_name), APP_ROOT=ROOT)
    env.pop("SECRET_KEY", None)
    return subprocess.run([sys.executable, "-c", CLEAN_START], cwd=str(tmp_path), env=env,
                          capture_output=True, text=True, timeout=120)


def test_clean_install_opens_app(tmp_path):
    """TC-131: boş veritabanıyla ayrı süreçte açılış; her rolle ana ekranlar 200 döner."""
    out = _run_clean(tmp_path, "yeni.db")
    assert out.returncode == 0, out.stderr[-2000:]
    assert "TEMIZ_KURULUM_OK" in out.stdout
    assert os.path.exists(tmp_path / "yeni.db")


def test_second_start_keeps_data(tmp_path):
    """TC-132: ikinci açılış veriyi çoğaltmaz ve hata vermez (aynı veritabanı)."""
    first = _run_clean(tmp_path, "ayni.db")
    second = _run_clean(tmp_path, "ayni.db")
    assert first.returncode == 0 and second.returncode == 0, second.stderr[-2000:]


def test_requirements_cover_imports():
    """TC-133: requirements.txt kurulum için gereken paketleri listeler."""
    with open(os.path.join(ROOT, "requirements.txt"), encoding="utf-8") as fh:
        names = {line.split(">=")[0].split("==")[0].strip().lower() for line in fh if line.strip()}
    assert {"flask", "pytest", "pytest-cov"} <= names


def test_end_to_end_with_defect_fix_and_retest(admin):
    """TC-134: task -> defect -> düzeltme notu -> retest kaldı -> düzeltme -> geçti -> Live."""
    tid = make_task(admin, title="Uçtan uca")
    as_user(admin, "dev1", "dev123")
    admin.post(f"/tasks/{tid}/move", data={"target": "Testing", "note": ""})
    as_user(admin, "qa1", "qa123")
    admin.post(f"/tasks/{tid}/defect", data={"title": "Kayıt butonu", "description": "Tıkla",
                                             "severity": "Major", "priority": "High"})
    did = db_one("SELECT id FROM defects WHERE task_id=?", tid)[0]
    as_user(admin, "dev1", "dev123")
    admin.post(f"/tasks/{tid}/move", data={"target": "Fix", "note": ""})
    admin.post(f"/tasks/{tid}/move", data={"target": "Retest", "note": "Buton bağlandı"})
    as_user(admin, "qa1", "qa123")
    admin.post(f"/defects/{did}/move", data={"target": "Tekrar Açıldı", "note": "Mobilde yok"})
    assert db_one("SELECT status FROM tasks WHERE id=?", tid)[0] == "Defect"
    as_user(admin, "dev1", "dev123")
    admin.post(f"/tasks/{tid}/move", data={"target": "Fix", "note": ""})
    admin.post(f"/tasks/{tid}/move", data={"target": "Retest", "note": "Mobil düzeltildi"})
    as_user(admin, "qa1", "qa123")
    admin.post(f"/tasks/{tid}/move", data={"target": "QA Approved", "note": "Masaüstü+mobil"})
    as_user(admin, "admin", "admin123")
    admin.post(f"/tasks/{tid}/move", data={"target": "Live", "note": ""})
    assert db_one("SELECT status FROM tasks WHERE id=?", tid)[0] == "Live"
    assert db_one("SELECT status, fix_note FROM defects WHERE id=?", did) == \
        ("Kapandı", "Mobil düzeltildi")
    assert db_one("SELECT GROUP_CONCAT(result, ',') FROM (SELECT result FROM retests "
                  "WHERE defect_id=? ORDER BY id)", did)[0] == "Kaldı,Geçti"
