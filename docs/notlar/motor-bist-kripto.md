# Kol: Motor – BIST/Kripto

Kapsam: BIST verisi ve haberleri, Kripto sekmesi (temel analiz yok, az haber).
Dosyalarım: `engine/piyasa2.py`, `engine/pazar.py`, `engine/bist_fund.py`, `engine/bist_kural.py`, `engine/bist_dt.py`, `engine/yon2.py` (BIST/kripto kısmı).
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

`bist_dt.py` (dip/tepe modeli) ve `bist_kural.py` (USD momentum) 22:09'daki paketle geldi; ilk gerçek çalışmaları 22:08'de başlayan Actions koşusunda. Sonucu henüz görmedim.

## 2. Bulunan sorunlar

1. **Önbellekler hiç kaydedilmiyor (kritik, ortak dosya).** `run_all.sh` sonundaki `git add $(ls ... fundcache 2>/dev/null)` satırında `ls` klasörün içini `fundcache:` başlığıyla listeliyor; git `pathspec 'fundcache:'` hatasıyla tüm `add`'i reddediyor. Sonuç: `takip_bist.json`, `takip_kripto.json`, `longterm_bist.json`, `fundcache_bist/`, `bist_evren.json`, `kripto_evren.json`, `bist_abd_durum.json` ve ABD tarafının `fundcache/`, `all_syms.json`, `bilanco.json` dosyaları hiçbir çalışmada depoya girmedi (son kayıttaki "Untracked files" listesi). Takip defteri her gün sıfırdan başlıyor, temel veri her çalışmada yeniden çekiliyor (ABD'de 1006/1500), BIST evren yedeği hiç oluşmuyor.
   Düzeltme tek kelime: `ls` → `ls -d`. `run_all.sh` ortak dosya olduğu için dokunmadım; Koordinatöre not.
2. **BIST evreni 280'de takılı.** `pazar.kesif('bist')` Yahoo `screen` ucunu çağırıyor, GitHub'da 401/429 alıyor (~60 sn boşa bekleme, 180+ hata satırı). Yedek dosya da (1. madde yüzünden) yok. Borsa İstanbul'da ~600 hisse var.
3. **BIST haberleri zayıf.** Hisse başına Google Haberler sorgusu (`"THYAO" hisse`) + yayıncı süzgeci 120 hissede yalnız 12 güncel haber verdi. Şirket açıklamalarının asıl kaynağı KAP hiç kullanılmıyor.
4. **Kriptoda tokenleştirilmiş hisse/ETF sızıyor.** Kurulum ve detay dosyalarında `NFLXB`, `COHRB`, `METAX37055`, `META40780`, `UNHON`, `ABTON`, `EWT` görüldü. Nedenler: `B` son eki kontrol edilmiyor; fiyat eşiği %2 (az işlem gören token fiyatı daha çok sapıyor); karşılaştırma yalnız ~550 ABD satırıyla yapılıyor (kripto, 11 bin sembollük tüm piyasa taramasından önce çalışıyor).
5. **Kripto evreni çok gürültülü.** Eleği geçen 1222 coinin çoğu günlük 100 bin $ hacimli çöp/meme. Kurulumlar 1 M$ likiditeyle sınırlı ama liste, arama ve yön kartındaki "200 gün üstü coin %" genişliği bu gürültüyü içeriyor.
6. **Kripto haberi sıfır.** Arayüz `summary.news.market` doluysa "Gündem" bölümünü zaten çiziyor; motor kripto için hiç doldurmuyor.

## 3. Öneriler (onay bekliyor; sıra önceliğe göre)

| # | Öneri | Dosya | Risk |
|---|---|---|---|
| A | `run_all.sh`: `ls` → `ls -d` (önbellekler kalıcı olsun) | ortak: run_all.sh | çok düşük; Koordinatör uygulamalı |
| B | BIST evreni: Yahoo keşfi çalışmazsa yedek kaynak (İş Yatırım / KAP hisse listesi ya da depoda tutulan `bist_evren.json`), keşfi tek denemeyle sınırla | pazar.py | düşük |
| C | BIST haberleri: KAP bildirimleri (hisse başına son 5 açıklama, başlık + tür + bağlantı) + Google Haberler'de sorguyu şirket adıyla genişlet (`"THYAO" OR "Türk Hava Yolları"`), süre 4 günden 7 güne | piyasa2.py | orta (KAP'ın resmi açık API'si yok; çalışmazsa sessizce atlanır) |
| D | Kripto kopya eleği: `B` son eki, %2 → %5 eşik, `all_syms.json` (tüm ABD sembolleri) ile karşılaştırma, ad listesine ETF/fon ihraççıları | pazar.py, piyasa2.py | düşük |
| E | Kripto evreni: listede kalma eşiği 100 bin $ → 500 bin $ günlük hacim, genişlik ölçüsü yalnız likit coinlerden | piyasa2.py, pazar.py | düşük (kurulumlar zaten 1 M$ ile sınırlı) |
| F | Kripto haberleri: az ve öz piyasa gündemi (CoinDesk / Cointelegraph RSS + Google Haberler "Bitcoin OR kripto" TR), en çok 20 başlık; coin başına haber yok | piyasa2.py | düşük |

Not: Kullanıcının zip'indeki `bist/` ve `kripto/` klasörleri Koordinatör'ün karşılaştırması bitene kadar içe alınmadı. B ve D o kodla çakışabilir; karşılaştırma sonucunu bekliyorum.

## 4. Diğer kollara notlar

- **Koordinatör:** Madde A (`run_all.sh`, `ls -d`) tüm kolları etkiliyor; ABD kolunun temel veri ve takip defteri de bu yüzden kalıcı değil. Birleştirmede önce bunu al.
- **Motor – ABD:** `fundcache/`, `all_syms.json`, `bilanco.json` hiç kaydedilmiyor (madde A). Ayrıca `all_syms.json` kaydedilince kripto kopya eleği onu da okuyacak (öneri D).
- **Tasarım:** Kripto `news.market` dolduğunda Ana sayfadaki "Gündem" kartı kriptoda da çıkacak; arayüzde değişiklik gerekmiyor. KAP bildirimleri gelirse hisse detayındaki "Kaynak: Yahoo Finance / Google News" yazısına KAP eklenmeli (app.js 558. satır civarı).
- **Algoritma:** BIST için `bist_kural.py` rapor değerleriyle (TEST sözlüğü) sabit; kripto kurulum sınaması 2025–2026'da başa baş/eksi (pazar.py `test`). Kripto için kural araştırması değerli olur.

## 5. Bekleyen işler
- Kullanıcı onayı: B–F.
- 22:08 Actions koşusunda `bist_dt.py` ve `bist_kural.py` sonucunu kontrol et.
