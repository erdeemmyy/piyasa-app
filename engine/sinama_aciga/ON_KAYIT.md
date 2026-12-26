# Açığa satış sınaması: ön kayıt

25 Aralık 2026, açığa satış verisi indirilmeden ve hiçbir sonuç görülmeden yazıldı. Yalnız sınama; uygulamada bir şey değişmez.

## Sorular
1. Uzun vade puanındaki "açığa satış > %20 ise −2" (uzun_akis.temel_puan) haklı mı?
2. Canlı AL kurulumlarında (kırılımlar) açığa satış miktarı sonucu ayırıyor mu?

## Veri
- FINRA consolidatedShortInterest (15 günde bir, takas günü bazlı). Kaynak gün = takas günü; **kullanılabilir gün = takas günü + 9 işlem günü**, o günün kapanışında bilinir, getiri ertesi günün kapanışından ölçülür.
- Fiyat: dondurulmuş plan verisi (/mnt/project-files/uzun-vade/plan/veri/fiyat.pkl.gz, 18 Aralık 2026'ya kadar), Adj Close.
- Oran = açık pozisyon / SEC'teki hisse sayısı (o gün dosyalanmış en son `shares`, ağırlıklı seyreltilmiş). İkisi de bölünmeye göre düzeltilir.
- **Yaklaşıklık:** uygulama halka açık paya (float) bölüyor, geçmiş float verimiz yok. Toplam hisseye bölmek oranı düşük gösterir. Bu yüzden ikinci ölçü olarak o günkü grubun en yüksek %10'u da koşulur.
- Bilinen gün gün sınırlar: batan ve devralınan şirketlerin çoğu fiyat verisinde yok; bu, yüksek açığa satışın zararını olduğundan küçük gösterir.

## Gruplar ve dönemler
- BİZ: bugünkü ABD listemiz (WL+SCAN). S&P: o günkü S&P 500 üyeleri. Dönemler: verinin başı-2021 ve 2022-2026.

## 1. soru
- Her kullanılabilir günde oranı > %20 olanların ortalama getirisi eksi aynı günkü gerisinin ortalaması; 60, 120 (birincil), 250 işlem günü. En az 5 hisse yoksa o gün atlanır.
- t: gün serisinde Newey-West, gecikme = ufuk/10 (15 günde bir ölçüm).
- Ayrıca sonraki 120 günde > %40 düşme oranı (kapanıştan).
- **Ceza haklı:** 120 günlük fark iki grupta ve iki dönemde de eksi, BİZ'de t ≤ −2. **Haksız:** fark BİZ'de artı ve t ≥ 2. Kalan: **anlaşılamıyor**.
- S&P'de > %20 örneği azsa (gün başına 5'ten az) yalnız en yüksek %10 ölçüsü kullanılır, bu raporda yazılır.

## 2. soru
- Olaylar: canli_havuz üç faz birleşimi (canlı kuralın adayları), hisse-gün bir kez, 2018'den itibaren. Sonuç: 10 gün ve 60 gün getirisi eksi aynı günkü bütün adayların ortalaması; ayrıca R cinsinden (giriş-stop aralığına bölünmüş) ham getiri.
- Kırılım: yüksek oran (üst üçte bir) eksi düşük oran (alt üçte bir), her ay kendi içinde sıralanır. t: ay kümesiyle.
- **Yarar:** iki dönemde aynı yön, |t| ≥ 2 ve hacim sırasıyla ilk 3'e girenlerde de aynı yön. Kalan: yaramaz ya da anlaşılamıyor.

## Kendi adaylarım (ayrı raporlanır, 1. soru düzeniyle 120 gün, 2. soru düzeniyle 10 ve 60 gün)
- A: kapatma süresi (açık pozisyon / 20 günlük ortalama hacim), üst %10.
- B: açık pozisyonun son iki raporda değişimi, en çok artan %10 ve en çok azalan %10.
- C: sıkışma: oran üst %10 **ve** fiyat 50 günlük zirvede.
- D: açık pozisyonu artarken fiyatı 200 günlük ortalamanın altında olan (kötü haber uyarısı); ölçü > %40 düşme oranı.
Dört aday denendiği için eşik |t| ≥ 2,5 ve iki grupta aynı yön.

## Söz
Geçen aday olursa kural değişmez, erdem'e sunulur. Geçmeyen de aynı açıklıkla yazılır.
