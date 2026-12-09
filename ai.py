"""Defect metni için yapay zeka analizi (Issue #31). Flask'tan bağımsızdır.

Anthropic Messages API'sine standart kütüphane (urllib) ile istek atar; ek paket gerekmez.
Ayarlar ortam değişkenlerinden okunur:
  ANTHROPIC_API_KEY  API anahtarı (zorunlu)
  AI_MODEL           model adı (varsayılan: claude-haiku-5-5)
  AI_API_URL         uç nokta (varsayılan: https://api.anthropic.com/v1/messages)
Her hata AIError olarak yükseltilir; çağıran taraf mesajı gösterip uygulamayı çökertmez.
"""
import json
import os
import urllib.error
import urllib.request

from defect_flow import PRIORITIES, SEVERITIES

API_URL = "https://api.anthropic.com/v1/messages"
MODEL = "claude-haiku-5-5"
MAX_TEXT = 4000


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


def _post(url, headers, payload, timeout):
    """JSON POST yapar, yanıtı sözlük olarak döndürür; her hatayı AIError'a çevirir."""
    req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"),
                                 headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        raise AIError(f"servis HTTP {exc.code} hatası döndürdü") from exc
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise AIError("servise ulaşılamadı (ağ hatası veya zaman aşımı)") from exc
    except ValueError as exc:
        raise AIError("servis geçersiz yanıt döndürdü") from exc


def parse_response(data, modules, known):
    """API yanıtını doğrulayıp analiz sözlüğüne çevirir; geçersizse AIError yükseltir."""
    try:
        text = "".join(b.get("text", "") for b in data["content"] if b.get("type") == "text")
    except (KeyError, TypeError, AttributeError) as exc:
        raise AIError("yanıt beklenen biçimde değil") from exc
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


def analyze(title, description, modules, known, api_key=None, url=None, model=None,
            timeout=20):
    """Defect metnini analiz eder ve sonuç sözlüğünü döndürür (hata: AIError)."""
    key = api_key or os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        raise AIError("API anahtarı tanımlı değil (ANTHROPIC_API_KEY)")
    payload = {
        "model": model or os.environ.get("AI_MODEL", MODEL),
        "max_tokens": 600,
        "messages": [{"role": "user",
                      "content": build_prompt(title, description, modules, known)}],
    }
    headers = {"content-type": "application/json", "x-api-key": key,
               "anthropic-version": "2023-06-01"}
    data = _post(url or os.environ.get("AI_API_URL", API_URL), headers, payload, timeout)
    return parse_response(data, modules, known)
