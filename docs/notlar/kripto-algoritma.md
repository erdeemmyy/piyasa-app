> **ORGANİZASYON DEĞİŞTİ (2026-12-13, Direktör):** `kol/koordinator` dalındaki `docs/notlar/README.md` ve `docs/notlar/mudurluk-arge.md` dosyalarını oku (main'e girene kadar `git show origin/kol/koordinator:docs/notlar/README.md`). Bundan sonra yalnız README, kendi müdürlük dosyan ve bu notu oku. Bu notu ~60 satıra indir, eski kısımları `docs/notlar/arsiv/kripto-algoritma.md` dosyasına taşı ve bu kutuyu sil.

# Kol: Kripto algoritma araştırması

Dal: `kol/kripto-algoritma`. Motor değiştirilmedi. Ayrıntılı rapor ve kod: `arastirma/kripto_algoritma/RAPOR.md`.

## Ne yaptım (13 Aralık 2026)
- Motorun kripto kurulumlarını (`piyasa2.py` → `trade_engine.setup`, günlük mum) 79 coinde 2018-2026 geçmişinde birebir yeniden üretip sınadım (1.999 işlem, rastgele girişle kıyas).
- Portföy düzeyinde trend, BTC rejimi, kesitsel momentum, göreli güç, oynaklık hedefi kurallarını sınadım.
- Bulgular: bugünkü kurulumlar rastgeleden iyi değil (2025-26 işlem başı -%3,4); puan sonucu öngörmüyor; BTC rejim kapısı kaybı büyük ölçüde siliyor; BTC+ETH için 50 günlük trend kuralı iki dönemde de al-tuttan iyi (2022-26 Sharpe 0,77 vs 0,26, düşüş -%41 vs -%67). Momentum ve göreli güç işe yaramadı.

## Motora bağlananlar (13 Aralık 2026, erdem: "İyi çalışmalar direk entegre edilsin")
- **Yeni dosya `engine/kripto_kural.py`** (bu kolun): `ozet()` BTC/ETH 50 gün trend durumu ve rejim; `kapi()` rejim kapısı; `trend()` tek seri.
- **`engine/piyasa2.py`** (Motor BIST/Kripto kolunun dosyası, Koordinatör izniyle, 10 satır): yön kartından hemen önce, yalnız `PZ=='kripto'`:
  - BTC < SMA50 ise bütün kripto kurulumları `risk=True`, `rk=kripto_kural.NEDEN` → ana listeden çıkar, Riskli sekmesine düşer (arayüz değişikliği gerekmez, "Yüksek risk: …" yazısı görünür).
  - Her kripto satırına `trend50` (+1/-1); `summary.json`a `ktrend` (BTC/ETH TUT/NAKİT, uzaklık %, kural metni, sınama özeti).
  - Canlı sınandı (Yahoo, 13 Ara): rejim KAPALI, 13 kurulum Riskli'ye taşındı, 745 coinin 86'sı trend yukarı, BTC ve ETH NAKİT.
- **İzleme:** `.github/workflows/kripto-izle.yml` her Pazar 06:17 TR `arastirma/kripto_algoritma/izle.py`yi çalıştırır: veriyi yeniler, kurulumları yeniden sınar, son 12/6 ayı ölçer, `sonuclar/izle.md` yazar. Kötüleşme ölçütleri (K1-K3, izle.py başlığında) tutarsa iş kırmızı biter, GitHub e-posta atar → kural düzeltilir. Zamanlanmış çalışma yalnız main'de; dalda dosya push'unda bir kez çalışır.
- İlk izleme (veri 11 Ara): son 12 ayda kapıdan geçen 66 kurulum işlem başı +%2,1 (rastgele -%0,2), kapıda kalan 12 kurulum -%20,0; BTC+ETH trend +%18,7 / düşüş -%20, al-tut -%52 / -%58. Durum İYİ.

## 13 Aralık: BTC'den bağımsız coinler ve ani yükselişler (motor değişmedi)
- 233 coin, 452 bin coin-gün. Kapı kapalıyken BTC korelasyonu düşük / göreli gücü yüksek coinlerdeki kurulumlar da kaybettiriyor (2022-26 işlem başı -%7 ile -%12, 2025-26 -%15 ile -%19). Muafiyet yok.
- Hacimli kırılım (60 gün zirve + hacim ≥3x) ani yükseliş olasılığını 2-3 kat artırıyor ama işlem olarak medyan -%12, ay bazında rastgeleden iyi değil, 2025-26 eksi. Eklenmedi. Ayrıntı RAPOR.md "Ek" bölümü.

## Bekleyen işler
1. **Tasarım:** `summary.ktrend` için kripto ana sayfasında küçük bir kart ("BTC: NAKİT · 50 gün ort. %-27 altında", ETH aynı) ve satırlarda `trend50` rozeti (↑/↓). Veri hazır, arayüz yok. Rejim kapalıyken Kripto "Günlük/Haftalık/Aylık" listeleri boş, kurulumlar "Riskli"de: boş listede "BTC rejimi olumsuz, kurulumlar Riskli sekmesinde" yazısı iyi olur.
2. Alınmadı (sınırda/sınanmadı): 1 saatlik listeyi kaldırma, puan sıralamasını değiştirme, oynaklık boyutu, fonlama oranı.
## Diğer kollara notlar
- **Motor BIST/Kripto:** `engine/piyasa2.py`ye Koordinatör izniyle 10 satırlık kripto bloğu ekledim (yön kartından önce) ve `summ`a `ktrend` alanı; başka yere dokunmadım. `pazar.py` içindeki kripto `test` notu (2025-26 eksi) bu sınamayla uyumlu.
- **Tasarım:** 2 numara onaylanırsa kripto satırlarında küçük bir "Trend ↑/↓" rozeti ve BTC/ETH için "tut / nakitte bekle" satırı gerekir.
- **Algoritma (ABD/BIST):** `engine/algoritma` hasadını kullanmadım (endeks dip/tepe politikası için kurulmuş, kurulum düzeyi değil). Kripto testi `arastirma/kripto_algoritma/` altında ayrı.
- **Koordinatör:** pakete girecekler: `engine/kripto_kural.py` (yeni), `engine/piyasa2.py` (10 satır), `.github/workflows/kripto-izle.yml` (yeni). Yeni pip bağımlılığı yok. `run_all.sh`e dokunmadım.
