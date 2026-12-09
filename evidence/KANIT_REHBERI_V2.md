# Kanıt Rehberi V2 – In progress kartları (#28–#35)

Bu rehber, panodaki 8 "In progress" kartı için neyi, nereden alıp, nereye, nasıl ekleyeceğini anlatır.
Eski `KANIT_REHBERI.md` (#10–#15 ve Done kartları) geçerliliğini korur.

## 0. Önce bunu bil (dürüst özet)

| Konu | Durum |
|---|---|
| Kod ve testler | Yazıldı, çalıştırıldı: **96 test geçti**, yeni/değişen modüllerde kapsam %99 (`evidence/test_ciktisi_v2.txt`) |
| flake8 (limit 100) | Yeni dosyalarda **0 bulgu**. `app.py`'daki eski 33 bulgu duruyor (Issue #17 kapsamı, dokunmadım). Bkz. `evidence/flake8_ciktisi_v2.txt` |
| Ekran görüntüleri | Gerçek uygulamadan alındı ama **demo verisiyle** ve benim ortamımda. Hocaya "canlı" kanıt gerekiyorsa kendi bilgisayarında yeniden çek (bölüm 3) |
| **#31 Yapay zeka** | Kod ve hata yönetimi hazır, testler **yerel sahte sunucuyla** geçti. **Gerçek servise hiç istek atılmadı** (anahtar ve ağ erişimim yok). Gerçek öneri çıktısını **sen** üretmelisin (bölüm 4, #31). Bunu yapmadan kartı Done yapma |
| Commit linkleri, reviewer adı, imza | **Boş.** Hiçbir şey commit'lenmedi; `COMMIT_LINKI_BURAYA` ve imza alanlarını sen dolduracaksın |
| Kartlardan sapmalar | (1) "Anlık arama": JavaScript yasağı yüzünden arama **Filtrele** butonuyla çalışır. (2) "PDF": ayrı PDF kütüphanesi yok; yazdırma görünümü + tarayıcıdan "PDF olarak kaydet" (örnek: `ornek_rapor_yazdirma.pdf`). (3) Atanan developer formda zorunlu değil, boşsa task'taki developer atanır |

## 1. Kanban JSON'unu yeniden almak (terminal)

Önceki dosya Türkçe karakterlerde bozuk geldi (`A├ğ─▒klama`). Sebep: terminalin kod sayfası. UTF-8'e zorlayarak al.

```powershell
# 1) GitHub CLI giriş ve 'project' yetkisi (bir kez)
gh auth login
gh auth refresh -s project,repo

# 2) Proje numarasını bul (Kanban panosu)
gh project list --owner osmannorsun

# 3) JSON'u UTF-8 olarak kaydet  (NO = 2. adımda gördüğün numara)
# PowerShell 7:
gh project item-list NO --owner osmannorsun --limit 200 --format json | Out-File -Encoding utf8NoBOM kanban.json
# Windows PowerShell 5.1 (mavi pencere):
[Console]::OutputEncoding = [Text.Encoding]::UTF8
gh project item-list NO --owner osmannorsun --limit 200 --format json | Out-File -Encoding utf8 kanban.json
```

cmd.exe kullanıyorsan: `chcp 65001` yaz, sonra `gh project item-list NO --owner osmannorsun --limit 200 --format json > kanban.json`.

Kontrol (Türkçe karakterler düzgün görünmeli, `ç ı ş` gibi):

```powershell
Get-Content kanban.json -Encoding UTF8 -TotalCount 3
```

Not: `--limit` verilmezse en fazla 30 kart gelir. Önceki dosyada #5 (SRS) ve #27 yoktu; panoda arşivlenmiş olabilirler. Arşivi pano ekranından kontrol et.

## 2. Çalıştırma ve kontrol komutları (kendi bilgisayarında)

```powershell
pip install -r requirements.txt
pip install flake8
python -m pytest -v --cov=app --cov=ai --cov=charts --cov=defect_flow --cov=defects --cov=migrate --cov=reporting --cov=seed --cov-report=term-missing
python -m flake8 --max-line-length=100 .
python tests/perf_check.py 2000

python seed.py              # örnek proje + 13 defect yükler (zaten varsa dokunmaz)
python seed.py --reset      # task/defect/geçmiş/örnek proje verisini silip yeniden yükler
python app.py               # ilk açılışta örnek veri otomatik yüklenir (kapatmak: $env:TASKFLOW_SEED="0")
```

Eski `jira-demo.db` varsa uygulama açılırken otomatik v2 şemasına taşınır (kayıtlar korunur). Güvenli olması için önce dosyayı kopyala.

Demo kullanıcılar: `admin/admin123`, `dev1/dev123`, `dev2/dev123`, `qa1/qa123`, **`ops1/ops123` (yeni, Operasyon)**.

## 3. Ekran görüntüsünü kendi ekranından almak

Seçenek A (otomatik, Chromium gerekir): `pip install playwright` ve `playwright install chromium`, sonra `python evidence/make_screenshots_v2.py`. Çıktı: `evidence/screenshots_v2/`.

Seçenek B (elle): `python seed.py` ve `python app.py`, tarayıcıda `http://127.0.0.1:5000` ve aşağıdaki adreslerden tam sayfa görüntü al.

## 4. Kart kart kanıt tablosu

Kartlardaki "Kanıt" satırı aynen alınmıştır. Görseller `evidence/screenshots_v2/` içindedir.

### #28 Defect Planlama
Kanıt (kart): yaşam döngüsü akış şeması, veritabanı tablo yapısı, kayıt ekranı görüntüsü.

| İstenen | Dosya |
|---|---|
| Akış şeması | `28_4_yasam_dongusu_semasi.png` |
| Tablo yapısı | `28_5_veritabani_tablo_yapisi.png`, `schema.sql` |
| Kayıt ekranı | `28_1_defect_kayit_formu.png` (QA, `/tasks/3`) |
| Rol kuralı (ek) | `28_2_qa_gecis_butonlari.png`, `28_3_developer_kapat_butonu_yok.png` |
| Açıklama belgesi | `docs/DEFECT_PLANLAMA.md` |
| Test | `evidence/TEST_VAKA_LISTESI.md` (21 vaka): `test_defect_flow.py`, `test_defects.py` (ör. `test_developer_cannot_close_defect_directly`, `test_required_fields_cannot_be_empty`) |

### #34 Sabit Proje Senaryosu
Kanıt: seed kod/SQL dosyası ve sistemde yüklü sabit proje/modül/test senaryosu ekran görüntüleri.

| İstenen | Dosya |
|---|---|
| Seed kodu | `seed.py`, `schema.sql` |
| Ekran | `34_1_sabit_proje_modul_senaryo.png` (`/project`) |
| Tekrar çalıştırma kanıtı | `test_seed_is_idempotent`, `test_init_db_with_demo_loads_seed_on_first_run` |

Kriter kontrolü: 1 proje, 4 modül (≥3), 4 rol tanımı, 8 test senaryosu. İki kez çalıştırınca sayılar değişmez (test var).

### #35 Defect'lere Gerçek Senaryo
Kanıt: gerçekçi defect listesi ekran görüntüsü ve farklı statülerdeki kayıtların detay görüntüleri.

| İstenen | Dosya |
|---|---|
| Liste | `29_1_defect_listesi.png` |
| Detaylar | `35_1_…acik`, `35_5_…inceleniyor`, `35_2_…test_bekliyor`, `35_3_…tekrar_acildi`, `35_4_…kapandi` |

Kriter kontrolü: 13 defect (≥10), 5 durumun hepsi, 3 önem, 4 öncelik. Veri **örnektir** (E-Ticaret Demo Projesi), gerçek proje hatası değildir; kartta "örnek veri" diye belirt.

### #32 Operasyon Kullanıcısı Canlı Defect Açabilir
Kanıt: operasyon oturumuyla canlı defect kayıt ekranı ve listeye düşen kaydın detayı.

| İstenen | Dosya |
|---|---|
| Kayıt ekranı | `32_1_operasyon_canli_defect_formu.png` |
| Kayıt detayı | `32_2_canli_defect_kayit_detayi.png` (Canlı Ortam etiketi, Açık durum) |
| Listede görünüm | `32_3_canli_ortam_filtreli_liste.png` |
| Yetkisiz rol | `32_4_yetkisiz_rol_403.png` + `test_non_ops_roles_cannot_open_live_form` |

Kendi ekranında: `ops1/ops123` ile gir → üstte **Canlı Defect** → formu doldur.

### #29 Defect Listeleme ve Filtreleme
Kanıt: çoklu filtre ekran görüntüleri ve sıfır sonuç/eşleşme test çıktıları.

| İstenen | Dosya |
|---|---|
| Çoklu filtre | `29_2_coklu_filtre_5_parametre.png` |
| Sıfır sonuç | `29_3_sifir_sonuc.png`, test: `test_zero_result_search_and_injection_attempt` |
| Sayfalama / sayı | `29_4_sayfalama_sayfa2.png`, test: `test_defect_list_pagination_and_count` |
| Tekil + birleşik filtre | testler: `test_each_filter_works_alone`, `test_defect_list_five_filters_combined` |
| Hız | `evidence/performans_olcumu.txt` (2013 kayıtta filtreli liste ort. 1-2 ms, rapor ort. 3 ms, benim ortamımda) |

Filtreler: durum, önem, öncelik, ortam, modül, atanan, anahtar kelime (7).

### #30 Rapor Ekranı
Kanıt: dinamik verilerle rapor ekranı tam sayfa görüntüsü ve grafik veri doğrulama çıktıları.

| İstenen | Dosya |
|---|---|
| Tam sayfa | `30_1_rapor_ekrani.png` (7 KPI kartı; pasta, çubuk, çizgi grafik) |
| Veri doğrulama | testler: `test_report_shows_kpis_and_three_chart_types`, `test_date_filter_changes_numbers` (grafik toplamı = SQL sayımı) |

Grafikler JavaScript'siz, sunucuda SVG olarak üretilir (`charts.py`).

### #33 Tarih Bazında Raporlar
Kanıt: tarih filtreli rapor görüntüsü ve dışa aktarılan rapor örneği.

| İstenen | Dosya |
|---|---|
| Filtreli rapor | `33_1_tarih_filtreli_rapor.png` |
| Hatalı giriş uyarısı | `33_2_hatali_aralik_uyarisi.png` |
| Dışa aktarma | `evidence/ornek_defect_raporu.csv`, `evidence/ornek_rapor_yazdirma.pdf` (demo verisi) |

CSV'yi Excel'de açınca Türkçe karakterler bozulmaz (BOM eklendi). Formül enjeksiyonuna karşı `= + - @` ile başlayan hücreler etkisizleştirilir (test var).

### #31 Defect Ekranı Yapay Zeka Entegresi — SENİN YAPMAN GEREKEN
Kanıt (kart): AI öneri çıktısının göründüğü defect detay görüntüsü ve örnek hata metniyle alınan yanıt kaydı.

Elimde olan: hata durumunda kullanıcıya mesaj gösterildiğini (sistem çökmüyor) `31_1_ai_servis_hatasi_mesaji.png` ve `tests/test_ai.py` (13 vaka) kanıtlıyor. **Eksik olan gerçek öneri çıktısıdır.**

```powershell
$env:ANTHROPIC_API_KEY = "ANAHTARIN"          # asla repoya yazma
# isteğe bağlı: $env:AI_MODEL = "model-adı"   (varsayılan claude-haiku-5-5)
python app.py
```
1. `qa1/qa123` ile gir → **Defect'ler** → bir defect'i aç → **AI ile analiz et**.
2. Sayfada önerilen önem, öncelik, modül, mükerrer ihtimali, olası neden ve çözüm önerisi görünmeli (kart ≥2 alan ister). Tam sayfa görüntü al.
3. Yanıt kaydı için aynı defect'in kayıtlı analizini yazdır (id'yi değiştir):
```powershell
python -c "import sqlite3;print(sqlite3.connect('jira-demo.db').execute('select ai_analysis from defects where id=4').fetchone()[0])"
```
4. Hata görüntüsü almak için anahtarı kaldır (`Remove-Item Env:ANTHROPIC_API_KEY`) ve tekrar dene.

