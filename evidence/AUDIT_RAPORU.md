# Kalite Denetimi (Audit) Raporu – Issue #22

**Proje:** TaskFlow (Jira Demo) · **Referans:** SQAP.docx sürüm 1.0, bölüm 9 (Denetim Planı)
**Denetim tarihi:** 21.12.2026 · **Denetleyen:** ____ · **Onaylayan:** ____
**Yöntem:** SQAP'taki her taahhüt, depodaki dosyalar, git geçmişi, GitHub Projects panosunun
21.12.2026 dışa aktarımı (`gh project item-list 4`) ve gerçek komut çıktılarıyla karşılaştırıldı.

## 1. Özet
| Sonuç | Sayı |
|---|---|
| SQAP maddesi denetlendi | 22 |
| Uygun | 11 |
| Uygun olmayan madde | 11 |
| Uygunsuzluk kaydı | 12 (madde 21 iki kayıt içerir) – 4'ü bu denetimde kapatıldı, 8'i açık; her biri için aksiyon yazıldı |

Açık **Critical/Major defect yok**; SQAP 5.1 çıkış kriteri karşılanıyor. Açık uygunsuzlukların
hiçbiri yazılımın çalışmasını engellemiyor; çoğu konfigürasyon yönetimi ve kayıt disiplini ile ilgili.

## 2. SQAP maddelerine göre denetim
| # | SQAP bölümü | Taahhüt | Bulgu / kanıt | Sonuç |
|---|---|---|---|---|
| 1 | 3 Standartlar | PEP 8, flake8 | `flake8 --max-line-length=100`: 0 bulgu (`evidence/flake8_ciktisi_v3.txt`) | ✔ Uygun |
| 2 | 3 Standartlar | flake8 satır sınırı 130 | Uygulanan sınır 100 (daha sıkı); plan güncel değil | ✘ U-06 |
| 3 | 3 Standartlar | snake_case, BÜYÜK_HARF sabitler | Kod incelemesi madde 1, 4 | ✔ Uygun |
| 4 | 3 Standartlar | Parametreli SQL, hash'li parola, yetki, sırlar kodda yok | B-02, B-04, B-07 kapatıldı; SQL parametreli; parola `generate_password_hash` | ✔ Uygun |
| 5 | 3 Standartlar | Commit mesajı kısa, konuya özgü, kart numaralı | Git geçmişi: 5 commit'in 3'ü "new"/"sil", hiçbirinde kart numarası yok | ✘ U-02 |
| 6 | 3 Standartlar | `*.db`, `__pycache__` depoda yok | `.gitignore` var; depoda `.db` yok | ✔ Uygun |
| 7 | 4 Review | Kontrol listesiyle kod incelemesi, bulgu kaydı | `evidence/KOD_INCELEME_KAYDI.md`: 15 madde, 10 bulgu | ✔ Uygun |
| 8 | 4 Review | Bulgular kapatılır, kayıt güncellenir | B-01…B-10 kapandı; ancak kontrol listesi madde 12–13 eski bilgi gösteriyordu | ✘ U-08 (kapatıldı) |
| 9 | 2, 4 Review | Karşılıklı gözden geçirme (diğer öğrenci) | Kayıtta "Doğrulayan / tarih" boş; kimin incelediği belgelenmemiş | ✘ U-07 |
| 10 | 4 Review | Kod değişiklikleri incelenerek birleşir | Tüm commit'ler doğrudan `main`'e; dal/PR kaydı yok | ✘ U-11 |
| 11 | 5 Test | Birim, entegrasyon, arayüz, fonksiyonel test | 181 test; temiz kurulum ve uçtan uca testler (TC-131…TC-134) | ✔ Uygun |
| 12 | 5.1 Çıkış kriteri | Tüm testler geçiyor, açık Critical/Major yok | 181/181 geçti; açık Critical/Major = 0 (`evidence/METRIK_TABLOSU.md`) | ✔ Uygun |
| 13 | 5.1 | Testler geçici veritabanı kullanır, tek komut | `conftest.py` geçici DB; `pytest` tek komut | ✔ Uygun |
| 14 | 6 Defect | Her defect'te önem, durum, düzeltme bilgisi | Uygulamada `fix_note` + retest kaydı (#16/#19); `evidence/proje_defect_log.csv` 14 kayıt | ✔ Uygun |
| 15 | 6, 10 Kayıtlar | Defect Log dosyası tutulur | Proje Defect Log dosyası bu denetime kadar yoktu | ✘ U-12 (kapatıldı) |
| 16 | 7 Metrikler | 5 metrik, hedef ve sonuç yan yana | `evidence/METRIK_TABLOSU.md`: 4/5 hedef karşılandı | ✔ Uygun |
| 17 | 7 Metrikler | İlk seferde geçme ≥ %70 | Örnek veride %0 | ✘ U-01 |
| 18 | 7, 10 | Metrik tablosu Hafta 7'de hazırlanır | Hafta 8'de (21.12.2026) hazırlandı | ✘ U-05 (kapatıldı, gecikmeli) |
| 19 | 8 Konfigürasyon | Final sürüm `v1.0` etiketi | Depoda hiç etiket yok (`git tag` boş) | ✘ U-03 |
| 20 | 8 Konfigürasyon | Değişiklikler CHANGELOG'a işlenir | CHANGELOG yoktu; #24 kapsamında `CHANGELOG.md` yazıldı | ✘ U-04 (kapatıldı) |
| 21 | 8 Konfigürasyon | Kartlarda açıklama, kriter, kanıt | 33 kartın 32'sinde var; **#1**'de kriter ve kanıt yok. #10, #16, #33'te hedef tarihi başlangıçtan önce | ✘ U-09, U-10 |
| 22 | 1.1 Referanslar | SRS, SDD, kanban, depo | SRS ve SDD depoda değil (yalnızca ekip bilgisayarında); kanban ve depo var | ✔ Uygun (gözlem: SRS ve SDD'nin depoya eklenmesi önerilir) |

## 3. Uygunsuzluklar ve aksiyonlar
Sorumlu sütunu SQAP bölüm 2'deki rol dağılımına göredir (PY/DEV: proje yöneticisi / geliştirici,
SQA: SQA sorumlusu).

