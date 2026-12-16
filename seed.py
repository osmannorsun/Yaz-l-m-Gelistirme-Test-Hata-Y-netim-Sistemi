"""Sabit proje senaryosu ve örnek veri yükleyici (Issue #34, #35).

Kullanım:
    python seed.py            # örnek veriyi yükler (zaten yüklüyse hiçbir şey eklemez)
    python seed.py --reset    # task/defect/geçmiş ve örnek proje verisini silip yeniden yükler
"""
import os
import sqlite3
import sys
from datetime import timedelta

from werkzeug.security import generate_password_hash

import migrate
import timeutil

ROLES = [
    ("admin", "Yönetici", "Task açar, atar, Live'a alır; tüm geçişleri yapabilir."),
    ("developer", "Geliştirici", "Kendisine atanan task ve defect'leri ilerletir."),
    ("qa", "Kalite Güvence", "Test eder, defect açar, düzeltmeyi doğrulayıp kapatır."),
    ("ops", "Operasyon", "Canlı ortamdaki hataları sade formla bildirir."),
]
USERS = [("admin", "Yönetici", "admin123", "admin"),
         ("dev1", "Ali Yılmaz", "dev123", "developer"),
         ("dev2", "Ayşe Demir", "dev123", "developer"),
         ("qa1", "Mehmet Kaya", "qa123", "qa"),
         ("ops1", "Zeynep Arslan", "ops123", "ops")]

PROJECT = ("E-Ticaret Demo Projesi", "Sunum ve test için sabit örnek yazılım projesi.")
MODULES = ["Kullanıcı Girişi", "Sepet ve Ödeme", "Ürün Kataloğu", "Raporlama"]
SCENARIOS = [
    ("TS-01", "Kullanıcı Girişi", "Geçerli bilgilerle giriş", "Kullanıcı panoya yönlenir."),
    ("TS-02", "Kullanıcı Girişi", "Hatalı şifre ile giriş", "Hata mesajı görünür, oturum açılmaz."),
    ("TS-03", "Sepet ve Ödeme", "Sepete ürün ekleme", "Adet ve toplam doğru güncellenir."),
    ("TS-04", "Sepet ve Ödeme", "Geçerli kartla ödeme", "Sipariş tek kez oluşur."),
    ("TS-05", "Ürün Kataloğu", "Ürün arama", "Türkçe karakterli aramada sonuç gelir."),
    ("TS-06", "Ürün Kataloğu", "Sayfalama", "Son sayfa dahil her sayfa dolu görünür."),
    ("TS-07", "Raporlama", "Tarih aralığıyla rapor", "Sayılar seçilen aralığa göre değişir."),
    ("TS-08", "Raporlama", "CSV dışa aktarma", "Türkçe karakterler bozulmadan iner."),
]
# (başlık, Live/durum, geliştirici, kaç gün önce açıldı)
TASKS = [
    ("Giriş ekranı ve oturum yönetimi", "Live", "dev1", 28),
    ("Sepete ürün ekleme", "Defect", "dev2", 22),
    ("Kart ile ödeme", "Retest", "dev1", 18),
    ("Ürün arama ve filtre", "QA Approved", "dev2", 15),
    ("Ürün detay sayfası", "Fix", "dev1", 10),
    ("Yönetici satış raporu", "Live", "dev2", 8),
    ("Stok uyarı bildirimi", "Development", "dev1", 3),
]
# (task sırası, başlık, adımlar, önem, öncelik, durum, modül, ortam, açılış, düzeltme, kapanış)
# açılış/düzeltme/kapanış: kaç gün önce (None = henüz olmadı)
DEFECTS = [
    (0, "Hatalı şifrede yanıltıcı mesaj", "1) Yanlış şifre gir 2) Giriş'e bas", "Minor",
     "Low", "Kapandı", "Kullanıcı Girişi", "Test", 26, 25, 24),
    (0, "Oturum süresi dolunca boş sayfa", "1) 30 dk bekle 2) Sayfayı yenile", "Major",
     "High", "Kapandı", "Kullanıcı Girişi", "Test", 25, 23, 22),
    (0, "Canlıda Safari'de giriş butonu tepki vermiyor", "Safari 17'de Giriş'e tıkla",
     "Critical", "Critical", "Açık", "Kullanıcı Girişi", "Canlı Ortam", 4, None, None),
    (1, "Adet 0 girilince sepet toplamı negatif", "1) Ürün ekle 2) Adedi 0 yap", "Critical",
     "High", "Açık", "Sepet ve Ödeme", "Test", 12, None, None),
    (1, "Sepet sayacı güncellenmiyor", "Ürün ekle, üstteki sayaca bak", "Major", "Medium",
     "İnceleniyor", "Sepet ve Ödeme", "Test", 11, None, None),
    (2, "Geçersiz kart numarası kabul ediliyor", "1) 1111... gir 2) Öde", "Critical",
     "Critical", "Test Bekliyor", "Sepet ve Ödeme", "Test", 9, 5, None),
    (2, "Ödeme sonrası mükerrer sipariş", "Ödeme sayfasını iki kez gönder", "Major", "High",
     "Tekrar Açıldı", "Sepet ve Ödeme", "Test", 8, 6, None),
    (3, "Aramada ı/i harfleri ayırt ediliyor", "'ısıtıcı' ara", "Minor", "Low", "Kapandı",
     "Ürün Kataloğu", "Test", 13, 11, 10),
    (3, "Sayfalama son sayfada boş", "Son sayfaya git", "Major", "Medium", "Kapandı",
     "Ürün Kataloğu", "Test", 12, 9, 8),
    (4, "Görsel yüklenmezse sayfa bozuluyor", "Görseli olmayan ürünü aç", "Major", "Medium",
     "İnceleniyor", "Ürün Kataloğu", "Test", 7, None, None),
    (4, "Fiyat iki ondalık göstermiyor", "12,5 TL fiyatlı ürünü aç", "Minor", "Low", "Açık",
     "Ürün Kataloğu", "Test", 6, None, None),
    (5, "Canlıda rapor tarih aralığını yanlış hesaplıyor", "Raporda son 7 günü seç",
     "Major", "High", "Açık", "Raporlama", "Canlı Ortam", 2, None, None),
    (5, "CSV'de Türkçe karakterler bozuk", "CSV indir, Excel'de aç", "Minor", "Medium",
     "Kapandı", "Raporlama", "Test", 5, 4, 3),
]

