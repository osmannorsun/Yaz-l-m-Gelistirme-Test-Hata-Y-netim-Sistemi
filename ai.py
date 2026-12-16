"""Defect metni için yapay zeka analizi (Issue #31). Flask'tan bağımsızdır.

Standart kütüphane (urllib) ile istek atar; ek paket gerekmez. İki API biçimi desteklenir:
  anthropic : Anthropic Messages API (varsayılan)
  openai    : OpenAI uyumlu Chat Completions API (OpenAI, Groq, Gemini'nin OpenAI uç noktası...)
Ayarlar ortam değişkenlerinden okunur:
  AI_PROVIDER        anthropic | openai | groq | gemini (varsayılan: anthropic)
  AI_API_KEY         API anahtarı (anthropic için ANTHROPIC_API_KEY de okunur)
  AI_MODEL           model adı (anthropic dışındaki sağlayıcılarda zorunlu)
  AI_API_URL         uç nokta (boşsa sağlayıcının varsayılanı)
Her hata AIError olarak yükseltilir; çağıran taraf mesajı gösterip uygulamayı çökertmez.
Komut satırından gerçek servisi denemek için: python ai.py "başlık" "adımlar"
"""
import json
import os
import urllib.error
import sys
import urllib.request

from defect_flow import PRIORITIES, SEVERITIES

API_URL = "https://api.anthropic.com/v1/messages"
MODEL = "claude-haiku-5-5"
MAX_TEXT = 4000
# Bazı sağlayıcılar (ör. Groq, Cloudflare arkasında) varsayılan "Python-urllib" kimliğini
# 403 ile engeller; bu yüzden uygulama kendi kimliğini gönderir.
USER_AGENT = "TaskFlow/1.0"
# Düşünme adımı olan modeller (ör. openai/gpt-oss-20b) yanıttan önce token harcar;
# 600 sınırında JSON yarım kalabiliyordu, 1500 ile Groq'ta tam yanıt alındı.
MAX_TOKENS = 1500
MAX_DETAIL = 200
# sağlayıcı -> (API biçimi, varsayılan uç nokta). Model adı sağlayıcıya göre değiştiği için
# OpenAI uyumlu sağlayıcılarda varsayılan model verilmez; AI_MODEL ile seçilir.
PROVIDERS = {
    "anthropic": ("anthropic", API_URL),
    "openai": ("openai", "https://api.openai.com/v1/chat/completions"),
    "groq": ("openai", "https://api.groq.com/openai/v1/chat/completions"),
    "gemini": ("openai",
               "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"),
}


class AIError(Exception):
    """AI servisine ulaşılamadı ya da yanıt kullanılamaz."""


def build_prompt(title, description, modules, known):
    """Modele gönderilecek istemi kurar. known: [(id, başlık), ...] mevcut defect'ler."""
    known_lines = "\n".join(f"{i}: {t}" for i, t in known) or "(yok)"
    return (
        "Sen bir yazılım kalite (SQA) uzmanısın. Aşağıdaki hata kaydını analiz et.\n"
        f"Başlık: {title[:MAX_TEXT]}\n"
        f"Açıklama/adımlar: {description[:MAX_TEXT]}\n"
        f"Önem seçenekleri: {', '.join(SEVERITIES)}\n"
        f"Öncelik seçenekleri: {', '.join(PRIORITIES)}\n"
        f"Modül seçenekleri: {', '.join(modules) or '(yok)'}\n"
        f"Mevcut defect'ler (id: başlık):\n{known_lines}\n\n"
        "Yalnızca şu anahtarları içeren TEK bir JSON nesnesi döndür, başka metin yazma:\n"
        '{"severity": "...", "priority": "...", "module": "... veya null", '
        '"duplicate_of": "mevcut defect id veya null", '
        '"analysis": "olası neden, 1-2 cümle Türkçe", '
        '"suggestion": "önerilen çözüm, 1-2 cümle Türkçe"}'
    )


def error_detail(exc):
    """HTTP hata yanıtından kısa, tek satırlık açıklama çıkarır (yoksa boş metin)."""
    try:
        raw = exc.read(2000).decode("utf-8", "replace")
    except Exception:  # noqa: BLE001 - gövde okunamazsa ayrıntısız devam edilir
        return ""
    try:
        data = json.loads(raw)
        err = data.get("error", data) if isinstance(data, dict) else data
        text = err.get("message", "") if isinstance(err, dict) else str(err)
    except ValueError:
        text = raw
    return " ".join(str(text).split())[:MAX_DETAIL]


def _post(url, headers, payload, timeout):
    """JSON POST yapar, yanıtı sözlük olarak döndürür; her hatayı AIError'a çevirir."""
    req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"),
                                 headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = error_detail(exc)
        suffix = f" ({detail})" if detail else ""
        raise AIError(f"servis HTTP {exc.code} hatası döndürdü{suffix}") from exc
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise AIError("servise ulaşılamadı (ağ hatası veya zaman aşımı)") from exc
    except ValueError as exc:
        raise AIError("servis geçersiz yanıt döndürdü") from exc


