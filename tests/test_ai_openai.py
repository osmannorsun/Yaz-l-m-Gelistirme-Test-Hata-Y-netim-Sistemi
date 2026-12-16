"""Issue #31 - OpenAI uyumlu sağlayıcı (Groq/Gemini/OpenAI) desteği. TC-123 ... TC-130, TC-140/141.

Gerçek servise istek atılmaz: yerel sahte HTTP sunucusu Chat Completions biçiminde yanıt verir.
Bu testler istek biçimini ve hata yollarını doğrular; gerçek sağlayıcıyla çalıştığını
KANITLAMAZ (gerçek deneme için: python ai.py "başlık" "adımlar").
"""
import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

import ai
from conftest import as_user, db_one

MODULES = ["Kullanıcı Girişi", "Sepet ve Ödeme"]
KNOWN = [(1, "Giriş butonu çalışmıyor")]
GOOD = {"severity": "Critical", "priority": "High", "module": "Sepet ve Ödeme",
        "duplicate_of": None, "analysis": "Adet doğrulaması eksik.",
        "suggestion": "Adedi 1'den küçük girişleri reddedin."}


def _chat(content):
    return {"choices": [{"index": 0, "message": {"role": "assistant", "content": content}}]}


# ---------- Birim testleri ----------
def test_settings_providers_and_defaults():
    """TC-123: sağlayıcı seçimi, varsayılan uç noktalar ve anahtar önceliği."""
    groq = ai.settings({"AI_PROVIDER": "Groq", "AI_API_KEY": "k", "AI_MODEL": "m"})
    assert groq["style"] == "openai" and groq["url"].startswith("https://api.groq.com/")
    gem = ai.settings({"AI_PROVIDER": "gemini", "AI_API_KEY": "k", "AI_MODEL": "m"})
    assert "generativelanguage.googleapis.com" in gem["url"]
    anth = ai.settings({"ANTHROPIC_API_KEY": "a"})
    assert anth["style"] == "anthropic" and anth["model"] == ai.MODEL and anth["key"] == "a"
    assert ai.settings({"AI_API_KEY": "yeni", "ANTHROPIC_API_KEY": "eski"})["key"] == "yeni"
    custom = ai.settings({"AI_PROVIDER": "openai", "AI_API_KEY": "k", "AI_MODEL": "m",
                          "AI_API_URL": "http://yerel/v1/chat/completions"})
    assert custom["url"] == "http://yerel/v1/chat/completions"


@pytest.mark.parametrize("env,msg", [
    ({"AI_PROVIDER": "bilinmeyen", "AI_API_KEY": "k"}, "bilinmeyen AI_PROVIDER"),
    ({"AI_PROVIDER": "groq", "AI_MODEL": "m"}, "API anahtarı"),
    ({"AI_PROVIDER": "groq", "AI_API_KEY": "k"}, "model adı"),
    ({"AI_PROVIDER": "openai", "ANTHROPIC_API_KEY": "a", "AI_MODEL": "m"}, "API anahtarı"),
])
def test_settings_errors_before_any_request(env, msg):
    """TC-124: eksik/geçersiz ayarda istek atılmadan anlaşılır AIError yükselir."""
    with pytest.raises(ai.AIError, match=msg):
        ai.settings(env)


def test_openai_request_shape():
    """TC-125: OpenAI uyumlu istek Bearer başlığı ve Chat Completions gövdesi taşır."""
    cfg = ai.settings({"AI_PROVIDER": "openai", "AI_API_KEY": "k", "AI_MODEL": "m"})
    headers, body = ai.build_request(cfg, "istem")
    assert headers["authorization"] == "Bearer k" and "x-api-key" not in headers
    assert body["model"] == "m" and body["messages"] == [{"role": "user", "content": "istem"}]
    assert body["max_tokens"] == ai.MAX_TOKENS >= 1500     # düşünen modellerde yarım JSON olmasın


@pytest.mark.parametrize("bad", [{}, {"choices": []}, {"choices": [{"message": {}}]},
                                 {"choices": [{"message": {"content": None}}]}, []])
def test_openai_text_rejects_bad_shapes(bad):
    """TC-126: beklenmeyen Chat Completions yanıtları AIError olur."""
    with pytest.raises(ai.AIError):
        ai.openai_text(bad)


def test_parse_text_handles_code_fence():
    """TC-127: model JSON'u ``` içinde dönse de en az 2 alan (önem + öneri) çıkarılır."""
    text = "```json\n" + json.dumps(GOOD, ensure_ascii=False) + "\n```"
    out = ai.parse_text(text, MODULES, KNOWN)
    assert out["severity"] == "Critical" and out["suggestion"].startswith("Adedi")
    assert out["module"] == "Sepet ve Ödeme" and out["duplicate_of"] is None


# ---------- Sahte sunucu ile entegrasyon ----------
class _ChatStub(BaseHTTPRequestHandler):
    seen = {}
    status = 200
    reply = _chat(json.dumps(GOOD, ensure_ascii=False))

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        _ChatStub.seen = {"path": self.path, "auth": self.headers.get("Authorization"),
                          "ua": self.headers.get("User-Agent"),
                          "model": body.get("model"), "messages": body.get("messages")}
        self.send_response(_ChatStub.status)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(_ChatStub.reply).encode("utf-8"))

    def log_message(self, *args):
        pass