Gerçek çağrı hata verirse (model adı, ağ, anahtar) mesajda sebep yazar; sonucu bana ilet, birlikte düzeltelim. Kodum Anthropic Messages API biçimine göre yazıldı ama gerçek servisle denenmedi.

## 5. Kanıtı karta eklemek

`gh` ile görsel yüklenemez. Yöntem: görselleri repoya commit'le, issue yorumunda repo bağlantısıyla göster.

```powershell
git add .
git commit -m "#28 #29 #30 #32 #33 #34 #35 defect yaşam döngüsü, filtre, rapor, canlı defect, seed (kısmen #31)"
git push
git log -1 --format=%H        # commit kimliği; link: https://github.com/osmannorsun/Yaz-l-m-Gelistirme-Test-Hata-Y-netim-Sistemi/commit/<KIMLIK>
```
Tek commit mesajındaki `#28 #29...` numaraları commit'i ilgili issue'lara bağlar; her kartın "Commit linki" için aynı bağlantıyı kullanabilirsin.

Hazır yorum taslakları: `evidence/issue_yorumlari/<issue>.md`. Önce içindeki `COMMIT_LINKI_BURAYA` ve imza satırını doldur, sonra:

```powershell
gh issue comment 28 --repo osmannorsun/Yaz-l-m-Gelistirme-Test-Hata-Y-netim-Sistemi --body-file evidence/issue_yorumlari/28.md
```
Görsel bağlantıları push'tan sonra çalışır (dal adı `main` varsayıldı; farklıysa dosyalardaki `blob/main` kısmını değiştir). `31.md` taslaktır; #31'i gerçek çalıştırmadan gönderme.