# Issue #16: düzeltilmiş defect'lerin düzeltme notu (başlık -> not)
FIX_NOTES = {
    "Hatalı şifrede yanıltıcı mesaj": "Mesaj tek ve net bir uyarıya sadeleştirildi.",
    "Oturum süresi dolunca boş sayfa": "Süresi dolan oturum giriş sayfasına yönlendiriliyor.",
    "Geçersiz kart numarası kabul ediliyor": "Kart numarasına Luhn kontrolü eklendi.",
    "Ödeme sonrası mükerrer sipariş": "Gönder butonu ikinci tıklamada pasif yapıldı.",
    "Aramada ı/i harfleri ayırt ediliyor": "Arama Türkçe küçük harf dönüşümüyle yapılıyor.",
    "Sayfalama son sayfada boş": "Son sayfa ofseti tavan bölmeyle hesaplanıyor.",
    "CSV'de Türkçe karakterler bozuk": "CSV çıktısına UTF-8 BOM eklendi.",
}
# Issue #19: retest notları (sonuç -> not)
RETEST_NOTES = {
    "Geçti": "Tekrarlama adımları yeniden uygulandı, hata oluşmadı.",
    "Kaldı": "Tekrarlama adımlarında hata yeniden oluştu.",
}


def _ts(days_ago, now):
    """'N gün önce' bilgisini SQLite zaman damgası metnine çevirir (None -> None)."""
    if days_ago is None:
        return None
    return (now - timedelta(days=days_ago)).strftime("%Y-%m-%d %H:%M:%S")


def ensure_roles(con):
    """Rol tanımlarını ekler (varsa dokunmaz)."""
    con.executemany("INSERT OR IGNORE INTO roles(name,title,description) VALUES(?,?,?)", ROLES)


def ensure_users(con):
    """Demo kullanıcılarını ekler (kullanıcı adı varsa dokunmaz)."""
    for username, name, password, role in USERS:
        con.execute("INSERT OR IGNORE INTO users(username,full_name,password_hash,role) "
                    "VALUES(?,?,?,?)", (username, name, generate_password_hash(password), role))


