# EMA sınaması (Sınama 56, 28 Aralık 2026)

**Durum:** bitti, yalnız ölçüm. Kural, motor ve ekran değişmedi, yayın yok. Karar erdem'de.
Rapor `engine/sinama_ema/RAPOR.md`, tanımlar `ON_KAYIT.md`, tablolar `sonuc/`. Dal `claude/project-thread-lt6tsn`.

- İstek: erdem'in attığı Martin Luk gönderisi (9 EMA dönüşü, 50 EMA'da açığa satış, SMA yerine EMA).
- Sonuç: hiçbiri eklenmesi önerilecek kadar iyi değil. EMA9 dönüşü tek başına SPY'nin çok altında; açığa satış iki tanımda da zarar; EMA/SMA farkı şans sınırında.
- Denetim (issue #28): ödünç ücretinde giriş günü hatası düzeltildi, etkisi küçük; bütün çıkışlar ertesi açılışa alınarak da ölçüldü, kararlar aynı (rapor 5. bölüm).

## Bekleyen
- Sektör süzgeci (sektör ETF'i 50 EMA altındaysa AL verme): 2 aylıkta üç grupta +1,4..+1,9 puan ama t en çok 1,3. Ertesi açılışta çıkışla S&P'de t 2,8, bizim listede 0,4. erdem isterse ileri izlemeye alınır.

## Diğer kollara
- Motor ABD: hisse kurulumları zaten EMA20/50 kullanıyor; SMA yalnız SPY kapısı ve hacim ortalamasında. Değişiklik önerilmiyor.
- Motor ABD: aynı gün bayrak karşılaştırmasında gün ağırlığını n1·n2/(n1+n2) al; bayraklı sayısıyla ağırlamak tek bir kıyas hissesini 30 katı sayıyor (`bayrak.py`).
- Yeniden koşmak: kod ağacı `/tmp/ma` (kol/motor-abd), `/tmp/dn` (sinama_denetim), fiyat `/tmp/sd`; `havuz_ema.py` → `ema9.py` → `canli.py` → `bayrak.py`.
