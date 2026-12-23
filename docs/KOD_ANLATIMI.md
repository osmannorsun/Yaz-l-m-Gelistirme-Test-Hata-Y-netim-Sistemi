# Kod Anlatımı (sunum için kısa harita)

Kural: `app.py` sadece bağlar; iş kuralları Flask'tan bağımsız modüllerdedir. Rotalar ince kalır.

| Dosya | Ne yapar | Sunumda ne söylenir |
|---|---|---|
| `app.py` | Yalnızca bağlar: DB, oturum, task rotaları, modüllerin `register` çağrıları | "Kurallar burada değil; app.py ince. #17'de flake8 bulguları 33'ten 0'a indi, docstring eklendi." |
| `task_flow.py` | Task durumları, geçiş tablosu, yeni task formu ve atama kontrolü (#17) | "Öncelik ve atanan kişi artık sunucuda doğrulanıyor (B-05/B-06); geçmiş notu eski→yeni kişiyi yazar (B-10)." |
| `security.py` | Gizli anahtar, debug ayarı, CSRF jetonu (#17) | "Sabit anahtar yok (B-02), debug varsayılan kapalı (B-03), her POST jeton ister; jetonsuz istek 400 (B-04)." |
| `defect_flow.py` | Defect durumları, kim hangi geçişi yapar, form doğrulaması; düzeltme/retest notu kuralları (#16/#19) | "Kural tek yerde (tablo). Yazılımcı Kapandı'ya geçemez. Test Bekliyor'a geçerken düzeltme notu, Kapandı/Tekrar Açıldı'da retest notu zorunlu." |
| `defects.py` | Defect rotaları: liste/filtre, detay, geçiş, canlı defect, AI analizi; `record_fix`, `record_retest` | "Filtrede kullanıcı girdisi hep `?` ile bağlanır. Her retest ayrı satır: kaldı-geçti geçmişi kaybolmaz (#19)." |
| `ai.py` | AI servisine istek (Anthropic veya OpenAI uyumlu: OpenAI/Groq/Gemini), yanıtı doğrulama, `python ai.py` ile elle deneme | "Sağlayıcı ortam değişkeniyle seçilir. Servis düşerse `AIError` yakalanır, mesaj gösterilir, kayıt etkilenmez. Testler sahte sunucuyla; gerçek servis ayrıca denenmeli." |
| `reporting.py` | Rapor sayıları, tarih filtresi, CSV (Defect Log: düzeltme notu + son retest sütunları) | "Tarih filtresi verilmezse tüm zamanlar. CSV'de formül enjeksiyonu etkisizleştirilir." |
| `charts.py` | Sunucuda SVG grafik (pasta, çubuk, çizgi) | "Projede JavaScript yok; grafikler HTML içinde SVG olarak çizilir. Etiketler `escape` edilir (XSS yok)." |
| `timeutil.py` | Saat dilimi: veritabanı UTC, ekran/CSV/rapor günleri yerel saat (varsayılan Europe/Istanbul) | "Önceden örnek veri yerel, uygulama UTC yazıyordu; saatler 3 saat kayıyordu. Artık tek kural: kayıt UTC, gösterim yerel." |
| `seed.py` | Sabit proje, modüller, senaryolar, 13 örnek defect; düzeltilenlerin notu ve retest kayıtları | "Tek komut (`python seed.py`), tekrar çalıştırınca çoğalmaz (idempotent)." |
| `migrate.py` | Eski veritabanını şema v3'e taşır | "v1→v2 tabloyu yeniden kurar; v2→v3 yalnızca `fix_note` sütunu ekler. Kayıtlar korunur." |
| `schema.sql` | Şema v3: CHECK kısıtları, `defects.fix_note`, `retests` tablosu | "Retest sonucu yalnızca Geçti/Kaldı olabilir; geçersiz değer veritabanına giremez." |
| `reset.py` | Task/defect/retest/geçmişi siler (B-09) | "Onay ister (EVET) ya da `--yes`; boş veritabanında da çökmez." |
| `tests/conftest.py` | Geçici DB, `CsrfClient`, AI ortam izolasyonu | "Testler CSRF'i kapatmaz; tarayıcı gibi jetonu gönderir. Gerçek AI anahtarı testlere sızmaz." |

## Hafta 8 (#18, #21, #22, #23, #24)

| Modül / dosya | Ne yapar | Sunumda ne söylenir |
|---|---|---|
| `tools/kalite_metrikleri.py` | pytest + kapsam ölçümünü çalıştırır, Defect Log'u okur, SQAP hedefleriyle yan yana tablo yazar | "Metrikleri elle doldurmadık; tek komutla ölçülüyor ve tekrarlanabiliyor." |
| `evidence/METRIK_TABLOSU.md` | 5 metrik: hedef / sonuç / durum | "5 hedeften 4'ü tuttu; ilk seferde geçme örnek veride %0, nedenini saklamadık." |
| `evidence/proje_defect_log.csv` | Projenin kendi hataları: B-01…B-10, D-11…D-14 | "Her hatanın önemi, düzeltmesi ve onu doğrulayan test numarası var." |
| `RELEASE_NOTES.md` | Özellikler, düzeltmeler, bilinen sorunlar, kurulum | "Kurulum adımlarını temiz ortamda harfiyen uyguladık; çıktı evidence'ta." |
| `evidence/AUDIT_RAPORU.md` | SQAP'ın 22 maddesi ↔ gerçek kayıtlar; 12 uygunsuzluk + aksiyon | "En büyük açığımız konfigürasyon yönetimiydi: etiket, CHANGELOG, commit mesajları." |
| `docs/SUREC_IYILESTIRME.md` | 8 iyileştirme maddesi, her biri kanıtlı ve ölçülebilir | "Sahte sunucuyla geçen test gerçek servis hatasını göstermedi; bunu süreç maddesi yaptık." |
| `CHANGELOG.md` | Sürüm geçmişi, commit'lerle eşlenmiş | "v1.0 etiketi bu commit'ten sonra atılıyor." |

## Kart → kod → test

| Kart | Kod | Testler |
|---|---|---|
| #16 Defect kaydı ve doğrulama | `defect_flow.validate_move_note`, `defect_log_gaps`, `defects.record_fix`, şema v3 | TC-93…TC-96, TC-99, TC-103…TC-105, TC-107, TC-108 |
| #19 Retest | `retests` tablosu, `defects.record_retest`, task onayında toplu retest kaydı | TC-97, TC-98, TC-100…TC-102, TC-106, TC-134 |
| #17 Hata düzeltme | `security.py`, `task_flow.py`, `app.py`, `reset.py`, test stil düzeltmeleri | TC-109…TC-122 (bulgu başına) |
| #31 AI | `ai.settings`, `build_request`, `openai_text`, `parse_text`, `main` | TC-123…TC-130, TC-140, TC-141 (+ mevcut TC-27…TC-39) |
| #20 Final build | Temiz kurulum duman testi, uçtan uca akış | TC-131…TC-134 |
| Saat tutarlılığı (#17 kapsamında bulunan hata) | `timeutil.py`, `reporting._between/trend`, şablonlarda `yerel` filtresi | TC-135…TC-139 |

Bilinen sınırlar (sorulursa açıkça söyle): arama anlık değil, butonla çalışır (JS yok); AI gerçek servisle (Groq, openai/gpt-oss-20b) komut satırından doğrulandı; 403 sorunu istek kimliğiyle çözüldü (`evidence/ai_yanit_kaydi_groq.txt`); eski kayıtlarda `closed_at` ve `fix_note` boştur (detayda "eski kayıt" yazar); `SECRET_KEY` verilmezse sunucu yeniden başlayınca oturumlar düşer; testlerde 3 ResourceWarning (kapatılmamış SQLite bağlantısı, önceden de vardı).