def seed_demo(con, now=None):
    """Sabit proje, modüller, senaryolar, task ve defect'leri yükler.

    Aynı proje zaten varsa hiçbir şey eklemez (tekrar çalıştırılabilir). Eklendiyse True döner.
    """
    now = now or timeutil.utc_now()          # veritabanı UTC tutar (timeutil.py)
    ensure_roles(con)
    ensure_users(con)
    if con.execute("SELECT 1 FROM projects WHERE name=?", (PROJECT[0],)).fetchone():
        return False
    pid = con.execute("INSERT INTO projects(name,description) VALUES(?,?)", PROJECT).lastrowid
    mod = {}
    for name in MODULES:
        mod[name] = con.execute("INSERT INTO modules(project_id,name) VALUES(?,?)",
                                (pid, name)).lastrowid
    for code, module, title, expected in SCENARIOS:
        con.execute("INSERT INTO test_scenarios(module_id,code,title,expected) VALUES(?,?,?,?)",
                    (mod[module], code, title, expected))
    uid = {u: con.execute("SELECT id FROM users WHERE username=?", (u,)).fetchone()[0]
           for u in ("admin", "dev1", "dev2", "qa1", "ops1")}
    task_ids = []
    for title, status, dev, ago in TASKS:
        created = _ts(ago, now)
        live_at = _ts(max(ago - 2, 0), now) if status == "Live" else None
        tid = con.execute(
            "INSERT INTO tasks(title,description,priority,status,assignee_id,creator_id,"
            "created_at,updated_at,live_at) VALUES(?,?,?,?,?,?,?,?,?)",
            (title, "Örnek veri: " + title, "Medium", status, uid[dev], uid["admin"],
             created, created, live_at)).lastrowid
        con.execute("INSERT INTO history(task_id,user_id,from_status,to_status,note,created_at)"
                    " VALUES(?,?,?,?,?,?)",
                    (tid, uid["admin"], None, "Development", "Örnek veri yüklendi", created))
        task_ids.append(tid)
    for (ti, title, steps, sev, prio, status, module, env, opened, fixed, closed) in DEFECTS:
        task_assignee = TASKS[ti][2]
        reporter = "ops1" if env == "Canlı Ortam" else "qa1"
        con.execute(
            "INSERT INTO defects(task_id,title,description,severity,priority,status,module_id,"
            "assignee_id,reporter_id,environment,created_at,fixed_at,closed_at,fix_note) "
            "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (task_ids[ti], title, steps, sev, prio, status, mod[module], uid[task_assignee],
             uid[reporter], env, _ts(opened, now), _ts(fixed, now), _ts(closed, now),
             FIX_NOTES.get(title)))
        _seed_retest(con, title, status, fixed, closed, uid["qa1"], now)
    return True


def _seed_retest(con, title, status, fixed, closed, qa_id, now):
    """Kapanan defect'e 'Geçti', tekrar açılana 'Kaldı' retest kaydı ekler (Issue #19)."""
    if status == "Kapandı":
        result, when = "Geçti", closed
    elif status == "Tekrar Açıldı":
        result, when = "Kaldı", max(fixed - 1, 0)
    else:
        return
    did = con.execute("SELECT id FROM defects WHERE title=?", (title,)).fetchone()[0]
    con.execute("INSERT INTO retests(defect_id,user_id,result,note,created_at) "
                "VALUES(?,?,?,?,?)", (did, qa_id, result, RETEST_NOTES[result], _ts(when, now)))


def reset_all(con):
    """Task, defect, geçmiş ve örnek proje verisini siler (kullanıcılar kalır)."""
    con.executescript("""
        DELETE FROM history;
        DELETE FROM retests;
        DELETE FROM defects;
        DELETE FROM tasks;
        DELETE FROM test_scenarios;
        DELETE FROM modules;
        DELETE FROM projects;
        DELETE FROM sqlite_sequence WHERE name IN
          ('history','retests','defects','tasks','test_scenarios','modules','projects');""")


def main(argv):
    """Komut satırı girişi: veritabanını hazırlar ve örnek veriyi yükler."""
    base = os.path.dirname(os.path.abspath(__file__))
    path = os.environ.get("TASKFLOW_DB", os.path.join(base, "jira-demo.db"))
    con = sqlite3.connect(path)
    migrate.upgrade(con)
    with open(os.path.join(base, "schema.sql"), encoding="utf-8") as fh:
        con.executescript(fh.read())
    if "--reset" in argv:
        reset_all(con)
    added = seed_demo(con)
    con.commit()
    con.close()
    print("Örnek veri yüklendi." if added else "Örnek veri zaten yüklü; değişiklik yapılmadı.")


if __name__ == "__main__":
    main(sys.argv[1:])
