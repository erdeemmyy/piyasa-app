# Koordinatör

## Yapılanlar (2026-12-12)
- `kol/koordinator` dalı `main`'den açıldı, `docs/notlar/` kuruldu.
- Başlangıç durumu: `main` = v63 paketi kurulu (APPV 64). Uzak dallar: `main`, `fiyat` (fiyat botu, birleştirilmez).
- Kullanıcının yüklediği v63 zip'i (engine/docs/README) depodaki `main` ile birebir aynı; depoda ek olarak
  üretilmiş veri dosyaları ve sonradan eklenen birkaç dosya var. İçe aktarılacak bir şey yok.
- "tum_kod" zip'i (bist, formasyon, kripto, piyasa-yonu, swing, tv-gostergeler) araştırma kodu.
  bist/ ve piyasa-yonu/ zaten `engine/bist_kod` ve `engine/piyasa_yonu` altında aynı.
  formasyon/formasyon.py, depodakinden yeni (ikili dip + TOBO ekli). swing/, kripto/, tv-gostergeler/,
  formasyon/ betikleri depoda yok. İçe aktarma kullanıcı onayını bekliyor.

## Bekleyen işler
- Kolların dallarını birleştirmek (`kol/*` açıldıkça).
- Mobil test, tek paket çıkarmak.

## Diğer kollara notlar
- `main` günde iki kez bot tarafından güncelleniyor ("Temel veri güncellendi" / "Motor kuruldu").
  Dalınızı birleştirmeden önce `main`'i dalınıza alın.
- `docs/app.js` içindeki APPV ve `docs/sw.js` sürümüne dokunmayın; sürümü paketlerken koordinatör artırır.
- `engine/formasyon.py` kullanıcının kuralıdır, değiştirilmez.

### 2026-12-12: run_all.sh önbellek commit hatası düzeltildi
- Motor BIST/Kripto kolunun bildirdiği hata: son `git add $(ls ...)` satırı klasörleri (`fundcache`, `fundcache_bist`)
  içerikleriyle ve `fundcache:` başlığıyla listelediği için git pathspec hatası veriyor, hiçbir önbellek işlenmiyordu.
- `ls` → `ls -d` yapıldı (`kol/koordinator` dalında). Bu düzeltme bir sonraki paketle canlıya çıkar.

### 2026-12-12: araştırma kodu ve yeni formasyon.py alındı (kullanıcı onayıyla)
- tum_kod zip'i değiştirilmeden `arastirma/` klasörüne kondu (önbellek klasörleri hariç). Pakete girmez.
- `engine/formasyon.py` zip'teki yeni sürümle değiştirildi: eski fonksiyonlar aynı, `plot_rounded`'a isteğe bağlı
  `bilgi` parametresi ve ikili dip (`double_bottoms`), TOBO (`inverse_head_shoulders`), OBO fonksiyonları eklendi.
  `canak.py` ile birlikte sorunsuz içe aktarılıyor.

## Diğer kollara notlar (ek)
- Motor – ABD: yeni ikili dip ve TOBO fonksiyonları motorda henüz hiçbir yerden çağrılmıyor. Uygulamada gösterilmesi
  isteniyorsa `canak.py`/`patterns2.py` bağlantısı sizin işiniz; önce notunuza yazın.
- Algoritma: `arastirma/` klasörü sizin kaynağınız. Sonuçları kol/algoritma dalında bırakın.

### 2026-12-12: kol/portfoy ve kol/tasarim birleştirildi
- kol/portfoy çakışmasız girdi (alerts.yml, uyeler.yml, alerts.py, app.js portföy bölümü).
- kol/tasarim'da `docs/app.js` Ayarlar ekranında iki çakışma çıktı; ikisi birleştirildi:
  Tasarım'ın "Gelişmiş" katlanır bölümü korundu, içine Portföy'ün güncel ntfy metni ve "Gün sonu portföy özeti"
  anahtarı kondu; bind() içinde Portföy'ün `ozet` dinleyicisi ile Tasarım'ın Türkçe izin mesajı birlikte tutuldu.
