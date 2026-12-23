# Metrik Tablosu (Issue #18)

Ölçüm zamanı: 2026-12-21 22:35 · Komut: `python tools/kalite_metrikleri.py` · Hedefler: SQAP bölüm 7

| Metrik | Tanım | Hedef | Sonuç | Durum |
|---|---|---|---|---|
| Test başarı oranı | Geçen test / toplam test | %100 | %100.0 (181/181 geçti, 0 başarısız, 0 atlandı) | ✔ Karşılandı |
| Kod kapsamı (app.py) | pytest-cov ile app.py satır kapsamı | En az %80 | %98.9 (proje toplamı %98.6) | ✔ Karşılandı |
| Defect sayısı | Bulunan toplam defect, önem dağılımıyla | Yayında açık Critical/Major = 0 | Toplam 14 defect (Info 4, Major 4, Minor 6); açık Critical/Major = 0 | ✔ Karşılandı |
| Defect kapanış oranı | Kapanan defect / toplam defect | En az %90 | %100.0 (14/14) | ✔ Karşılandı |
| İlk seferde geçme | Defect'siz onaylanan task oranı (uygulama raporu) | En az %70 | %0 (örnek veri, uygulama rapor ekranı hesabı) | ✘ Karşılanmadı |

## Kaynaklar ve notlar
- Test ve kapsam: betik `pytest --junitxml --cov=. --cov-report=json` çalıştırır.
- Defect: `evidence/proje_defect_log.csv` (kod inceleme B-01…B-10 ve Hafta 8'de testlerle/gerçek servis denemesiyle bulunan D-11…D-14).
- İlk seferde geçme uygulamanın örnek verisi üzerinden ölçülür; uygulamanın kendi rapor ekranındaki KPI ile aynı hesaptır.
- Atlanan testler başarı oranının paydasına girmez.
- İlk seferde geçme: örnek veride onaylanan/canlıya alınan 3 task'ın hepsinde bilerek defect var (Issue #35, defect ekranlarını göstermek için). Sonuç gerçek ölçümdür ama gerçek kullanım verisi olmadığı için kalite göstergesi olarak anlamlı değildir; örnek veri hedefe uydurulmak için değiştirilmedi. Bkz. evidence/AUDIT_RAPORU.md (U-01).
