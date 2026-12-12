# Kol: Motor – BIST/Kripto

Kapsam: BIST verisi ve haberleri, Kripto sekmesi (temel analiz yok, az haber).
Dosyalarım: `engine/piyasa2.py`, `engine/pazar.py`, `engine/bist_kaynak.py` (yeni), `engine/bist_fund.py`, `engine/bist_kural.py`, `engine/bist_dt.py`, `engine/yon2.py` (BIST/kripto kısmı).
Dokunmadıklarım: `docs/` (Tasarım kolu), `engine/bist_kod/` ve kullanıcının zip'indeki `bist/`, `kripto/` klasörleri (Koordinatör karşılaştırıyor).

## 1. Mevcut durum (12 Aralık 2026, main @ cb9cdf9 ve 12:13 TR Actions çalışması)

| | BIST | Kripto |
|---|---|---|
| Evren | 280 (sabit liste; Yahoo keşfi 401 "Invalid Crumb" ile düştü) | 1846 (Yahoo hazır listesi çalıştı) |
| Eleği geçen / analiz | 276 / 276 | 1222 / 1205 |
| Temel veri | 88/90 yenilendi (Yahoo) | yok (istenmiyor) |
| Haber | 12 hisse haberi (Google Haberler, güvenilir yayıncı süzgeci) | 0 |
| Uzun vade listesi | 2 | yok |
| Kurulum (gün/hafta/ay) | 6 / 2 / 5 | 13 / 5 / 4 |
| Süre | 99 sn (22 dk bütçe) | 250 sn (16 dk bütçe) |

`bist_dt.py` (dip/tepe modeli) 01:19 TR koşusunda sorunsuz çalıştı (20 sn): tepe olasılığı 0,009, 20 gün içinde dip 0,607 (%89'luk dilim, eşik 0,705 → sinyal yok). `bist_kural.py` hata vermedi.

## 2. Bulunan sorunlar

1. **Önbellekler hiç kaydedilmiyor (kritik, ortak dosya).** `run_all.sh` sonundaki `git add $(ls ... fundcache 2>/dev/null)` satırında `ls` klasörün içini `fundcache:` başlığıyla listeliyor; git `pathspec 'fundcache:'` hatasıyla tüm `add`'i reddediyor. Sonuç: `takip_bist.json`, `takip_kripto.json`, `longterm_bist.json`, `fundcache_bist/`, `bist_evren.json`, `kripto_evren.json`, `bist_abd_durum.json` ve ABD tarafının `fundcache/`, `all_syms.json`, `bilanco.json` dosyaları hiçbir çalışmada depoya girmedi (son kayıttaki "Untracked files" listesi). Takip defteri her gün sıfırdan başlıyor, temel veri her çalışmada yeniden çekiliyor (ABD'de 1006/1500), BIST evren yedeği hiç oluşmuyor.
   Düzeltme tek kelime: `ls` → `ls -d`. `run_all.sh` ortak dosya olduğu için dokunmadım; Koordinatöre not.
2. **BIST evreni 280'de takılı.** `pazar.kesif('bist')` Yahoo `screen` ucunu çağırıyor, GitHub'da 401/429 alıyor (~60 sn boşa bekleme, 180+ hata satırı). Yedek dosya da (1. madde yüzünden) yok. Borsa İstanbul'da ~600 hisse var.
3. **BIST haberleri zayıf.** Hisse başına Google Haberler sorgusu (`"THYAO" hisse`) + yayıncı süzgeci 120 hissede yalnız 12 güncel haber verdi. Şirket açıklamalarının asıl kaynağı KAP hiç kullanılmıyor.
4. **Kriptoda tokenleştirilmiş hisse/ETF sızıyor.** Asıl neden: fiyat karşılaştırması için okunan `all.json` kripto adımında henüz yok, aynı `try` içindeki `summary.json` da bu yüzden hiç okunmuyordu ("ABD fiyatları okunamadı: FileNotFoundError") → fiyat eleği hiç çalışmıyordu. Kurulum ve detay dosyalarında `NFLXB`, `COHRB`, `METAX37055`, `META40780`, `UNHON`, `ABTON`, `EWT` görüldü. Nedenler: `B` son eki kontrol edilmiyor; fiyat eşiği %2 (az işlem gören token fiyatı daha çok sapıyor); karşılaştırma yalnız ~550 ABD satırıyla yapılıyor (kripto, 11 bin sembollük tüm piyasa taramasından önce çalışıyor).
5. **Kripto evreni çok gürültülü.** Eleği geçen 1222 coinin çoğu günlük 100 bin $ hacimli çöp/meme. Kurulumlar 1 M$ likiditeyle sınırlı ama liste, arama ve yön kartındaki "200 gün üstü coin %" genişliği bu gürültüyü içeriyor.
6. **Kripto haberi sıfır.** Arayüz `summary.news.market` doluysa "Gündem" bölümünü zaten çiziyor; motor kripto için hiç doldurmuyor.

