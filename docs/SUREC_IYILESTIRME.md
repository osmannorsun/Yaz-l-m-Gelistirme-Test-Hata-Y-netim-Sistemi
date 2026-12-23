# Süreç İyileştirme Notu – Issue #23

**Proje:** TaskFlow (Jira Demo) · 8 hafta · **Tarih:** 21.12.2026
Her madde projede yaşanmış bir duruma ve kanıtına dayanır; "nasıl ölçülür" sütunu bir sonraki
projede iyileştirmenin gerçekleşip gerçekleşmediğini kontrol etmek içindir.

## Öğrenilenler (özet)
- **İşe yarayan:** Kanban kartlarındaki Açıklama / Kriter / Kanıt üçlüsü işi ölçülebilir yaptı;
  her kartın kriterine karşılık test yazmak (TC numaralarıyla) kanıtı kendiliğinden üretti.
  Kural tabloları (durum geçişleri, roller) Flask'tan bağımsız modüllerde tutulduğu için birim
  testleri kolaydı. Kuralları bilerek bozup testlerin kırıldığını görmek, testlerin gerçekten bir
  şey denetlediğini kanıtladı.
- **Zorlayan:** Plan (SQAP) ile uygulama zamanla ayrıştı; konfigürasyon kayıtları (commit,
  etiket, CHANGELOG) sona kaldı; sahte sunucuyla geçen testler gerçek serviste çıkan hataları
  göstermedi.

## İyileştirme maddeleri
| # | Gözlem (ne oldu) | Kanıt | Sonraki projede yapılacak | Nasıl ölçülür |
|---|---|---|---|---|
| 1 | Commit'ler doğrudan `main`'e, mesajlar "new"/"sil", kart numarası yok; inceleme izi kalmadı | `git log`; AUDIT U-02, U-11 | Her kart için `feature/NN-kisa-ad` dalı, PR ve diğer öğrencinin onayı; commit biçimi `#NN açıklama`. Araç Bakım projesindeki PR akışı ve PR şablonu kullanılır | Commit'lerin ≥ %90'ında kart numarası; `main`'e doğrudan commit = 0 |
| 2 | Testler yalnızca yerelde çalıştı; projede CI yok | Repoda `.github/workflows` yok (Araç Bakım'da var ve her PR'da test + Docker derlemesi koşuyor) | İlk haftada GitHub Actions ile `pytest` + `flake8` + `tools/kalite_metrikleri.py`; kırmızı PR birleştirilmez | Her PR'da yeşil CI; metrik tablosu her PR'da otomatik üretilir |
| 3 | SQAP depoda değildi ve güncellenmedi (flake8 sınırı 130 yazıyor, 100 uygulandı; metrik tablosu Hafta 7 yerine 8'de) | AUDIT U-05, U-06; SQAP.docx yalnızca ekip bilgisayarında | SQAP, SRS, SDD Markdown olarak `docs/` altında tutulur; her sprint sonunda 10 dakikalık "plan–uygulama" kontrolü | Audit'te plan–uygulama uyumsuzluğu sayısı (bu projede 3) → 0 |
| 4 | Sahte sunucuyla tüm AI testleri geçti, ama gerçek Groq servisi 403 verdi ve yanıt token sınırına takılıyordu | Defect Log D-13, D-14; `evidence/ai_yanit_kaydi_groq.txt` | Harici servis kartının kriterine "gerçek servisle en az bir başarılı çağrı" eklenir; bu deneme yayından önce bir kez elle yapılıp kayda geçer | Yayından sonra gerçek ortamda bulunan harici servis hatası = 0 |
| 5 | API anahtarı sohbete ve komut satırına açık yazıldı | Hafta 8 Groq doğrulaması | Anahtarlar yalnızca ortam değişkeni ya da `.env` dosyasında (`.gitignore`'da) tutulur; paylaşılan ekran ve mesajlara yazılmaz; sızarsa hemen iptal edilip yenilenir | Depoda ve paylaşılan kayıtlarda açık anahtar = 0 |
| 6 | Saat dilimi kuralı baştan konmadı: örnek veri yerel saat, uygulama UTC yazdı, ekran görüntülerinde 3 saat kayma görüldü | Defect Log D-12 | Tasarımda (SDD) "veritabanı UTC, gösterim yerel saat" kuralı ilk haftada yazılır ve testle korunur | Zamanla ilgili defect sayısı |
| 7 | Örnek veri gösterim için kuruldu; ölçüm için uygun değildi ("ilk seferde geçme" %0) | AUDIT U-01; `evidence/METRIK_TABLOSU.md` | Demo verisi ile ölçüm verisi ayrılır; metriğin veri kaynağı SQAP'ta açıkça yazılır | Metrik tablosunda "veri kaynağı belirsiz" satırı = 0 |
| 8 | Bazı kriterler ölçülemezdi ("anlık arama", "gecikmesiz"); bazı kartlarda tarih ya da alan eksikti | Kart #29, #30; AUDIT U-09, U-10 | Kriterlerde sayı kullanılır (ör. "2000 kayıtta < 200 ms"); kart açılırken tarih ve alan kontrolü yapılır | Ölçülemeyen kriter sayısı; tarihi tutarsız kart = 0 |

## Bir sonraki projenin ilk haftası için kontrol listesi
- [ ] Depo + dal koruması (`main`'e doğrudan push kapalı) + PR şablonu
- [ ] CI: pytest + flake8 + metrik betiği
- [ ] SQAP / SRS / SDD `docs/` altında, sürüm numaralı
- [ ] Zaman, para birimi ve dil kuralları tasarıma yazıldı
- [ ] Harici servisler için gerçek ortam deneme adımı karta eklendi; anahtar yönetimi belli
- [ ] Demo verisi ve ölçüm verisi ayrı