## 6. Kartı Done'a taşımak

Önce bölüm 1'deki gibi proje numarasını (NO) bul, sonra:

```powershell
gh project view NO --owner osmannorsun --format json          # "id": PVT_... (PROJECT_ID)
gh project field-list NO --owner osmannorsun --format json    # "Status" alanının id'si ve "Done" seçeneğinin id'si
gh project item-edit --id ITEM_ID --project-id PROJECT_ID --field-id STATUS_FIELD_ID --single-select-option-id DONE_OPTION_ID
```

Kartların ITEM_ID değerleri (kanban.json'dan):

| Kart | ITEM_ID |
|---|---|
| #28 Defect Planlama | `PVTI_lAHOCTeUX84BsUW1zhL7mRM` |
| #34 Sabit Proje Senaryosu | `PVTI_lAHOCTeUX84BsUW1zhL7pIw` |
| #35 Defect'lere Gerçek Senaryo | `PVTI_lAHOCTeUX84BsUW1zhL7paE` |
| #32 Operasyon Canlı Defect | `PVTI_lAHOCTeUX84BsUW1zhL7okA` |
| #29 Defect Listeleme ve Filtreleme | `PVTI_lAHOCTeUX84BsUW1zhL7m8c` |
| #31 AI Entegresi | `PVTI_lAHOCTeUX84BsUW1zhL7oE0` |
| #30 Rapor Ekranı | `PVTI_lAHOCTeUX84BsUW1zhL7ngk` |
| #33 Tarih Bazında Raporlar | `PVTI_lAHOCTeUX84BsUW1zhL7o3g` |

Öneri: #28, #29, #30, #32, #33, #34, #35 commit + yorum sonrası Done'a alınabilir. **#31 gerçek AI çıktısı alınana kadar In progress kalmalı.**

## 7. Panodaki tarih tutarsızlıkları (senin kararın)

Hedef tarihi başlangıçtan önce olan kartlar: **#33** (başlangıç 2026-12-09, hedef 2026-11-10), **#10** (12-11 / 11-11, Done), **#16** (12-12 / 11-13). Bugünden sonra başlayacak ama Done olan kartlar: #10, #13 (başlangıç 12-15), #14. Hedef tarihi geçmiş kartlar: #28, #34, #35 (12-03). Düzeltmek istersen (tarih sana ait):

```powershell
gh project item-edit --id ITEM_ID --project-id PROJECT_ID --field-id TARGET_DATE_FIELD_ID --date 2026-12-12
```

## 8. Elle doldurulacak alanlar

Commit linki, reviewer/ekip adı, imza, tarih (issue yorumlarında ve `KOD_INCELEME_KAYDI.md` içinde). Ben bunları boş bıraktım, uydurmadım.