@pytest.fixture
def chat_stub(monkeypatch):
    server = HTTPServer(("127.0.0.1", 0), _ChatStub)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    _ChatStub.status, _ChatStub.reply = 200, _chat(json.dumps(GOOD, ensure_ascii=False))
    monkeypatch.setenv("AI_PROVIDER", "groq")
    monkeypatch.setenv("AI_API_KEY", "gsk-test")
    monkeypatch.setenv("AI_MODEL", "test-model")
    monkeypatch.setenv("AI_API_URL",
                       f"http://127.0.0.1:{server.server_port}/openai/v1/chat/completions")
    yield _ChatStub
    server.shutdown()
    server.server_close()


def test_route_saves_openai_analysis(seeded, chat_stub):
    """TC-128: defect ekranından analiz Chat Completions biçiminde gider, sonuç kaydedilir."""
    as_user(seeded, "qa1", "qa123")
    r = seeded.post("/defects/4/analyze", follow_redirects=True)
    html = r.get_data(as_text=True)
    assert r.status_code == 200 and "Adedi 1&#39;den küçük girişleri reddedin." in html
    assert chat_stub.seen["auth"] == "Bearer gsk-test"
    assert chat_stub.seen["model"] == "test-model"
    assert chat_stub.seen["path"] == "/openai/v1/chat/completions"
    assert "Adet 0 girilince" in chat_stub.seen["messages"][0]["content"]
    saved = json.loads(db_one("SELECT ai_analysis FROM defects WHERE id=4")[0])
    assert saved["severity"] == "Critical" and saved["suggestion"]


@pytest.mark.parametrize("status,reply,msg", [
    (500, {"error": "x"}, "HTTP 500"),
    (429, {"error": "rate"}, "HTTP 429"),
    (200, {"choices": []}, "beklenen biçimde değil"),
    (200, _chat("Üzgünüm, yardımcı olamam."), "JSON bulunamadı"),
    (200, _chat(json.dumps({**GOOD, "severity": "Blocker"})), "geçersiz"),
])
def test_route_survives_provider_errors(seeded, chat_stub, status, reply, msg):
    """TC-129: servis hatasında kullanıcı bilgilendirilir, uygulama çökmez, kayıt bozulmaz."""
    chat_stub.status, chat_stub.reply = status, reply
    as_user(seeded, "qa1", "qa123")
    before = db_one("SELECT title, status, ai_analysis FROM defects WHERE id=4")
    r = seeded.post("/defects/4/analyze", follow_redirects=True)
    html = r.get_data(as_text=True)
    assert r.status_code == 200 and "Yapay zeka analizi alınamadı" in html and msg in html
    assert db_one("SELECT title, status, ai_analysis FROM defects WHERE id=4") == before


def test_cli_entry(chat_stub, capsys):
    """TC-130: python ai.py ile elle deneme: argüman eksik 2, hata 1, başarı 0 döner."""
    assert ai.main([]) == 2
    assert ai.main(["t", "d"], environ={"AI_PROVIDER": "groq"}) == 1
    assert "API anahtarı" in capsys.readouterr().out
    assert ai.main(["Sepet toplamı negatif", "Adedi 0 yap"]) == 0
    assert '"severity": "Critical"' in capsys.readouterr().out


def test_request_sends_app_user_agent(seeded, chat_stub):
    """TC-140: istek 'TaskFlow/1.0' kimliğiyle gider (Groq 'Python-urllib' kimliğini 403 ile
    engelledi; bu değişiklikten sonra gerçek Groq çağrısı başarılı oldu, 16.12.2026)."""
    as_user(seeded, "qa1", "qa123")
    seeded.post("/defects/4/analyze")
    assert chat_stub.seen["ua"] == ai.USER_AGENT
    assert "urllib" not in chat_stub.seen["ua"].lower()


@pytest.mark.parametrize("reply,shown", [
    ({"error": {"message": "Model  bulunamadı\n(model_not_found)"}},
     "HTTP 404 hatası döndürdü (Model bulunamadı (model_not_found))"),
    ({"error": "erişim reddedildi"}, "HTTP 404 hatası döndürdü (erişim reddedildi)"),
    ({"x": 1}, "HTTP 404 hatası döndürdü"),            # açıklama yoksa ek yazılmaz
    ("<html>Erişim   engellendi</html>", "(<html>Erişim engellendi</html>)"),
])
def test_http_error_shows_short_reason(chat_stub, reply, shown):
    """TC-141: HTTP hata gövdesindeki açıklama kısaltılıp tek satır olarak mesaja eklenir."""
    chat_stub.status, chat_stub.reply = 404, reply
    with pytest.raises(ai.AIError) as exc:
        ai.analyze("t", "d", MODULES, KNOWN)
    assert shown in str(exc.value) and len(str(exc.value)) < 300
