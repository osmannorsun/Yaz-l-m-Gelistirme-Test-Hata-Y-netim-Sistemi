# Release Notes – TaskFlow (Jira Demo) v1.0

**Sürüm:** v1.0 · **Tarih:** 21.12.2026 · **Proje:** YZM6301 Yazılım Kalitesi dönem projesi
**Ayrıntılı değişiklik listesi:** [CHANGELOG.md](CHANGELOG.md)

TaskFlow; task, defect ve kalite takibi yapan bir Flask uygulamasıdır. Roller: admin, developer,
qa, ops (Operasyon). Teknoloji: Python 3.12+, Flask 3, Jinja2, SQLite (elle yazılmış, parametreli
SQL), HTML5/CSS3; JavaScript yok.

## Özellikler
| Alan | Özellik |
|---|---|
| Giriş ve yetki | Kullanıcı girişi, 4 rol, her istekte sunucu tarafı yetki kontrolü, CSRF koruması |
| Task | Oluşturma, developer'a atama, durum akışı Development → Testing → Defect → Fix → Retest → QA Approved → Live, değişiklik geçmişi |
| Defect | Yaşam döngüsü (Açık, İnceleniyor, Test Bekliyor, Tekrar Açıldı, Kapandı); yazılımcı kapatamaz; düzeltme notu ve retest kayıtları (Geçti/Kaldı) |
| Canlı defect | Ops rolü için sade form; kayıt "Canlı Ortam" etiketiyle havuza düşer |
| Liste ve arama | Durum, önem, öncelik, modül, atanan kişi ve anahtar kelimeyle birleşik filtre, sayfalama |
| Raporlar | KPI kartları, pasta/çubuk/çizgi grafikler (SVG), tarih aralığı, CSV (Defect Log) dışa aktarma |
| Yapay zeka | Defect metninden önem, öncelik, modül, mükerrer ihtimali, neden ve çözüm önerisi; Anthropic veya OpenAI uyumlu sağlayıcılar (Groq, Gemini, OpenAI) |
| Örnek veri | Sabit proje, 3+ modül, test senaryoları, 13 gerçekçi defect; tek komutla yeniden yüklenir |
| Kalite | 181 otomatik test, kapsam %98+, flake8 0 bulgu, metrik betiği |

## Bu sürümdeki düzeltmeler
Kod incelemesindeki 10 bulgu (B-01…B-10) ve Hafta 8'de bulunan 4 hata (D-11…D-14) kapatıldı.
Hepsi `evidence/proje_defect_log.csv` dosyasında önem, düzeltme ve doğrulayan testle listelidir.
Öne çıkanlar:
- CSRF koruması eklendi; sabit gizli anahtar ve sabit debug modu kaldırıldı (B-02, B-03, B-04).
- Saatler artık tutarlı: veritabanı UTC tutar, ekran/CSV/rapor Türkiye saatini gösterir (D-12).
- Yapay zeka analizi Groq ile gerçek serviste çalışıyor; 403 hatası giderildi (D-13).

## Bilinen sorunlar
| # | Sorun | Etki | Geçici çözüm |
|---|---|---|---|
| 1 | Demo kullanıcılarının şifreleri sabit ve basit (`admin/admin123` vb.) | Uygulama internete açılırsa güvenlik riski | Yalnızca yerel/demo kullanın; gerçek kullanımda şifreleri değiştirin |
| 2 | `SECRET_KEY` verilmezse her açılışta rastgele anahtar üretilir | Sunucu yeniden başlayınca oturumlar düşer | `SECRET_KEY` ortam değişkenini tanımlayın |
| 3 | Arama "anlık" değil, Filtrele düğmesiyle çalışır | JavaScript kullanılmadığı için | — |
| 4 | Eski (v1/v2) veritabanında düzeltme notu ve kapanış zamanı boş kalır; eski örnek veri yerel saatle yazılmıştı | Eski kayıtlarda "eski kayıt" yazar, saatler 3 saat kayık görünebilir | `python seed.py --reset` ile örnek veriyi yeniden yükleyin |
| 5 | Yapay zeka analizi API anahtarı ister; anahtar yoksa ya da servis hata verirse analiz yapılmaz | Kullanıcıya mesaj gösterilir, kayıt bozulmaz | `docs/KURULUM.md` → Yapay zeka sağlayıcısı |
| 6 | "İlk seferde geçme" KPI'ı örnek veride %0 görünür | Örnek veride onaylanan her task bilerek defect'li (#35) | Gerçek kullanım verisiyle anlamlı olur (bkz. AUDIT_RAPORU U-01) |
| 7 | Testlerde 3 `ResourceWarning` (kapatılmamış SQLite bağlantısı) | Sonucu etkilemez | — |

## Kurulum
Gereksinim: Python 3.12 veya üzeri, Git.

```bash
git clone https://github.com/osmannorsun/Yaz-l-m-Gelistirme-Test-Hata-Y-netim-Sistemi.git
cd Yaz-l-m-Gelistirme-Test-Hata-Y-netim-Sistemi
python -m venv .venv
# Windows: .venv\Scripts\activate      Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Tarayıcıda http://127.0.0.1:5000 açılır. İlk açılışta `jira-demo.db` oluşur ve örnek veri yüklenir.
Demo kullanıcıları: `admin/admin123`, `dev1/dev123`, `dev2/dev123`, `qa1/qa123`, `ops1/ops123`.

Doğrulama:
```bash
python -m pytest -q                 # 181 test
python tools/kalite_metrikleri.py   # metrik tablosu (evidence/METRIK_TABLOSU.md)
```

Bu adımlar 21.12.2026'da temiz klasör ve yeni sanal ortamda uygulandı: giriş sayfası 200 döndü,
testler geçti (`evidence/kurulum_dogrulama_v1.txt`). Windows'ta (Python 3.12.9) 17.12.2026'da da
denendi. Ortam değişkenleri ve yapay zeka ayarları: `docs/KURULUM.md`.
