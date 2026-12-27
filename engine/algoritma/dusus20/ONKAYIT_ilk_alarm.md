# Ön kayıt · İlk alarmda 20 seans risk azaltımı (#21)

Yazıldı 27 Ara 2026, sonuç hesaplanmadan. Bu dosyadaki tanımlar sonuç görüldükten sonra değiştirilmez; değişirse yeni ön kayıt yazılır ve eski sonuç da raporlanır.
Araştırma kodu; canlıya bağlanmaz. Canlı "Dinamik VIX" göstergesi (yalnız bilgi) bu deneyden etkilenmez.

## Soru
20 seanslık sabit karar takvimi, alarmların çoğunu kümenin ilk %5 ihlalinden sonra yakalıyor (011fff15: zamanında 6-8 olay → takvimde 1-2).
Günlük izleyip alarmın ilk gününde riski 20 seanslığına azaltmak, takvime bağlı kuraldan ve al-tut'tan hem daha yüksek son bakiye hem daha sığ en büyük düşüş verir mi?

## Veri ve dönem
- Veri: 87303024 `engine/piyasa_yonu/data/yahoo.csv` (temettü düzeltmeli SPY, ^VIX, ^VIX3M, HYG, IEF, 9 sektör ETF'si).
- Sınama: 2016-01-04 … 2025-12-31, 2.514 seans. 20 başlangıç: j = 0…19 (Z.iloc[j:]), her biri ayrı defter.
- Ek veri, ek dönem ya da ek aday eklenmez.

## Olasılık ve bayrak (değişmez)
- Hedef: min kapanış (t+2…t+21) ≤ 0,95 · kapanış(t+1).
- Model: lojistik, uzun eğitim 2008-05-08'den; her takvim yılı başında yeniden kurulur; eğitimde yalnız t+21 < sınama yılının ilk günü olan satırlar. Ölçekleme eğitim ortalaması/standart sapması.
- Birincil aday: VIX (yalnız log VIX). İkincil (yalnız raporlanır, geçme iddiası yok): RV20, VIX+vade.
- Eşik yöntemi: **R** (yeniden puanlanmış): t günü bayrağı = p_t ≥ önceki 252 seansın o yılın modeliyle yeniden puanlanmış olasılıklarının %80'lik dilimi. Gerekçe: A (arşiv) eşiği yıl sınırında iki modelin tahminlerini karıştırıyor (c92b2c1f: VIX 30 gün fark). A yalnız duyarlılık olarak raporlanır.

## Kural (birincil)
- Her seans kapanışında karar; işlem bir sonraki kapanışta.
- Pozisyon %100 iken t günü bayrak yanarsa: t+1 kapanışında %50'ye in. Yarım dönem tam **20 seans** sürer (t+1 … t+20 kapanışları arası %50).
- **Süre uzamaz**: yarım dönem içinde yeni bayrak günleri süreyi uzatmaz, yeni emir üretmez.
- **Yeniden giriş**: yarım dönemin son günü (t+20) kapanışında bayrak yanmıyorsa t+21 kapanışında %100'e dön. Bayrak o gün yanıyorsa bu yeni bir ilk alarm sayılır: %50 sürer (emir yok) ve yeni 20 seanslık dönem t+21'de başlar. Bayrak t+20'den sonraki bir günde yanarsa normal ilk alarm.
- Başlangıç günü bayrak yanıyorsa ilk karar o gün verilir (başlangıç %100 kabul edilir, ilk işlem ertesi kapanış).
- Dönem sonu: son gün kapanışta tasfiye (hesap500 ile aynı).

## Maliyet ve muhasebe (hesap500 ile aynı)
500 $ başlangıç, emir başına 1,50 $ + %0,1, pay 6 haneye aşağı yuvarlama, tutar ve ücret kuruşa banker yuvarlaması (Decimal), hedef ağırlık ücret sonrası servete göre, kaldıraç yok, nakde faiz yok, kesirli SPY.

## Karşılaştırma ve geçme ölçütü
- Kıyaslar: (a) SPY al-tut, (b) 20 seanslık takvimli dinamik VIX kuralı (aynı R bayrağı, karar günü bayrak yanıyorsa 20 seans %50).
- **Geçer**: birincil aday (VIX), 20 başlangıcın **en az 15'inde**, hem (a) hem (b) kıyasına karşı **aynı anda** daha yüksek son bakiye (> 0,005 $) **ve** daha sığ en büyük düşüş (> 1e-6 puan). İkisinden birinde 15/20'nin altı → geçmedi.
- Ayrıca raporlanır (geçme ölçütü değil): emir sayısı, piyasadan yarım kalınan gün oranı, yanlış alarm sayısı (yarım dönemde ≤20 olay tanımıyla hiçbir olayın ilk ihlali olmayan dönemler), ≤20 olay tanımıyla ilk ihlalden önce yarıya inilen olay sayısı, A eşiği ile aynı sayılar, 2016-20 / 2021-25 alt dönemleri.
- Olay tanımı: dip günleri sıralanır; önceki olayın son dibinden en çok 20 seans sonra gelen dip aynı olay (≤20). İlk ihlal: kümedeki pozitif günlerin t+2…t+21 içindeki ilk 0,95·kapanış(t+1) altı kapanışlarının en erkeni. Zamanında = işlem günü (t+1) < ilk ihlal.

## Bilinen sınırlar
- 2016-25 önceki 20+ deneyde kullanıldı; bağımsız sınama değil. Başlangıçlar ve günler bağımlı.
- Geçse bile canlıya bağlanması için erdem onayı ve ayrı ileri sınama gerekir.
