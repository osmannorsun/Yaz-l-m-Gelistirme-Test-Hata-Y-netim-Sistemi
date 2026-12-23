# TaskFlow (Jira Demo)

Task, defect ve kalite takibi için geliştirdiğimiz küçük bir Flask uygulaması. YZM6301 Yazılım Kalitesi dersi dönem projesi olarak iki kişi geliştirdik. Amacımız Jira benzeri bir akışı kurup bunu SQAP'ta tanımladığımız kalite kurallarıyla (test, kod inceleme, metrik, defect takibi) birlikte yürütmekti.

## Neler var

- Giriş ve 4 rol: admin, developer, qa, ops (operasyon)
- Task açma, developer'a atama ve durum akışı:
  Development → Testing → Defect → Fix → Retest → QA Approved → Live
- Defect yaşam döngüsü: Açık, İnceleniyor, Test Bekliyor, Tekrar Açıldı, Kapandı.
  Yazılımcı defect'i kapatamaz; düzeltmede not, kapatmada retest notu zorunlu.
- Her retest ayrı kaydediliyor (Geçti / Kaldı), geçmiş kaybolmuyor
- Ops rolü için canlı ortam hatası formu
- Defect listesinde birden fazla filtreyle arama ve sayfalama
- Rapor ekranı: KPI kartları, pasta/çubuk/çizgi grafikler (SVG), tarih aralığı, CSV dışa aktarma
- Defect metnini yapay zekayla analiz etme (önem, öncelik, modül, olası neden, çözüm önerisi).
  Anthropic ya da OpenAI uyumlu servislerle (Groq, Gemini, OpenAI) çalışıyor.
- Hazır örnek veri: sabit bir proje, modüller, test senaryoları ve 13 örnek defect

JavaScript kullanmadık; sayfalar Jinja2 şablonlarıyla sunucuda oluşuyor.

## Teknolojiler

Python 3.12, Flask 3, Jinja2, SQLite (ORM yok, sorgular elle ve parametreli yazıldı), HTML/CSS, pytest, pytest-cov, flake8.

## Kurulum

```bash
git clone https://github.com/osmannorsun/Yaz-l-m-Gelistirme-Test-Hata-Y-netim-Sistemi.git
cd Yaz-l-m-Gelistirme-Test-Hata-Y-netim-Sistemi
python -m venv .venv
# Windows: .venv\Scripts\activate    Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Uygulama http://127.0.0.1:5000 adresinde açılır. İlk çalıştırmada `jira-demo.db` oluşur ve örnek veri yüklenir.

Deneme kullanıcıları:

| Kullanıcı | Şifre | Rol |
|---|---|---|
| admin | admin123 | admin |
| dev1 / dev2 | dev123 | developer |
| qa1 | qa123 | qa |
| ops1 | ops123 | ops |

Bu şifreler yalnızca demo içindir.

Örnek veriyi sıfırdan yüklemek için `python seed.py --reset`, task ve defect kayıtlarını silmek için `python reset.py` (onay ister).

### Ortam değişkenleri

| Değişken | Açıklama |
|---|---|
| `TASKFLOW_DB` | Veritabanı dosyasının yolu |
| `SECRET_KEY` | Oturum anahtarı; verilmezse her açılışta rastgele üretilir |
| `TASKFLOW_DEBUG` | `1` olursa Flask debug modu açılır |
| `TASKFLOW_TZ` | Ekranda gösterilen saat dilimi (varsayılan Europe/Istanbul) |
| `AI_PROVIDER`, `AI_API_KEY`, `AI_MODEL` | Yapay zeka analizi için; ayrıntısı `docs/KURULUM.md` içinde |

## Testler ve kalite

```bash
python -m pytest                    # 181 test
python -m pytest --cov=.            # kapsam
flake8 --max-line-length=100 --exclude=evidence .
python tools/kalite_metrikleri.py   # metrik tablosunu ölçüp evidence/METRIK_TABLOSU.md'ye yazar
```

Son ölçümde 181 testin hepsi geçti, kapsam %98, flake8 bulgusu yok. Testler geçici veritabanı kullanıyor, gerçek veriye dokunmuyor. Yapay zeka testleri gerçek servise istek atmıyor; yerelde sahte bir sunucuyla çalışıyor.

## Klasör yapısı

```
app.py            uygulama girişi, task rotaları
task_flow.py      task durumları ve form kuralları
defect_flow.py    defect durumları, geçiş ve not kuralları
defects.py        defect sayfaları
reporting.py      raporlar ve CSV
charts.py         SVG grafikler
ai.py             yapay zeka analizi
security.py       CSRF, gizli anahtar, debug ayarı
timeutil.py       saat dilimi dönüşümü
seed.py           örnek veri
migrate.py        eski veritabanını yeni şemaya taşıma
schema.sql        veritabanı şeması
templates/        HTML şablonları
tests/            pytest testleri
tools/            kalite metrikleri betiği
docs/             kurulum, kod anlatımı, süreç notları
evidence/         test çıktıları, inceleme ve audit kayıtları, ekran görüntüleri
```

## Belgeler

- `RELEASE_NOTES.md` – sürüm notları ve bilinen sorunlar
- `CHANGELOG.md` – değişiklik geçmişi
- `docs/KURULUM.md` – ayrıntılı kurulum ve yapay zeka ayarları
- `evidence/METRIK_TABLOSU.md` – kalite metrikleri (hedef ve sonuç)
- `evidence/AUDIT_RAPORU.md` – SQAP'a göre kalite denetimi
- `evidence/proje_defect_log.csv` – projede bulunan hatalar ve düzeltmeleri
- `docs/SUREC_IYILESTIRME.md` – proje sonunda çıkardığımız dersler

## Bilinen sınırlar

- Arama yazarken değil, Filtrele düğmesine basınca çalışıyor (JavaScript yok).
- Yapay zeka analizi için API anahtarı gerekiyor; anahtar yoksa uygulama uyarı verip devam ediyor.
- Eski bir veritabanıyla açılırsa, eski kayıtlarda düzeltme notu boş görünür.
