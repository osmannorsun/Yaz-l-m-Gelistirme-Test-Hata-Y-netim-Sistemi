# Kurulum ve Çalıştırma (Issue #20, #31)

## Temiz kurulum

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python app.py                # ilk açılışta jira-demo.db oluşur, örnek veri yüklenir
```

Tarayıcı: http://127.0.0.1:5000. Demo kullanıcıları: `admin/admin123`, `dev1/dev123`,
`dev2/dev123`, `qa1/qa123`, `ops1/ops123`.

Testler: `python -m pytest --cov=.` · Stil: `flake8 --max-line-length=100 --exclude=evidence .`

## Ortam değişkenleri

| Değişken | Ne işe yarar | Varsayılan |
|---|---|---|
| `TASKFLOW_DB` | Veritabanı dosyası | proje klasöründe `jira-demo.db` |
| `TASKFLOW_SEED` | `0` ise örnek veri yüklenmez | `1` |
| `SECRET_KEY` | Oturum imzalama anahtarı (B-02) | yoksa her açılışta rastgele; yeniden başlatınca oturumlar düşer |
| `TASKFLOW_DEBUG` | `1` ise Flask hata ayıklama modu (B-03) | kapalı |
| `TASKFLOW_TZ` | Ekranda/CSV'de/raporda kullanılan saat dilimi (veritabanı UTC tutar) | `Europe/Istanbul` (bulunamazsa sabit UTC+3) |

Eski bir `jira-demo.db` varsa açılışta `migrate.py` onu şema v3'e taşır; kayıtlar korunur.
Eski veritabanındaki **örnek veri** yerel saatle yazılmıştı; doğru saatler için bir kez
`python seed.py --reset` çalıştırın (örnek veri UTC ile yeniden yüklenir).
Kayıtları silmek için `python reset.py` (onay ister) ya da `python reset.py --yes`.

## Yapay zeka sağlayıcısı (Issue #31)

| Değişken | Açıklama |
|---|---|
| `AI_PROVIDER` | `anthropic` (varsayılan), `openai`, `groq`, `gemini` |
| `AI_API_KEY` | Sağlayıcının API anahtarı (anthropic için `ANTHROPIC_API_KEY` de okunur) |
| `AI_MODEL` | Model adı. anthropic dışındaki sağlayıcılarda **zorunlu**: sağlayıcının güncel model listesinden seçin |
| `AI_API_URL` | Uç nokta; boşsa sağlayıcının varsayılanı kullanılır |

Örnek (PowerShell, Groq):

```powershell
$env:AI_PROVIDER="groq"; $env:AI_API_KEY="<anahtarınız>"; $env:AI_MODEL="<groq model adı>"
python ai.py "Sepet toplamı negatif" "1) Ürün ekle 2) Adedi 0 yap"
```

Komut başarılıysa önem, öncelik, modül, mükerrer, analiz ve çözüm önerisini JSON olarak yazar
(çıkış kodu 0). Hata olursa nedeni yazar (çıkış kodu 1). Aynı ayarlarla `python app.py`
açıldığında defect detay ekranındaki "AI ile analiz et" düğmesi bu sağlayıcıyı kullanır.

**Not:** Otomatik testler gerçek servise gitmez; yerel sahte sunucu kullanır. Gerçek sağlayıcı
16.12.2026'da Groq + `openai/gpt-oss-20b` ile `python ai.py` komutuyla **doğrulandı**
(kayıt: `evidence/ai_yanit_kaydi_groq.txt`). Groq, Python'un varsayılan istek kimliğini 403 ile
engellediği için istekler `TaskFlow/1.0` kimliğiyle gönderilir.
