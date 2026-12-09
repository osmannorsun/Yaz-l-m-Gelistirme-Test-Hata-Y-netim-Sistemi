# Kod Anlatımı (sunum için kısa harita)

Kural: `app.py` sadece bağlar; iş kuralları Flask'tan bağımsız modüllerdedir. Rotalar ince kalır.

| Dosya | Ne yapar | Sunumda ne söylenir |
|---|---|---|
| `defect_flow.py` | Defect durumları, kim hangi geçişi yapar, form doğrulaması | "Kural tek yerde (tablo). Yazılımcı Kapandı'ya geçemez; bunu hem birim testle hem rota testiyle doğruladık." |
| `defects.py` | Defect rotaları: liste/filtre, detay, geçiş, canlı defect, AI analizi | "Filtrede kullanıcı girdisi hep `?` ile bağlanır (SQL injection yok); sorgu parçaları sabittir." |
| `ai.py` | AI servisine istek, yanıtı doğrulama | "Servis düşerse `AIError` yakalanır, kullanıcıya mesaj gösterilir, defect kaydı etkilenmez. Model çıktısı doğrulanmadan kaydedilmez." |
| `reporting.py` | Rapor sayıları, tarih filtresi, CSV | "Tarih filtresi verilmezse tüm zamanlar. Hatalı aralıkta uyarı verir, filtreyi uygulamaz." |
| `charts.py` | Sunucuda SVG grafik (pasta, çubuk, çizgi) | "Projede JavaScript yok; grafikler HTML içinde SVG olarak çizilir. Etiketler `escape` edilir (XSS yok)." |
| `seed.py` | Sabit proje, modüller, senaryolar, 13 örnek defect | "Tek komut (`python seed.py`), tekrar çalıştırınca çoğalmaz (idempotent)." |
| `migrate.py` | Eski veritabanını yeni şemaya taşır | "SQLite CHECK kısıtını değiştiremez; tabloyu yeniden kurup veriyi kopyalarız. Eski durum adları eşlenir." |
| `schema.sql` | Şema v2 (CHECK kısıtlı durum/önem/öncelik/ortam, indeksler) | "Geçersiz değer veritabanına giremez." |

Bilinen sınırlar (sorulursa açıkça söyle): arama anlık değil, butonla çalışır (JS yok); AI çağrısı gerçek servisle `KANIT_REHBERI_V2.md` bölüm 4'teki adımlarla doğrulanmalı; eski kayıtlarda `closed_at` boştur; `app.py` eski stil bulguları Issue #17'de.
