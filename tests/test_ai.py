"""Issue #31 - Yapay zeka analizi (gerçek servis yerine yerel sahte sunucu kullanılır)."""
import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

import ai
from conftest import as_user, db_one

MODULES = ["Kullanıcı Girişi", "Raporlama"]
KNOWN = [(1, "Giriş butonu çalışmıyor"), (2, "Rapor boş")]
GOOD = {"severity": "Critical", "priority": "High", "module": "Kullanıcı Girişi",
        "duplicate_of": 1, "analysis": "Olay dinleyici bağlanmıyor.",
        "suggestion": "Butona olay dinleyiciyi bağlayın."}


def _api_reply(payload):
    return {"content": [{"type": "text", "text": json.dumps(payload, ensure_ascii=False)}]}


def test_parse_valid_response():
    out = ai.parse_response(_api_reply(GOOD), MODULES, KNOWN)
    assert out["severity"] == "Critical" and out["duplicate_of"] == 1
    assert out["duplicate_title"] == "Giriş butonu çalışmıyor"


def test_parse_ignores_unknown_module_and_duplicate():
    data = _api_reply({**GOOD, "module": "Olmayan", "duplicate_of": 99})
    out = ai.parse_response(data, MODULES, KNOWN)
    assert out["module"] is None and out["duplicate_of"] is None


@pytest.mark.parametrize("bad", [
    {"content": []},
    {"content": [{"type": "text", "text": "JSON yok"}]},
    _api_reply({**GOOD, "severity": "Blocker"}),
    _api_reply({**GOOD, "suggestion": ""}),
    {"nope": 1},
])
def test_parse_rejects_bad_responses(bad):
    with pytest.raises(ai.AIError):
        ai.parse_response(bad, MODULES, KNOWN)


def test_missing_api_key_raises(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    with pytest.raises(ai.AIError):
        ai.analyze("t", "d", MODULES, KNOWN)


class _Stub(BaseHTTPRequestHandler):
    seen = {}
    status = 200

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        _Stub.seen = {"key": self.headers.get("x-api-key"), "model": body["model"],
                      "ver": self.headers.get("anthropic-version"),
                      "prompt": body["messages"][0]["content"]}
        self.send_response(_Stub.status)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(_api_reply(GOOD)).encode("utf-8"))

    def log_message(self, *args):
        pass


@pytest.fixture
def stub(monkeypatch):
    server = HTTPServer(("127.0.0.1", 0), _Stub)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    _Stub.status = 200
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    monkeypatch.setenv("AI_API_URL", f"http://127.0.0.1:{server.server_port}/v1/messages")
    yield _Stub
    server.shutdown()
    server.server_close()


def test_request_shape_sent_to_service(stub):
    out = ai.analyze("Giriş olmuyor", "adımlar", MODULES, KNOWN)
    assert out["priority"] == "High"
    assert stub.seen["key"] == "test-key" and stub.seen["ver"] == "2023-06-01"
    assert "Giriş olmuyor" in stub.seen["prompt"] and "Raporlama" in stub.seen["prompt"]


def test_http_error_becomes_ai_error(stub):
    stub.status = 500
    with pytest.raises(ai.AIError):
        ai.analyze("t", "d", MODULES, KNOWN)


def test_unreachable_service_becomes_ai_error(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "k")
    monkeypatch.setenv("AI_API_URL", "http://127.0.0.1:9/v1/messages")
    with pytest.raises(ai.AIError):
        ai.analyze("t", "d", MODULES, KNOWN, timeout=2)


def test_route_stores_and_shows_analysis(seeded, stub):
    as_user(seeded, "qa1", "qa123")
    assert seeded.post("/defects/4/analyze").status_code == 302
    saved = json.loads(db_one("SELECT ai_analysis FROM defects WHERE id=4")[0])
    assert saved["suggestion"] == GOOD["suggestion"]
    html = seeded.get("/defects/4").get_data(as_text=True)
    assert "Olay dinleyici bağlanmıyor." in html and "Yapay Zeka Analizi" in html


def test_route_survives_service_failure(seeded, stub):
    stub.status = 503
    as_user(seeded, "qa1", "qa123")
    r = seeded.post("/defects/4/analyze", follow_redirects=True)
    assert r.status_code == 200
    assert "Yapay zeka analizi alınamadı" in r.get_data(as_text=True)
    assert db_one("SELECT ai_analysis FROM defects WHERE id=4")[0] is None


def test_route_without_key_shows_message_not_crash(seeded, monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    as_user(seeded, "dev2", "dev123")
    r = seeded.post("/defects/4/analyze", follow_redirects=True)
    assert r.status_code == 200 and "API anahtarı tanımlı değil" in r.get_data(as_text=True)


def test_ops_cannot_use_analysis(seeded):
    as_user(seeded, "ops1", "ops123")
    assert seeded.post("/defects/3/analyze").status_code == 403


def test_parse_handles_broken_json_text_and_text_duplicate_id():
    broken = {"content": [{"type": "text", "text": "{bozuk: json}"}]}
    with pytest.raises(ai.AIError):
        ai.parse_response(broken, MODULES, KNOWN)
    odd = _api_reply({**GOOD, "duplicate_of": "abc"})
    assert ai.parse_response(odd, MODULES, KNOWN)["duplicate_of"] is None


def test_non_json_service_body_becomes_ai_error(stub, monkeypatch):
    monkeypatch.setattr(_Stub, "do_POST", _plain_text_reply)
    with pytest.raises(ai.AIError):
        ai.analyze("t", "d", MODULES, KNOWN)


def _plain_text_reply(self):
    self.rfile.read(int(self.headers["Content-Length"]))
    self.send_response(200)
    self.end_headers()
    self.wfile.write(b"bu json degil")