- Sürüm: APPV 65 / sw.js pf-v65 (Tasarım'dan). Paket çıkarken bir kez daha artırılacak.
- Telefon görünümünde (iPhone 13 boyutu) açılış ve 5 sekmeli menü hatasız; canlı veri bu ortamdan alınamadığı için
  dolu ekranlar denenemedi. Gerçek mobil test kullanıcının telefonunda yapılacak.

## Diğer kollara notlar (ek 2)
- Tasarım: Portföy kolunun eklediği yeni metinlerin (Fiyat alarmları, Kapanan pozisyonlar, Yedek, Gün sonu özeti)
  İngilizce karşılıklarını kontrol edin.

### 2026-12-12: kol/motor-bist-kripto birleştirildi, canlı uçlar Actions'ta sınandı
- Çakışmasız girdi. Geçici bir iş akışıyla `python bist_kaynak.py` GitHub Actions'ta koşturuldu (sonra silindi):
  TradingView evreni 625 hisse, KAP bildirimleri 886 kayıt / 247 hisse: çalışıyor.
  KAP şirket listesi 0 döndü (uç yanıt vermiyor). TradingView 300'ü geçtiği için bu yedek yola düşülmüyor; sorun değil
  ama TradingView de düşerse eski evrene dönülür.
- Motor BIST/Kripto: KAP şirket listesi ucunu (`/tr/api/company/items/...`) ileride gözden geçirin. `utcnow()` uyarısı da var.

### 2026-12-12: v65 main'e birleştirildi; v66 hazırlığı
- Kullanıcı onayıyla kol/koordinator → main (388710c), Piyasa paketsiz çalıştırıldı.
- v66→67: kol/tasarim Güncelleme 3 (6 rozet, sade grafik) de alındı; sürüm APPV 67 / pf-v67.
- v66 için kol/portfoy (otomatik gönderim) ve kol/tasarim (yeni görünüm, yerel yazı tipleri kaldırıldı) kol/koordinator'a alındı.
  İkisi de sürümü 66 yapmıştı; tek sürümde (APPV 66 / pf-v66) uzlaşıldı. sw.js'te Tasarım'ın yazı tipsiz SHELL listesi alındı.
- Bekleyen: kol/profil, Motor ABD, Algoritma. main'e geçiş kullanıcı onayını bekliyor.
- kol/uyelik (kullanıcı yolu onayladı) alındı; sürüm 67'de tutuldu (app.js'te yalnız APPV satırı çakıştı, sw.js'te Tasarım'ın SHELL listesi korundu).
  Kontrol: owner.json'da `onay` yok, yani kayıt olan herkes hemen girer; sahibin telefonu `ownerSK` ya da Yönetici → GitHub
  anahtarı ile kapıyı geçer (Playwright ile denendi). `docs/owner.json` çalışma verisi: birleştirmeden önce hep main alınır, ezilmez.
- kol/algoritma (büyüme-trend piyasa kuralı, yon.py bağlantısı) alındı, çakışma yok. FRED UNRATE'in Actions'tan
  erişilebildiği geçici bir iş akışıyla doğrulandı (946 gözlem, kaynak "FRED"); erişilemezse fred.csv önbelleğine,
  hesap hata verirse eski dip/tepe sinyaline düşüyor.

### 2026-12-12: güncelleme hızlandırıldı
- Yeni `.github/workflows/arayuz.yml`: `main`'de yalnız `docs/` değişince motoru çalıştırmadan 1-2 dakikada yayın yapar.
  Veriyi son başarılı Piyasa çalışmasının `veri` çıktısından (yoksa Pages çıktısından) alır. Actions'ta denendi (17 bin dosya).
- `piyasa.yml`: verinin ayrı `veri` çıktısı olarak saklanması (14 gün); yayından önce `main`'deki en son `docs/` alınır
  (analiz sırasında yayınlanan arayüzü geri almasın); push tetikleyicisi yalnız `main` ile sınırlandı.
- Kollar için: arayüz değişikliği artık ~2 dk'da canlıda. Motor değişikliği yine tam analiz (~1 saat) ister.
- kol/kripto-algoritma (BTC rejim kapısı, coin trend50, haftalık kripto-izle.yml) alındı, çakışma yok.
  kripto-izle.yml push tetikleyicisi `main` ile sınırlandı (kol dallarında çalışıp dala commit atmasın).
  Not: kapı kapalıyken kripto Günlük/Haftalık/Aylık listeleri boş, kurulumlar "Riskli"de görünür (beklenen).