| ID | Uygunsuzluk | Önem | Aksiyon | Sorumlu (SQAP rolü) | Durum |
|---|---|---|---|---|---|
| U-01 | "İlk seferde geçme" hedefi (≥ %70) karşılanmadı: örnek veride onaylanan 3 task'ın hepsi bilerek defect'li | Minor | SQAP 7'de metriğin veri kaynağı "gerçek kullanım / kabul testi verisi" olarak netleştirilecek; örnek veri hedefe uydurulmak için değiştirilmeyecek | SQA | Açık |
| U-02 | Commit mesajları anlamsız ("new", "sil"), kart numarası yok | Minor | Bundan sonraki commit'ler `#NN kısa açıklama` biçiminde; Hafta 8 commit'i bu biçimde atılacak (öneri: `#18 #21 #22 #23 #24 metrikler, release notes, audit, CHANGELOG`) | PY/DEV | Açık |
| U-03 | `v1.0` etiketi yok | Major (sürüm izlenebilirliği) | Hafta 8 commit'inden sonra `git tag v1.0` ve `git push origin v1.0` | PY/DEV | Açık |
| U-04 | CHANGELOG yoktu | Minor | `CHANGELOG.md` yazıldı (git geçmişinden, commit'lerle eşlenmiş) | PY/DEV | Kapatıldı |
| U-05 | Metrik tablosu planlanan haftada (7) hazırlanmadı | Minor | 21.12.2026'da ölçüldü; ölçüm betikleştirildi ki her an tekrarlanabilsin | SQA | Kapatıldı |
| U-06 | SQAP'ta flake8 sınırı 130, uygulanan 100 | Info | SQAP bölüm 3 "en fazla 100 karakter" olarak güncellenecek | SQA | Açık |
| U-07 | Kod inceleme kaydında doğrulayan kişi/tarih yok; karşılıklı review belgelenmemiş | Minor | Kayıttaki "Doğrulayan / tarih" alanı ekip tarafından doldurulacak | SQA | Açık |
| U-08 | Kod inceleme kontrol listesi madde 12–13 güncel değildi ("docstring yok", "26 test") | Info | Madde 12 ve 13 güncel duruma göre düzeltildi | SQA | Kapatıldı |
| U-09 | Kanban #1'de kriter ve kanıt alanı yok | Info | #1 açıklamasına Kriter ve Kanıt satırları eklenecek | PY/DEV | Açık |
| U-10 | Kanban #10, #16, #33'te hedef tarihi başlangıç tarihinden önce | Info | Hedef tarihleri düzeltilecek (`gh project item-edit` ya da pano üzerinden) | PY/DEV | Açık |
| U-11 | Değişiklikler dal/PR olmadan doğrudan `main`'e gönderildi; inceleme izi yok | Minor | Sonraki işlerde `feature/...` dalı + PR + diğer öğrencinin onayı (Araç Bakım projesindeki akış örnek alınabilir) | PY/DEV + SQA | Açık |
| U-12 | Proje Defect Log dosyası yoktu | Minor | `evidence/proje_defect_log.csv` oluşturuldu (14 kayıt) | SQA | Kapatıldı |

## 4. Kanıtlar
`evidence/METRIK_TABLOSU.md`, `evidence/proje_defect_log.csv`, `evidence/KOD_INCELEME_KAYDI.md`,
`evidence/test_ciktisi_v3.txt`, `evidence/flake8_ciktisi_v3.txt`, `evidence/kurulum_dogrulama_v1.txt`,
`CHANGELOG.md`, `RELEASE_NOTES.md`, `git log`, kanban dışa aktarımı (21.12.2026).
