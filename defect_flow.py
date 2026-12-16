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


# Issue #16/#19: hangi geçişte not zorunlu ve not ne olarak saklanır.
# "fix": developer'ın düzeltme açıklaması; "retest": QA'nın yeniden test sonucu.
NOTE_KIND = {"Test Bekliyor": "fix", "Kapandı": "retest", "Tekrar Açıldı": "retest"}
RETEST_RESULT = {"Kapandı": "Geçti", "Tekrar Açıldı": "Kaldı"}
RETEST_RESULTS = ("Geçti", "Kaldı")
MAX_NOTE = 1000
NOTE_LABEL = {"fix": "Düzeltme notu", "retest": "Retest notu"}


def note_kind(target):
    """Geçişin gerektirdiği not türünü döndürür: 'fix', 'retest' ya da None."""
    return NOTE_KIND.get(target)


def validate_move_note(target, note):
    """Geçiş notunu doğrular; hata mesajlarının listesini döndürür (boşsa geçerli).

    'Test Bekliyor'a geçerken düzeltme notu, 'Kapandı'/'Tekrar Açıldı'ya geçerken
    retest notu zorunludur. Diğer geçişlerde not istenmez.
    """
    kind = note_kind(target)
    text = (note or "").strip()
    if not kind:
        return []
    if not text:
        return [f"{NOTE_LABEL[kind]} boş bırakılamaz."]
    if len(text) > MAX_NOTE:
        return [f"{NOTE_LABEL[kind]} en fazla {MAX_NOTE} karakter olabilir."]
    return []


def task_move_note_kind(from_status, target):
    """Task geçişinin bağlı defect'lere hangi notu işleyeceğini döndürür.

    Fix -> Retest: açık defect'ler 'Test Bekliyor'a geçer, not düzeltme notu olur.
    Testing/Retest -> QA Approved: kapanmamış defect'ler kapanır, not retest notu olur.
    """
    if from_status == "Fix" and target == "Retest":
        return "fix"
    if target == "QA Approved":
        return "retest"
    return None


def defect_log_gaps(row):
    """Defect Log satırında eksik bilgileri döndürür (Issue #16: önem, durum, düzeltme).

    row: severity, status, fix_note anahtarlarını taşıyan sözlük benzeri nesne.
    Düzeltilmiş sayılan durumlarda (Test Bekliyor, Tekrar Açıldı, Kapandı) not zorunludur.
    """
    gaps = []
    if row["severity"] not in SEVERITIES:
        gaps.append("önem")
    if row["status"] not in DEFECT_STATUSES:
        gaps.append("durum")
    fixed_states = ("Test Bekliyor", "Tekrar Açıldı", "Kapandı")
    if row["status"] in fixed_states and not (row["fix_note"] or "").strip():
        gaps.append("düzeltme notu")
    return gaps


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
