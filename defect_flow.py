"""Defect yaşam döngüsü ve doğrulama kuralları (Flask'tan bağımsız) - Issue #28."""

DEFECT_STATUSES = ["Açık", "İnceleniyor", "Test Bekliyor", "Tekrar Açıldı", "Kapandı"]
SEVERITIES = ["Minor", "Major", "Critical"]
PRIORITIES = ["Low", "Medium", "High", "Critical"]
ENVIRONMENTS = ["Test", "Canlı Ortam"]
OPEN_STATUSES = ("Açık", "İnceleniyor", "Test Bekliyor", "Tekrar Açıldı")

# durum -> [(hedef durum, izinli rol)]
# Yazılımcı hiçbir yerde "Kapandı"ya geçiremez; kapatma yalnızca QA'dadır.
DEFECT_TRANSITIONS = {
    "Açık": [("İnceleniyor", "developer")],
    "İnceleniyor": [("Test Bekliyor", "developer")],
    "Test Bekliyor": [("Kapandı", "qa"), ("Tekrar Açıldı", "qa")],
    "Tekrar Açıldı": [("İnceleniyor", "developer")],
    "Kapandı": [],
}

# Formda zorunlu alanlar: alan adı -> ekranda görünen ad
REQUIRED_FIELDS = {
    "title": "Başlık",
    "description": "Tekrarlama adımları",
    "severity": "Önem",
    "priority": "Öncelik",
}
MAX_TITLE = 200


def allowed_defect_moves(status, role, is_assignee):
    """Verilen rolün defect'i hangi duruma geçirebileceğini döndürür.

    admin: tabloda tanımlı tüm geçişler. developer: yalnızca kendisine atanmış defect'te.
    qa: kendi geçişleri. Diğer roller (ör. ops) hiçbir geçiş yapamaz.
    """
    out = []
    for target, needed in DEFECT_TRANSITIONS.get(status, []):
        if role == "admin":
            out.append(target)
        elif role == needed and (needed != "developer" or is_assignee):
            out.append(target)
    return out


def validate_defect_form(form):
    """Form verisini doğrular; hata mesajlarının listesini döndürür (boşsa geçerli)."""
    errors = []
    for key, label in REQUIRED_FIELDS.items():
        if not (form.get(key) or "").strip():
            errors.append(f"{label} boş bırakılamaz.")
    title = (form.get("title") or "").strip()
    if len(title) > MAX_TITLE:
        errors.append(f"Başlık en fazla {MAX_TITLE} karakter olabilir.")
    severity = (form.get("severity") or "").strip()
    if severity and severity not in SEVERITIES:
        errors.append("Geçersiz önem değeri.")
    priority = (form.get("priority") or "").strip()
    if priority and priority not in PRIORITIES:
        errors.append("Geçersiz öncelik değeri.")
    return errors