## 3. Uygulananlar (kullanıcı onayı 13 Aralık 2026: "hepsi ama kripto tarafına habere gerek yok")

- **A** `run_all.sh` `ls -d` düzeltmesi: Koordinatör kendi dalında yaptı (kol/koordinator). Bu dalda yok.
- **B BIST evreni** (`pazar.kesif`, `bist_kaynak.tv_evren/kap_evren`): sıra TradingView tarayıcısı → KAP şirket listesi → Yahoo. İlk ikisinden biri 300+ hisse verirse Yahoo hiç denenmez (401/429 fırtınası biter). Sonuç `bist_evren.json`'a yazılır; A ile kalıcı olur.
- **C BIST haberleri** (`piyasa2.py` haber bölümü, `bist_kaynak.kap_bildirim/kisa_ad`): KAP'tan son 7 günün tüm şirket bildirimleri tek istekte (`/tr/api/disclosure/members/byCriteria`), hisse başına en çok 5. Google Haberler sorgusu `("THYAO" OR "Turk Hava Yollari") (hisse OR borsa)`; şirket adı keşiften (TradingView/KAP) gelir. Hisse detayında KAP + haber yeniden eskiye en çok 8 kayıt; akışta hisse başına 1 KAP + 2 haber, son 7 gün. Ayarlar: `KAP_GUN`, `BIST_HABER_N`.
- **D Kripto kopya eleği** (`pazar.hisse_kopyasi`, `abd_dizini`): `B` son eki; fiyat eşiği %2 → %5; `summary.json` artık ayrı okunuyor (yukarıdaki hata); `all_syms.json` (tüm ABD dizini, A ile kalıcı olur) varsa: son ekli kod bir ABD hissesine denk gelip token adı şirket adını taşıyorsa ya da kod birebir bir ABD fonunun koduysa elenir. Elle yazılan kripto listesindeki coinler 3. kurala takılmaz. Sahte veriyle sınandı: NFLXB, COHRB, METAX, UNHON, ABTON, EWT elendi; ARB, LINK, OP, BTC kaldı.
- **E Kripto evreni**: listede kalma eşiği günlük 100 bin $ → 500 bin $; yön kartındaki "200 gün üstü coin %" yalnız 1 M$ üstü likit coinlerden.
- **F Kripto haberi**: kullanıcı istemedi, yapılmadı.

**Sınanmadı:** Bu oturumun ağı TradingView, KAP, Google ve Yahoo'ya kapalı; canlı uçları deneyemedim. Hepsi hata olursa sessizce eski yola düşer (BIST evreni sabit liste/önbellek, haber yalnız Google). İlk Actions koşusunda bakılacak satırlar: `evren keşfi (bist) kaynak:`, `KAP bildirimleri: … kayıt`, `BIST haber: KAP … · Google …`, `kopya eleği için ABD fiyatı:`, `hisse kopyası elendi:`.

## 4. Diğer kollara notlar

- **Koordinatör:** A senin dalında. B ve D'nin kalıcı önbelleği (bist_evren.json, all_syms.json) A'ya bağlı. Yeni dosya `engine/bist_kaynak.py` pakete girmeli; yeni pip bağımlılığı yok (requests zaten var). Bu daldaki değişiklikler yalnız pazar.py, piyasa2.py, bist_kaynak.py ve bu not.
- **Motor – ABD:** `fundcache/`, `all_syms.json`, `bilanco.json` hiç kaydedilmiyor (madde A). Ayrıca `all_syms.json` kaydedilince kripto kopya eleği onu da okuyacak (öneri D).
- **Tasarım:** BIST hisse detayındaki haberlerde artık `src='KAP'` kayıtları var (bağlantı kap.org.tr/tr/Bildirim/…). "Kaynak: Yahoo Finance / Google News" yazısı (app.js ~558) BIST'te "KAP / Google Haberler" olmalı; KAP satırlarına küçük bir rozet iyi olur. Kripto haberi kullanıcı istemediği için yok.
- **Algoritma:** BIST için `bist_kural.py` rapor değerleriyle (TEST sözlüğü) sabit; kripto kurulum sınaması 2025–2026'da başa baş/eksi (pazar.py `test`). Kripto için kural araştırması değerli olur.

## 5. Bekleyen işler
- Birleştirmeden sonraki ilk Actions koşusunda yukarıdaki log satırlarını kontrol et; TradingView ya da KAP reddederse başlıkları/uçları gözden geçir.
- BIST evreni ~600'e çıkınca BIST süresi (şu an ~100 sn / 22 dk bütçe) ve temel veri sırası (`BIST_FUND_N`=160) izlenmeli.
