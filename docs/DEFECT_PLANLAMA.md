# Defect Planlama (Issue #28)

Bu belge kartın "Kanıt" satırındaki üç şeyi içerir: yaşam döngüsü akış şeması, veritabanı tablo yapısı, kayıt ekranı.
Görseller: `evidence/screenshots_v2/28_4_yasam_dongusu_semasi.png`, `28_5_veritabani_tablo_yapisi.png`, `28_1_defect_kayit_formu.png`.

## 1. Kayıt formu alanları

| Alan | Zorunlu | Kural |
|---|---|---|
| Başlık | Evet | En fazla 200 karakter |
| Tekrarlama adımları (`description`) | Evet | Boş bırakılamaz |
| Önem (`severity`) | Evet | Minor / Major / Critical |
| Öncelik (`priority`) | Evet | Low / Medium / High / Critical |
| Modül | Hayır | Tanımlı modüllerden biri |
| Atanan developer | Hayır | Boş bırakılırsa task'taki developer atanır; seçilirse rolü developer olmalı |

Kurallar `defect_flow.validate_defect_form` içindedir. Sunucu tarafında doğrulanır; form `required` alanları yalnızca kolaylıktır.

## 2. Yaşam döngüsü ve rol kuralları

| Durum | Geçilebilecek durum | Kim yapar |
|---|---|---|
| Açık | İnceleniyor | Developer (kendisine atanmışsa) |
| İnceleniyor | Test Bekliyor | Developer (kendisine atanmışsa) |
| Test Bekliyor | Kapandı | QA |
| Test Bekliyor | Tekrar Açıldı | QA |
| Tekrar Açıldı | İnceleniyor | Developer (kendisine atanmışsa) |
| Kapandı | (yok) | – |

- **Yazılımcı hiçbir durumda Kapandı yapamaz.** Kapatma yalnızca QA'dadır (ve admin).
- Admin, tabloda tanımlı tüm geçişleri yapabilir. Operasyon rolü hiçbir geçiş yapamaz.
- Task akışıyla bağlantı: Task Fix→Retest olunca açık defect'ler otomatik Test Bekliyor; QA Approved olunca kapanmamış defect'ler Kapandı olur. Retest'teki bir task'ın defect'i QA tarafından "Tekrar Açıldı" yapılırsa task Defect durumuna döner.
- Her geçiş task geçmişine yazılır (`Defect #n: Açık → İnceleniyor`).

## 3. Veritabanı

`defects` tablosu: id, task_id, title, description, severity, priority, status, module_id, assignee_id, reporter_id, environment (Test / Canlı Ortam), ai_analysis, created_at, fixed_at, closed_at.
Durum, önem, öncelik ve ortam alanları `CHECK` kısıtlıdır; geçersiz değer veritabanına giremez.
Tam sütun listesi için `28_5_veritabani_tablo_yapisi.png` ve `schema.sql`.

Eski (v1) veritabanı `migrate.py` ile otomatik taşınır: Open→Açık, Fixed→Test Bekliyor, Closed→Kapandı. Eski kayıtlarda kapanış zamanı tutulmadığı için `closed_at` boş kalır.

## 4. Doğrulayan testler

`tests/test_defect_flow.py` (birim) ve `tests/test_defects.py` (entegrasyon). Sonuçlar: `evidence/test_ciktisi_v2.txt`.
