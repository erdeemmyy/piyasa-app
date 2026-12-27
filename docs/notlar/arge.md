> **ORGANİZASYON DEĞİŞTİ (2026-12-13, Direktör):** `kol/koordinator` dalındaki `docs/notlar/README.md` ve `docs/notlar/mudurluk-arge.md` dosyalarını oku (main'e girene kadar `git show origin/kol/koordinator:docs/notlar/README.md`). Bundan sonra yalnız README, kendi müdürlük dosyan ve bu notu oku. Bu notu ~60 satıra indir, eski kısımları `docs/notlar/arsiv/arge.md` dosyasına taşı ve bu kutuyu sil.

# Ar-Ge raporu 1: Benzer uygulamalar ne yapıyor, biz neyi almalıyız

Tarih: 13 Aralık 2026 · Hazırlayan: Ar-Ge kolu (kol/arge)

## Kısa sonuç

Uygulamamız sinyal, trade listesi, piyasa yönü, analist hedefi ve Fed takvimi tarafında rakiplerle aynı yerde, hatta önde.
Eksik olan üç şey var: **sinyallerin canlı karnesi**, **"neden bu not?" açıklaması** ve **bilanço tarihi uyarısı**.
Üçü de bedava veriyle ve mevcut yapıyla (gece çalışan motor + statik site) yapılabilir.

## TradingView ve Midas'ta neler kullanılıyor

**TradingView**
- *Teknik derecelendirme göstergesi (ibre):* Her hisse için üç ibre var: Osilatörler, Hareketli ortalamalar ve ikisini birleştiren Özet. Al / Güçlü al / Nötr / Sat gösterir.
  Kullanılanlar: SMA/EMA 10-20-30-50-100-200, Ichimoku, VWMA, Hull MA; RSI 14, Stokastik, CCI, ADX, MACD, Williams %R, UO gibi 11 osilatör. Varsayılan günlük, diğer zaman dilimleri seçilebilir. (Doğruladım: TradingView destek ve blog sayfaları.)
- *Tarayıcı (screener):* Teknik derece bir sütun olarak duruyor ve filtrelenebiliyor. 2026'da mum formasyonuyla filtreleme, yapay zeka tarayıcı ve ısı haritası görünümü eklendiği yazılıyor (ikincil kaynak, resmi notlarla doğrulayamadım).
- *Alarmlar:* Fiyat, gösterge ve çizim alarmları; 2026'da Fibonacci çizim alarmı, değerleme oranı alarmı, seans dışı alarm ve bildirim saati ayarı eklendiği yazılıyor (ikincil kaynak).
- *Yapay zeka:* Tarayıcı eklentisi grafiği yorumluyor, haber ve temel veriyi özetliyor (ikincil kaynak).

**Midas**
- Hisse detayında *fiyat alarmı* ve *analist hedef fiyatları / tavsiyeleri* (Midas'ın kendi duyurusu, 2022).
- *Midas Pro:* derinlik (kademe), takas analizi ve aracı kurum dağılımı (AKD); yapay zekayla özetlendiği söyleniyor (Midas sitesi). Bu veri ücretli, bizim için uygun değil.
- Mayıs 2026'da duyurulanlar: masaüstü platform Atlas, Avrupa borsaları, VİOP, DeFi ve *yapay zeka destekli piyasa rehberi*. Rehberin nasıl çalıştığına dair ayrıntı bulamadım (Forbes TR).
- Grafiklerin TradingView altyapısıyla çizildiği ve "algoritma destekli al/sat uyarıları" olduğu bir kullanıcı yorumunda geçiyor; resmi değil.

**Diğerleri (kısaca)**
- *Seeking Alpha Quant:* her hisseye 5 faktör notu (Değer, Büyüme, Kârlılık, Momentum, Kâr tahmini revizyonu), A+ ile F arası, **kendi sektörüne göre**. Genel not basit ortalama değil, öngörü gücü yüksek ölçütler ağır basıyor.
- *Simply Wall St "kar tanesi":* 5 eksen (Değerleme, Gelecek büyüme, Geçmiş performans, Finansal sağlık, Temettü), her eksende 6 evet/hayır kontrolü. Tek bakışta güçlü/zayıf yanı gösteriyor; al/sat sinyali olarak sunulmuyor.
- *Danelfin:* 1-10 yapay zeka puanı + "bu puanı en çok hangi faktörler etkiledi" açıklaması + puan sınıflarının geçmiş performans tablosu (kendi sınaması, bağımsız denetim yok).
- *Finviz (ücretsiz):* piyasa ısı haritası, tarayıcı, içeriden alım-satım (insider) listesi, haber derleyici.
- *Fintables (BIST):* bilanço ve oran analizi, Radar, alarm, izleme listesi, KAP haberleri.

## Önerilen fikirler (önem sırasıyla)

| # | Fikir | Kim yapıyor | Bizim kullanıcıya faydası | Zorluk |
|---|---|---|---|---|
| 1 | **Canlı sinyal karnesi**: listeye giren her hisse giriş/stop/hedefle kaydedilir; uygulama "son 30/90 gün: %X hedefe ulaştı, %Y stop oldu, ortalama getiri" gösterir. | Danelfin (puan sınıfı performansı), TipRanks/Seeking Alpha (performans sayfaları) | Arkadaşlara paylaşılan bir uygulamada güveni en çok bu artırır. Bugün yalnız geçmiş sınama başarısı var, canlı sonuç yok. | Kolay-orta: motor her gün listeyi bir jsonl dosyasına ekler, ertesi günler fiyatla kapatır. |
| 2 | **"Neden bu not?" faktör kartı**: her hissede 5 harf notu (Değer, Büyüme, Kârlılık, Momentum, Trend/Formasyon), sektöre göre. Ayrıca rozetin yanında "bu sinyali en çok etkileyen 3 şey". | Seeking Alpha Quant, Simply Wall St, TradingView ibresi, Danelfin | 6 rozete sadeleşen tasarımın altını doldurur: kullanıcı "AL" görünce sebebini de görür. | Orta: verinin çoğu zaten var (gelir YoY, marj, F/K, RSI, MACD, trend). Sektöre göre yüzdelik hesap motora eklenir. |
| 3 | **Bilanço tarihi uyarısı**: hisse kartında ve trade listesinde "Bilanço 3 gün içinde" etiketi; isteğe bağlı listeden düşürme. | Finviz, Koyfin, TradingView | Swing işlemde en büyük sürpriz bilanço boşluğu (gap). Stopu boşa çıkarır. | Kolay: ABD için Yahoo takvimi, BIST için KAP finansal rapor bildirimleri (zaten çekiliyor). |
| 4 | **Piyasa ısı haritası**: sektöre göre gruplanmış, günlük değişime göre renkli kareler. | Finviz, TradingView | Piyasanın genel havasını tek ekranda gösterir; Midas/TV hissini en çok veren ekranlardan biri. | Kolay, yalnız arayüz: tüm piyasa dizininde kapanış, günlük % ve sektör zaten var. |
| 5 | **İçeriden alım sinyali (ABD)**: yöneticilerin kendi hissesinden yüklü alımı (SEC Form 4) uzun vade alım bölgelerinde artı puan veya etiket. BIST'te karşılığı KAP pay alım-satım bildirimleri. | Finviz, OpenInsider | Uzun vade listesine bağımsız bir teyit ekler. | Orta: data.sec.gov bedava ve bu ortamdan erişilebiliyor; işe yarayıp yaramadığı önce Algoritma kolunda sınanmalı. |
| 6 | **Kendi taramanı kur**: kullanıcı "RSI<30, F/K<15, haftalık trend yukarı" gibi filtreleri seçer, sonuç telefonda süzülür. | TradingView, Finviz | İleri kullanıcıya oyuncak; hazır listelerden bağımsız arama. | Orta: tamamen telefonda, mevcut JSON üstünde çalışır; motora dokunmaz. |
| 7 | **Günlük piyasa özeti cümlesi**: "Bugün S&P yukarı, enerji öne çıktı, listede 3 yeni AL" gibi 3-4 cümlelik özet. | Midas yapay zeka rehberi, TradingView AI | Uygulamayı açınca ilk saniyede durumu anlatır. | Kolay: kalıp cümlelerle motor üretebilir; yapay zeka API'si gerekmez (gerekirse sonra). |

**Almayalım dediklerim:** Takas/AKD ve kademe (Midas Pro) ücretli lisanslı veri ister; gerçek zamanlı veri de öyle. Sosyal akış/yorum bölümü küçük bir arkadaş grubu için bakım yükü getirir.

## Diğer kollarla çakışma

- Fiyat alarmı ve bildirim saati gibi alarm fikirleri **Portföy** kolunun alanında; yalnız not olarak bırakıyorum (aşağıda).
- 2 numaralı faktör kartı **Tasarım** kolunun 6 rozet işiyle birlikte düşünülmeli.
- 1 ve 5'in kuralları ve sınaması **Algoritma** koluna, motor tarafı **Motor-ABD / Motor-BIST** kollarına düşer.

## Kaynaklar

- TradingView teknik derece ibresi: https://www.tradingview.com/blog/en/meet-new-technicals-tab-gauges-never-looked-pretty-6808 , https://in.tradingview.com/support/solutions/43000475547
- TradingView 2026 güncellemeleri (ikincil): https://chartwisehub.com/tradingview-q3-2026-updates/ , https://chartwisehub.com/tradingview-updates-april-august-2026/
- Midas yeni ürünler (Mayıs 2026): https://www.forbes.com.tr/fintek/midas-islem-yelpazesine-bes-yeni-urun-ekledi
- Midas Pro: https://www.getmidas.com/midas-pro/
- Midas yenilikler duyurusu: https://www.getmidas.com/midastan-haberler-iste-karsinda-midastaki-tum-yeni-ozellikler
- Seeking Alpha Quant: https://help.seekingalpha.com/premium/quant-ratings-and-factor-grades-faq
- Simply Wall St kar tanesi: https://support.simplywall.st/hc/en-us/articles/360001740916-How-does-the-Snowflake-work
- Danelfin: https://danelfin.com/how-it-works
- Finviz ücretsiz plan: https://thesmartinvestor.com/investing/finviz-free-plan-review , https://finviz.com/blog
- Fintables: https://fintables.com

Not: Bazı sayfaları (webrazzi, chartwisehub) bu ortamdan açamadım; o kısımlar arama özetlerine dayanıyor ve "ikincil" diye işaretli.

---

## Yapılanlar
- 2026-12-13: İlk Ar-Ge raporu (yukarıda). Kod değişikliği yok.

## Bekleyen işler
- Kullanıcıya raporun düzenli tekrarlanıp tekrarlanmayacağı soruldu.

## Diğer kollara notlar
- Portföy: TradingView'deki "bildirim saati ayarı" ve "alım bölgesine girince alarm" fikri sizin alanınızda; uygun görürseniz ekleyin.
- Tasarım: faktör kartı (öneri 2) ve ısı haritası (öneri 4) arayüz işi; 6 rozetle birlikte düşünün.
- Algoritma: canlı sinyal karnesi (öneri 1) ve içeriden alım sinyalinin (öneri 5) sınaması sizin alanınız.
- Motor-ABD / Motor-BIST: bilanço tarihi (öneri 3) veri tarafı sizde (ABD Yahoo takvimi, BIST KAP finansal rapor bildirimleri).
- Koordinatör: bu dalda yalnız docs/notlar/arge.md ve README tablosuna bir satır var.

---

## Haftalık tarama · 2026-12-13
- Kayda değer yenilik yok.

## Haftalık tarama · 2026-12-20 (rapor 2)
- TradingView opsiyon çizimleri (18 Ara): opsiyon pozisyonunun kâr/zararı grafikte ısı haritası olarak.
- Opsiyon koluna not: önerilen her opsiyon işlemi için grafikte başabaş / en çok kâr / en çok zarar bölgesi gösterilebilir; yalnız arayüz işi, mevcut zincir verisiyle telefonda hesaplanır.
- Diğerleri (sabitlenebilir taramalar, Pine Tiles) küçük; Midas ve diğerlerinde yeni duyuru yok.

## Haftalık tarama · 2026-12-27
- Kayda değer yenilik yok. Küçük not (tarihi doğrulanamadı, ikincil kaynak): TradingView portföylerine çok para birimli nakit satırı eklenmiş; Portföy kolu için USD/TL nakit takibi fikri olabilir.
