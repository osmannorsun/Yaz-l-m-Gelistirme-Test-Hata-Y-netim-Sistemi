"""Task iş akışı ve form kuralları (Flask'tan bağımsız) - Issue #8, #9, #17.

Durum tablosu ve geçiş kuralları daha önce app.py içindeydi; Issue #17 kapsamında
(kod sadeleştirme, B-05/B-06/B-10) buraya taşındı. app.py aynı adları buradan alır.
"""

STATUSES = ["Development", "Testing", "Defect", "Fix", "Retest", "QA Approved", "Rejected",
            "Live"]
# durum -> [(hedef durum, izinli rol)]  (Defect'e geçiş, hata formu ile yapılır)
TRANSITIONS = {
    "Development": [("Testing", "developer")],
    "Testing": [("QA Approved", "qa"), ("Rejected", "qa")],
    "Defect": [("Fix", "developer")],
    "Fix": [("Retest", "developer")],
    "Retest": [("QA Approved", "qa"), ("Rejected", "qa")],
    "QA Approved": [("Live", "admin")],
    "Rejected": [("Development", "admin")],
}
DEFECT_FROM = {"Testing", "Retest"}
TASK_PRIORITIES = ["Low", "Medium", "High", "Critical"]
MAX_TITLE = 200


def allowed_task_moves(status, role, is_assignee):
    """Rolün task'ı hangi durumlara geçirebileceğini döndürür.

    admin tablodaki tüm geçişleri yapar; developer yalnızca kendisine atanmış task'ta.
    """
    out = []
    for target, needed in TRANSITIONS.get(status, []):
        if role == "admin" or (role == needed and (needed != "developer" or is_assignee)):
            out.append(target)
    return out


def validate_task_form(form, developer_ids):
    """Yeni task formunu doğrular (B-05, B-06); hata mesajlarının listesini döndürür.

    developer_ids: geçerli developer kullanıcı id'lerinin kümesi (int).
    """
    errors = []
    title = (form.get("title") or "").strip()
    if not title:
        errors.append("Başlık boş bırakılamaz.")
    elif len(title) > MAX_TITLE:
        errors.append(f"Başlık en fazla {MAX_TITLE} karakter olabilir.")
    if (form.get("priority") or "") not in TASK_PRIORITIES:
        errors.append("Geçersiz öncelik değeri.")
    if not valid_assignee(form.get("assignee_id"), developer_ids):
        errors.append("Atanan kişi bir developer olmalıdır.")
    return errors


def valid_assignee(raw, developer_ids):
    """Boş (atanmamış) ya da geçerli bir developer id'si ise True döner (B-06)."""
    raw = (raw or "").strip()
    if not raw:
        return True
    return raw.isdigit() and int(raw) in developer_ids


def assign_note(old_name, new_name):
    """Atama değişikliği için geçmiş notunu eski ve yeni kişiyle yazar (B-10)."""
    return f"Atanan kişi değiştirildi: {old_name or 'Atanmamış'} → {new_name or 'Atanmamış'}"
