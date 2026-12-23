# ARFEZ AI v7.1 — Survivorship-Free Tarihsel Veri Sözleşmesi (P0-3)

**Şartname Referansı:** `ARFEZ_AI_v7.1.md` Bölüm `81.2`  
**Veritabanı Şeması:** `backend/migrations/0004_arfez_v71_pit_universe_and_bars.sql`

## 1. Kalıcı Kimlik (`security_id`)
Ticker sembolleri zamanla değişebildiği veya başka şirketlere yeniden tahsis edilebildiği için tüm tarihsel tablolar kalıcı `security_id` anahtarını kullanır (`security_master`).

## 2. Tarihsel Evren Üyeliği (`universe_membership_pit`)
- `index_code`: `SP500` veya `NASDAQ`.
- `effective_from` / `effective_to`: bir `decision_time` anında yalnızca o an endekste bulunan şirketler dahil edilir.
- Üyelik snapshot'ı eksikse üretilen her veri kümesi ve backtest sonucu otomatik olarak **`LIMITED_DATA`** etiketlenir; tam evren performansı olarak sunulamaz.

## 3. Delisting, İflas ve Birleşme Protokolü
- **Delist (`DELISTED_OTHER`):** Son işlem günü kapanış fiyatıyla evrende tutulur, silinmez (`final_settlement_px`).
- **İflas (`BANKRUPTCY`):** Chapter 7/11 ilan gününde `0.00 USD` (veya doğrulanmış OTC uzlaşma fiyatı) kaydedilir.
- **Nakit Birleşme (`MERGER_CASH`):** Teklif fiyatı (`ratio_or_amount`).
- **Hisse Birleşme (`MERGER_STOCK`):** `değişim_oranı × alıcı_kapanış`.

## 4. Zorunlu PIT Alanları
Her tarihsel satırda aşağıdakiler zorunludur:
- `published_at` (UTC timezone-aware ISO-8601)
- `available_at` (UTC timezone-aware, `available_at >= published_at`)
- `retrieved_at` (UTC timezone-aware, `retrieved_at >= available_at`)
- `asof_date` (`YYYY-MM-DD`)
- `revision_no` (`>= 1`, her `(security_id, bar_date, source)` için benzersiz monoton artan revizyon)

## 5. Dış Sağlayıcı / Lisans Durumu (Dürüstlük Notu)
Bu depoda canlı lisanslı delisting/üyelik veya L1 NBBO verisi **bağlı değildir**. `PROJECT_OWNER` onaylı veri sağlayıcısı bağlanana kadar üretilen tüm yerel veri setleri `LIMITED_DATA` statüsünde işaretlenir.