- kol/motor-bist-kripto @ a56de78 (BIST canlı fiyat) alındı: index.html'e bist-canli.js script satırı, sw.js SHELL'e eklendi
  (sürüm 67 yayınlanmadığı için 67'de kaldı). fiyat-bist dalına yazan bot Arayüz/Piyasa'yı tetiklemez (ikisi de yalnız main push).
- kol/uzun-vade (c8d42c4) alındı, çakışma yok; run_all.sh'e uzun_vade.py satırı (~1-2 dk). Sürüm 67'de.

### 2026-12-13: 67 · Pusula yayınlandı
- Kullanıcının "onaylı işler bitince yayınla" talimatıyla kol/koordinator → main. İçerik SURUMLER.md'de.
- Dışarıda kalan (sonraki sürüm): Motor ABD liste sıkılaştırması, opsiyon, profil.

### 2026-12-13: 72 · Kırılım
- kol/uzun-vade 2. tur, kol/motor-abd (sıkılaştırma + fs2), kol/profil (profil.json 10.348 kayıt; main'deki boş profil.json yerine dalınki alındı).
  profil-tohum.yml silindi. Profil notundaki openTrade yaması gerekmedi (69'da profHTML zaten var). Piyasa elle başlatıldı.
- 72 tam analizi app_build.py:46'da NameError ile durdu: c8fd21a'da yorum satırı `a=WS.general(...); mt=...` atamalarını yuttu.
  Düzeltildi (main), Piyasa yeniden başlatıldı. Motor ABD: dalınızda aynı satır hâlâ bozuk, main'i alın.

### 2026-12-13: 73 · Tanıtım
- 72 analizi (2. deneme) başarılı; uzun_tarama.json ve profil.json main'e işlendi (ls -d düzeltmesi çalışıyor).
- kol/profil 0c8fea0 (kripto; profil.json main ile birleştirildi, oz'u dolu olan tercih edildi: 12.063 kayıt / 11.514 açıklama), profil-tohum.yml alınmadı.
- kol/motor-abd 1159819 (rotasyon, abd_liste.py, aylık bant düzeltmesi). "Kademe şartını kaldır" uygulanmadı, kullanıcıda.

## 13 Ara 86–90
- 86 · Başa Baş (motor-abd a683b12 + portföy 9c5e9eb + tasarım 4915e49), 87 · Davet Linki, 88 · Kilit (uyeler.yml 10 dk'da bir, owner.json'ı da commit eder; uygulama ownerSave her yazışta güncel sha'yı okur), 89 · Kilit+, 90 · Kalkan (CSP). Hepsi canlıda doğrulandı.
- piyasa.yml: eski Drive paket kurulum adımı ve `paket` girdisi kaldırıldı (Güvenlik kolu notu).
- Tasarım/Üyelik'e not: app.js'deki tek satır içi `onclick="this.select()"` (yedek yönetici anahtarı) CSP'ye takıldığı için kaldırıldı.
### 2026-12-13: organizasyon dört müdürlüğe bağlandı (kol kapatılmadı)
- Yeni: `README.md` (şema ve kurallar), `mudurluk-motor.md`, `mudurluk-arge.md`, `mudurluk-urun.md`, `mudurluk-portfoy.md`, `KARARLAR.md`.
- Her kol artık yalnız README + kendi müdürlük dosyası + kendi notunu okur; not dosyaları ~60 satıra, eskiler `arsiv/` altına.
- Müdürlük içini lider kol, müdürlükler arasını Direktör çözer. Açık dallar (opsiyon 17, celiski 7, algoritma/arge/kripto-algoritma/app 1'er) ilgili müdürlük dosyasında kayıtlı; hiçbiri silinmedi.
- 102 · Hızlı Açılış: app.js load() önbellek kabulünde `S.appver===APPV` şartı kaldırıldı (çelişki 4). summary.appver yalnız "yeni sürüm var" yeniden yüklemesi için kullanılıyor. Tasarım'a not: load() içindeki bu satıra dokunurken şartı geri getirmeyin.
