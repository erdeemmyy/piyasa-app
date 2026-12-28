# EMA sınaması (Sınama 56, 28 Aralık 2026)

**Durum:** bitti, yalnız ölçüm. Kural, motor ve ekran değişmedi, yayın yok. Karar erdem'de.
Rapor `engine/sinama_ema/RAPOR.md`, tanımlar `ON_KAYIT.md`, tablolar `sonuc/`. Dal `claude/project-thread-lt6tsn`.

- İstek: erdem'in attığı Martin Luk gönderisi (9 EMA dönüşü, 50 EMA'da açığa satış, SMA yerine EMA).
- Sonuç: hiçbiri eklenmesi önerilecek kadar iyi değil. EMA9 dönüşü tek başına SPY'nin çok altında; açığa satış iki tanımda da zarar; EMA/SMA farkı şans sınırında.
- Denetim (issue #28): ödünç ücretinde giriş günü hatası düzeltildi, etkisi küçük; bütün çıkışlar ertesi açılışa alınarak da ölçüldü, kararlar aynı (rapor 5. bölüm).
- 2. hedefte geleceğe bakma (issue #28): sınama kodunda gerçek hata ama ~233 bin işlem yolunun 14'ünde devreye giriyor, etkisi 0,1 puan (rapor 6. bölüm).

## Bekleyen
- Sektör süzgeci (sektör ETF'i 50 EMA altındaysa AL verme) İZLEMEDE: erdem 28 Aralık "Alınsın". Yalnız ölçüm. `izle_sektor.py` her ayın 6'sında koşar, defter `izle_sektor.json`; karar en erken 28 Haziran 2027, en geç 28 Aralık 2027. Geçse de kurala erdem'e sorulmadan girmez.

## Diğer kollara
- Motor ABD: hisse kurulumları zaten EMA20/50 kullanıyor; SMA yalnız SPY kapısı ve hacim ortalamasında. Değişiklik önerilmiyor.
- Motor ABD: aynı gün bayrak karşılaştırmasında gün ağırlığını n1·n2/(n1+n2) al; bayraklı sayısıyla ağırlamak tek bir kıyas hissesini 30 katı sayıyor (`bayrak.py`).
- Motor ABD: `portfoy_mtm.yol` 2. hedef satırı kapanışı gün içinde biliyor; kapanışta karar veren hali `t2_karar.py` içinde. Aynı satır `engine/ileri_sinama.py` yol() içinde de var.
- Yeniden koşmak: kod ağacı `/tmp/ma` (kol/motor-abd), `/tmp/dn` (sinama_denetim), fiyat `/tmp/sd`; `havuz_ema.py` → `ema9.py` → `canli.py` → `bayrak.py`.
