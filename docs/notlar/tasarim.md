# Kol: Kullanılabilirlik ve tasarım (kol/tasarim)

## Durum (2026-12-12)
İnceleme yapıldı, **sorun listesi + öneriler kullanıcı onayı bekliyor**. Henüz koda dokunulmadı.
İnceleme yöntemi: docs/ kodu okundu; canlı veri bu ortamdan indirilemediği için gerçek şemaya uygun sahte
summary.json ile uygulama iPhone 13 ekranında (390×844) açılıp ekran görüntüleri alındı.

## Sorun listesi ve öneriler
Öncelik: Y = yüksek, O = orta, D = düşük

### Akış ve sekmeler
1. (Y) Özet sayfası çok uzun: piyasa seçici, endeks yönü, piyasa yönü/dip-tepe/yön2/momentum kartları, 4 haber, 6 makro, 9 kurulum, riskli liste, not. Gerçek veriyle 4–6 ekran boyu kaydırma.
   Öneri: Özet = "bugün ne yapmalıyım" ekranı. Sıra: endeks yönü → portföyümde aksiyon gerekenler → en iyi 3 kurulum → 3 haber. Makro ve yön kartları tek satırlık katlanır kutulara.
2. (Y) "En iyi long kurulumlar" pencere etiketi taşımıyor (günlük/haftalık/aylık ayırt edilemiyor), puana göre sıralı değil, aynı hisse birden çok kez çıkabiliyor.
   Öneri: tek liste, puana göre sırala, hisse başına bir satır, satırda GÜNLÜK/HAFTALIK/AYLIK rozeti.
3. (O) Alt menüde 6 sekme + üstte 4'lü piyasa seçici + İşlemler'de 4 alt sekme + 3–4'lü Long/Short/ETF/Takip = 4 kat gezinme.
   Öneri: alt menüyü 5'e indir (Özet · İşlemler · Uzun vade · Portföy · Daha fazla[Analiz, Haberler, Ayarlar]) ya da Haberler'i Özet'e bağla.
4. (O) Piyasa değiştirme (ABD/Kripto/BIST/Genel) sayfayı baştan yüklüyor; her geçişte beyaz/boş an.
5. (D) "Analiz" sekmesi (çizim) ile hisse sayfasındaki "Analiz sayfasında aç" adlandırması belirsiz. Öneri: sekme adı "Çizim".

### Okunabilirlik
6. (Y) İşlem satırında en önemli talimat ("Giriş bölgesinde… Stop…") dar sütunda 2 satıra kesiliyor ("Giriş…"). Kullanıcı ne yapacağını satırda okuyamıyor.
   Öneri: aksiyon + kısa talimat satırın tam genişliğinde; teknik tür (Bayrak kırılımı vb.) küçük etiket.
7. (O) Küçük yazılar: alt menü 10px, etiketler 9,5px, alt başlıklar 10,5–11,5px. Öneri: en az 11px, alt menü 11–12px.
8. (O) Sayfa yakınlaştırma kapalı (user-scalable=no). Erişilebilirlik sorunu; öneri: açmak (grafik kendi yakınlaştırmasını korur).
9. (D) Her listenin altında uzun açıklama notu tekrarlanıyor. Öneri: "?" ile açılan tek bir açıklama.

### Tema
10. (O) style.css'te üst üste eklenmiş düzeltme katmanları var (ör. alt menü yazı boyutu iki kez tanımlı, renkler hem gold hem mor). Görünüm tutarlı ama bakım zor. Öneri: tek değişken setinde toplamak (görünüm değişmeden).
11. (D) Açık temada arama kutusu bej, kartlar beyaz: ton uyumsuz.
12. (D) Ayarlar'da tema butonlarından "Sistem" diğerleriyle aynı biçimde değil.

### TR / EN
13. (Y) İngilizce mod, ekrana basılan Türkçe metni sözlükle parça parça değiştiriyor. Sonuç karışık: haber başlıkları, sektör ("Teknoloji"), formasyon adları ("Çapalı VWAP geri çekilme", "Destekten dönüş"), "20Y Tahvil" Türkçe kalıyor; "ve→and", "var→yes" gibi kelime değişimleri cümleleri bozabiliyor.
    Öneri: kısa vadede eksik terimleri sözlüğe ekle; orta vadede arayüz metinlerini anahtar tabanlı (t('key')) yap. Motor metinleri (formasyon/haber) için motor kollarından EN alan iste.
14. (D) Türkçe modda ayarlarda "İzin: denied" gibi İngilizce ham değer görünüyor.

### Ayarlar
15. (O) Ayarlar'da tema/dil gibi gündelik seçeneklerle GitHub anahtarı, ntfy, "Analizi başlat" gibi geliştirici işleri aynı sayfada. Öneri: "Gelişmiş" katlanır bölümü.

## Bekleyen işler
- Kullanıcı onayı: hangi maddeler uygulanacak.

## Diğer kollara notlar
- Motor kolları: formasyon/kurulum türü ve "why" metinleri için İngilizce karşılık alanı (ör. type_en, why_en) gelirse EN mod düzgün olur. app_build.py'ye dokunmadım.
- Koordinatör: docs/market.js index.html'de yüklenmiyor; ölü dosya gibi görünüyor, sahibi teyit etsin.
