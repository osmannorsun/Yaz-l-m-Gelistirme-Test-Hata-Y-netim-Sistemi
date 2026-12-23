"""Güvenlik ayarları ve CSRF koruması (Issue #17: B-02, B-03, B-04).

Kurallar Flask'tan bağımsız fonksiyonlardır; ``register`` yalnızca onları uygulamaya bağlar.
  B-02: SECRET_KEY ortam değişkeni yoksa sabit bir değer yerine her açılışta rastgele
        anahtar üretilir (oturumlar yeniden başlatmada düşer, ama tahmin edilemez).
  B-03: Hata ayıklama modu sabit açık değildir; yalnızca TASKFLOW_DEBUG=1 ile açılır.
  B-04: Her POST isteği oturumdaki CSRF jetonunu taşımalıdır; yoksa 400 döner.
"""
import hmac
import secrets

CSRF_FIELD = "csrf_token"
CSRF_SESSION_KEY = "_csrf"
TRUE_VALUES = ("1", "true", "yes", "on", "evet")
SAFE_METHODS = ("GET", "HEAD", "OPTIONS")


def resolve_secret_key(environ):
    """SECRET_KEY ortam değişkenini döndürür; tanımlı değilse rastgele anahtar üretir."""
    key = (environ.get("SECRET_KEY") or "").strip()
    return key or secrets.token_hex(32)


def debug_enabled(environ):
    """Hata ayıklama modunun açık olup olmadığını ortam değişkeninden okur (varsayılan kapalı)."""
    return (environ.get("TASKFLOW_DEBUG") or "").strip().lower() in TRUE_VALUES


def new_token():
    """Tahmin edilemez yeni bir CSRF jetonu üretir."""
    return secrets.token_urlsafe(32)


def tokens_match(expected, given):
    """İki jetonu sabit zamanlı karşılaştırır; biri boşsa False döner."""
    if not expected or not given:
        return False
    return hmac.compare_digest(str(expected), str(given))


def csrf_ok(method, session_token, form_token):
    """İsteğin CSRF kontrolünden geçip geçmediğini döndürür (güvenli metotlar her zaman geçer)."""
    if method.upper() in SAFE_METHODS:
        return True
    return tokens_match(session_token, form_token)


def register(app):
    """CSRF kontrolünü ve şablonlardaki ``csrf_token()`` fonksiyonunu uygulamaya bağlar."""
    from flask import abort, request, session

    def csrf_token():
        """Oturumdaki CSRF jetonunu döndürür; yoksa üretir."""
        if CSRF_SESSION_KEY not in session:
            session[CSRF_SESSION_KEY] = new_token()
        return session[CSRF_SESSION_KEY]

    @app.before_request
    def check_csrf():
        """Güvenli olmayan isteklerde CSRF jetonunu doğrular; geçersizse 400."""
        if not csrf_ok(request.method, session.get(CSRF_SESSION_KEY),
                       request.form.get(CSRF_FIELD)):
            abort(400, description="CSRF jetonu eksik veya geçersiz. Sayfayı yenileyin.")

    app.jinja_env.globals["csrf_token"] = csrf_token
    return csrf_token
