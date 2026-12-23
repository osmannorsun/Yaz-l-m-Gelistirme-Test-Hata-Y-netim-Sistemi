# CHANGELOG – TaskFlow (Jira Demo)

Biçim: [Keep a Changelog](https://keepachangelog.com/tr/1.1.0/). Tarihler commit tarihidir.
Kart numaraları GitHub Projects panosundaki issue numaralarıdır (proje 4).

## [1.0] – 2026-12-21 · etiket: `v1.0`

Final sürüm. Etiket bu CHANGELOG ile birlikte commit edildikten sonra atılır (bkz. RELEASE_NOTES.md).

### Eklendi
- **#18** Kalite metrikleri: `tools/kalite_metrikleri.py` testleri ve kapsamı gerçekten ölçer,
  SQAP hedefleriyle yan yana `evidence/METRIK_TABLOSU.md` üretir (TC-142…TC-147).
- **#16** Proje Defect Log'u: `evidence/proje_defect_log.csv` (14 kayıt; önem, durum, düzeltme, doğrulama).
- **#21** `RELEASE_NOTES.md`; kurulum adımları temiz ortamda doğrulandı (`evidence/kurulum_dogrulama_v1.txt`).
- **#22** `evidence/AUDIT_RAPORU.md`: SQAP taahhütleri ile yapılanların karşılaştırması, uygunsuzluklar ve aksiyonlar.
- **#23** `docs/SUREC_IYILESTIRME.md`: öğrenilenler ve sonraki projeler için iyileştirmeler.
- **#24** Bu CHANGELOG.

### Değişti
- `requirements.txt`'e `flake8` eklendi; temiz kurulumda stil testi (TC-109) artık atlanmıyor.
- TC-109 stil denetimi `timeutil.py` ve `tools/` klasörünü de kapsıyor.

## [0.3] – 2026-12-17 · commit `41b2120`

### Eklendi
- **#16** Defect'e düzeltme notu (`fix_note`), "Test Bekliyor"a geçişte zorunlu; CSV Defect Log'a sütun.
- **#19** `retests` tablosu: her retest (Geçti/Kaldı) ayrı kayıt; kapatma/tekrar açmada not zorunlu.
- **#20** Temiz kurulum duman testi ve uçtan uca akış testi (TC-131…TC-134); `docs/KURULUM.md`.
- **#31** OpenAI uyumlu sağlayıcılar (OpenAI, Groq, Gemini); `python ai.py` ile elle deneme.
- `security.py` (CSRF, gizli anahtar, debug), `task_flow.py`, `timeutil.py`.

### Düzeltildi
- **#17** Kod inceleme bulguları B-01…B-10 (CSRF, sabit SECRET_KEY, debug, sunucu doğrulaması, atama kontrolü...).
- D-11 `reset.py` boş veritabanında çöküyordu.
- D-12 Örnek veri yerel saat, uygulama UTC yazıyordu; saatler 3 saat kayıyordu.
- D-13 Groq, Python'un varsayılan istek kimliğini 403 ile engelliyordu; AI analizi gerçek serviste çalışmıyordu.
- D-14 `max_tokens=600` düşünen modelde yanıtı kesebiliyordu.

### Değişti
- Şema v3 (`defects.fix_note`, `retests`); `migrate.py` eski veritabanını kayıt kaybı olmadan taşır.

## [0.2.1] – 2026-12-10 · commit `a3808f2`
### Kaldırıldı
- `evidence/issue_yorumlari/` altındaki 8 taslak issue yorumu.

## [0.2] – 2026-12-10 · commit `f0ca26a`
### Eklendi
- **#28** Defect yaşam döngüsü (Açık, İnceleniyor, Test Bekliyor, Tekrar Açıldı, Kapandı) ve rol kuralları.
- **#29** Defect listesi: çoklu filtre, arama, sayfalama. **#30** Rapor ekranı (KPI + pasta/çubuk/çizgi).
- **#31** Defect ekranında yapay zeka analizi (ilk sürüm). **#32** Operasyon rolüyle canlı defect formu.
- **#33** Tarih aralıklı raporlar ve CSV. **#34** Sabit proje / modül / senaryo seed verisi. **#35** 13 gerçekçi defect.
- Şema v2 ve `migrate.py`.

## [0.1.1] – 2026-11-26 · commit `ebe140b`
### Değişti
- `KOD_INCELEME_KAYDI.md` içindeki yer tutucu satır kaldırıldı.

## [0.1] – 2026-11-26 · commit `00c36b6` (ilk commit)
### Eklendi
- **#7** Giriş ve rol yönetimi, **#8** task oluşturma/atama, **#9** durum geçiş kuralları ve geçmiş,
  **#11** defect açma ve kapanış akışı, **#12** arayüz, **#13** kalite raporları, **#14** pytest testleri,
  **#15** modüllerin entegrasyonu; `.gitignore` (**#2**).
