"""Ortak test araçları: geçici veritabanı, oturum yardımcıları, CSRF'li test istemcisi."""
import os
import sys
import tempfile

import pytest
from flask.testing import FlaskClient

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

# Testler gerçek jira-demo.db'yi bozmasın diye geçici veritabanı kullanılır.
_tmp = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
_tmp.close()
os.environ["TASKFLOW_DB"] = _tmp.name

import app as app_module  # noqa: E402
import security  # noqa: E402


class CsrfClient(FlaskClient):
    """POST isteklerine oturumdaki CSRF jetonunu ekler (Issue #17 / B-04).

    Tarayıcı jetonu formdaki gizli alandan gönderir; test istemcisi aynısını yapar.
    Jetonsuz isteği denemek için ``post(..., csrf=False)`` kullanılır.
    """

    def post(self, *args, csrf=True, **kwargs):
        if csrf:
            with self.session_transaction() as sess:
                token = sess.setdefault(security.CSRF_SESSION_KEY, security.new_token())
            data = dict(kwargs.get("data") or {})
            data.setdefault(security.CSRF_FIELD, token)
            kwargs["data"] = data
        return super().post(*args, **kwargs)


AI_ENV = ("AI_PROVIDER", "AI_API_KEY", "AI_MODEL", "AI_API_URL", "ANTHROPIC_API_KEY")


@pytest.fixture(autouse=True)
def _no_real_ai_settings(monkeypatch):
    """Geliştiricinin gerçek AI ayarları testlere sızmasın; testler gerçek servise gitmesin."""
    for name in AI_ENV:
        monkeypatch.delenv(name, raising=False)


@pytest.fixture
def client():
    if os.path.exists(_tmp.name):
        os.remove(_tmp.name)
    app_module.app.config["TESTING"] = True
    app_module.app.test_client_class = CsrfClient
    app_module.init_db()
    with app_module.app.test_client() as c:
        yield c


def login(client, username, password):
    return client.post("/login", data={"username": username, "password": password})


@pytest.fixture
def admin(client):
    login(client, "admin", "admin123")
    return client


def make_task(client, title="Test task", assignee_id="2", priority="High"):
    """Admin olarak task açar, id'sini döner (dev1 id=2)."""
    r = client.post("/tasks/new", data={"title": title, "description": "aciklama",
                                        "priority": priority, "assignee_id": assignee_id})
    assert r.status_code == 302
    return int(r.headers["Location"].rstrip("/").split("/")[-1])


def as_user(client, username, password):
    client.get("/logout")
    login(client, username, password)


def db_one(sql, *args):
    import sqlite3
    con = sqlite3.connect(_tmp.name)
    try:
        return con.execute(sql, args).fetchone()
    finally:
        con.close()


@pytest.fixture
def seeded(admin):
    """Admin oturumu açık, örnek proje verisi yüklü istemci (Issue #34/#35)."""
    import sqlite3
    import seed
    con = sqlite3.connect(_tmp.name)
    seed.seed_demo(con)
    con.commit()
    con.close()
    return admin