def anthropic_text(data):
    """Anthropic Messages yanıtından metni çıkarır."""
    try:
        return "".join(b.get("text", "") for b in data["content"] if b.get("type") == "text")
    except (KeyError, TypeError, AttributeError) as exc:
        raise AIError("yanıt beklenen biçimde değil") from exc


def openai_text(data):
    """OpenAI uyumlu Chat Completions yanıtından metni çıkarır."""
    try:
        text = data["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError) as exc:
        raise AIError("yanıt beklenen biçimde değil") from exc
    if not isinstance(text, str):
        raise AIError("yanıt beklenen biçimde değil")
    return text


def parse_response(data, modules, known):
    """Anthropic yanıtını doğrulayıp analiz sözlüğüne çevirir; geçersizse AIError yükseltir."""
    return parse_text(anthropic_text(data), modules, known)


def parse_text(text, modules, known):
    """Model metnindeki JSON'u doğrulayıp analiz sözlüğüne çevirir (sağlayıcıdan bağımsız)."""
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end <= start:
        raise AIError("yanıtta JSON bulunamadı")
    try:
        raw = json.loads(text[start:end + 1])
    except ValueError as exc:
        raise AIError("yanıttaki JSON okunamadı") from exc
    if raw.get("severity") not in SEVERITIES or raw.get("priority") not in PRIORITIES:
        raise AIError("önem/öncelik değeri geçersiz")
    analysis, suggestion = raw.get("analysis"), raw.get("suggestion")
    if not (isinstance(analysis, str) and analysis.strip()
            and isinstance(suggestion, str) and suggestion.strip()):
        raise AIError("analiz veya çözüm önerisi boş")
    module = raw.get("module") if raw.get("module") in modules else None
    titles = dict(known)
    dup = raw.get("duplicate_of")
    try:
        dup = int(dup) if dup is not None else None
    except (TypeError, ValueError):
        dup = None
    if dup not in titles:
        dup = None
    return {"severity": raw["severity"], "priority": raw["priority"], "module": module,
            "duplicate_of": dup, "duplicate_title": titles.get(dup),
            "analysis": analysis.strip(), "suggestion": suggestion.strip()}


def settings(environ, api_key=None, url=None, model=None):
    """Ortam değişkenlerinden (ve verilen değerlerden) bağlantı ayarlarını kurar.

    Dönen sözlük: provider, style ('anthropic'/'openai'), key, url, model.
    Eksik/geçersiz ayar AIError yükseltir; bu durumda hiç istek atılmaz.
    """
    provider = (environ.get("AI_PROVIDER") or "anthropic").strip().lower()
    if provider not in PROVIDERS:
        raise AIError(f"bilinmeyen AI_PROVIDER: {provider} ({', '.join(PROVIDERS)})")
    style, default_url = PROVIDERS[provider]
    key = api_key or environ.get("AI_API_KEY")
    if style == "anthropic":
        key = key or environ.get("ANTHROPIC_API_KEY")
    if not key:
        raise AIError("API anahtarı tanımlı değil (AI_API_KEY)")
    chosen = model or environ.get("AI_MODEL") or (MODEL if style == "anthropic" else None)
    if not chosen:
        raise AIError(f"{provider} için model adı tanımlı değil (AI_MODEL)")
    return {"provider": provider, "style": style, "key": key, "model": chosen,
            "url": url or environ.get("AI_API_URL") or default_url}


def build_request(cfg, prompt):
    """Sağlayıcı biçimine göre (başlıklar, gövde) çiftini döndürür."""
    messages = [{"role": "user", "content": prompt}]
    if cfg["style"] == "anthropic":
        headers = {"content-type": "application/json", "x-api-key": cfg["key"],
                   "anthropic-version": "2023-06-01", "user-agent": USER_AGENT}
        return headers, {"model": cfg["model"], "max_tokens": MAX_TOKENS, "messages": messages}
    headers = {"content-type": "application/json", "user-agent": USER_AGENT,
               "authorization": "Bearer " + cfg["key"]}
    return headers, {"model": cfg["model"], "max_tokens": MAX_TOKENS, "temperature": 0.2,
                     "messages": messages}


def analyze(title, description, modules, known, api_key=None, url=None, model=None,
            timeout=20, environ=None):
    """Defect metnini analiz eder ve sonuç sözlüğünü döndürür (hata: AIError)."""
    cfg = settings(os.environ if environ is None else environ, api_key, url, model)
    headers, payload = build_request(cfg, build_prompt(title, description, modules, known))
    data = _post(cfg["url"], headers, payload, timeout)
    text = anthropic_text(data) if cfg["style"] == "anthropic" else openai_text(data)
    return parse_text(text, modules, known)


def main(argv, environ=None, out=print):
    """Gerçek servisi elle denemek için komut satırı girişi; başarılıysa 0 döner."""
    if len(argv) < 2:
        out('Kullanım: python ai.py "başlık" "tekrarlama adımları"')
        return 2
    try:
        result = analyze(argv[0], argv[1], [], [], environ=environ)
    except AIError as exc:
        out(f"AI analizi alınamadı: {exc}")
        return 1
    out(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
