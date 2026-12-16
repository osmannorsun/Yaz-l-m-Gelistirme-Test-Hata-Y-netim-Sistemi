"""Saat dilimi kuralları (Flask'tan bağımsız).

Veritabanı tüm zaman damgalarını UTC tutar (SQLite CURRENT_TIMESTAMP UTC'dir; örnek veri de
UTC yazar). Ekranda, CSV'de ve rapor gün gruplamasında yerel saat kullanılır.
Yerel saat dilimi TASKFLOW_TZ ortam değişkeninden okunur (varsayılan Europe/Istanbul).
Windows'ta saat dilimi veritabanı (tzdata) yoksa Türkiye'nin sabit UTC+3 farkı kullanılır.
"""
import os
from datetime import datetime, timedelta, timezone

DEFAULT_TZ = "Europe/Istanbul"
FALLBACK = timezone(timedelta(hours=3), "UTC+03:00")
FORMAT = "%Y-%m-%d %H:%M:%S"


def local_zone(environ=None):
    """Yerel saat dilimi nesnesini döndürür; bulunamazsa sabit UTC+3."""
    name = ((environ if environ is not None else os.environ).get("TASKFLOW_TZ")
            or DEFAULT_TZ)
    try:
        from zoneinfo import ZoneInfo
        return ZoneInfo(name)
    except Exception:  # noqa: BLE001 - tzdata yoksa ya da ad geçersizse
        return FALLBACK


def utc_now():
    """Şu anki UTC zamanını saat dilimi bilgisi olmadan döndürür (SQLite biçimiyle uyumlu)."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


def local_today(zone=None):
    """Yerel saat dilimine göre bugünün tarihini döndürür."""
    return datetime.now(timezone.utc).astimezone(zone or local_zone()).date()


def to_local(text, zone=None):
    """'YYYY-MM-DD HH:MM:SS' UTC metnini yerel saate çevirir; boşsa None, bozuksa aynen döner."""
    if not text:
        return None
    try:
        moment = datetime.strptime(str(text)[:19], FORMAT)
    except ValueError:
        return text
    zone = zone or local_zone()
    return moment.replace(tzinfo=timezone.utc).astimezone(zone).strftime(FORMAT)


def sqlite_offset(zone=None, at=None):
    """SQLite date()/datetime() için yerel saat farkı değiştiricisi, ör. '+180 minutes'."""
    zone = zone or local_zone()
    at = at or datetime.now(timezone.utc)
    minutes = int(at.astimezone(zone).utcoffset().total_seconds() // 60)
    return f"{minutes:+d} minutes"
