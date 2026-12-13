> **ORGANİZASYON DEĞİŞTİ (2026-12-13, Direktör):** `kol/koordinator` dalındaki `docs/notlar/README.md` ve `docs/notlar/mudurluk-urun.md` dosyalarını oku (main'e girene kadar `git show origin/kol/koordinator:docs/notlar/README.md`). Bundan sonra yalnız README, kendi müdürlük dosyan ve bu notu oku. Bu notu ~60 satıra indir, eski kısımları `docs/notlar/arsiv/uyelik.md` dosyasına taşı ve bu kutuyu sil.

# Üyelik kolu (kol/uyelik)

## Ne yaptım
- Uygulamada zaten kurulu olan üyelik sistemi kapalıydı: `gate()` ilk satırda `return` ile kapatılmıştı, Ayarlar'da Üyeler bölümü gösterilmiyordu, `loadMembers()` hiç çağrılmıyordu. Hepsini açtım.
- Onay ve kaldırma eklendi (yalnız `docs/app.js`):
  - `docs/owner.json` yeni alanlar: `onay` (yeni üyeler onay beklesin), `ok` (onaylı), `ban` (kaldırılan). Listelerde e-posta değil, `SHA-256(topic + ':' + e-posta)` karmasının ilk 16 hanesi tutulur; repoya isim/e-posta yazılmaz.
  - Üye kayıt olunca onay açıksa "Onay bekleniyor" ekranı görür; kaldırılan üye "Erişimin kapatıldı" ekranını görür. Her açılışta owner.json yeniden okunur (raw önbelleği ~5 dk).
  - Üyeler günde bir kez şifreli "açılış" kaydı yollar, böylece listede son kullanım ve açılış sayısı görünür.
  - Ayarlar → Üyeler: durum etiketi, Onayla / Kaldır / Geri aç düğmeleri, "Yeni üyeler onayımı beklesin" anahtarı (açılınca mevcut üyeler otomatik onaylanır). Kaydetme GitHub anahtarıyla owner.json'a doğrudan main'e yazar (eski "Üyelik ekranı zorunlu" anahtarı gibi).
  - Üye olmayan sahipsiz cihazda Ayarlar'da kendi üyeliği ve "Çıkış yap" görünür.
- APPV 66, sw.js `pf-v66`.

## Sınırlar (kullanıcıya söylendi)
- Repo ve site herkese açık; kilit tarayıcıda. Bilgili biri localStorage ile atlatabilir, veriler (docs/*.json) zaten açık. Gerçek kilit için repo gizli + Cloudflare Pages/Access gerekir.
- Üye listesini okumak için yönetici yedek anahtarı (ownerSK) gerekir; 8 Aralık'ta oluşturulan anahtar hangi telefondaysa orada. Yoksa "Yeni anahtar oluştur" ile baştan başlanır, eski 1 kayıt okunamaz.

## Bekleyenler
- Kullanıcının yol seçimi (var olanı aç / onaylı / Cloudflare) kartta bekliyor; dal onaylı yolu uyguluyor.

## Diğer kollara notlar
- Koordinatör: `docs/app.js` üyelik bölümüne (gate, loadMembers, membersHTML, bindOwner) ve `setHTML` sonuna (Veriyi yenile düğmesinin hemen üstü) dokundum; `bindPF();bindOwner();` satırına bir çağrı ekledim. kol/portfoy ve kol/tasarim da APPV 66; birleştirirken tek numaraya çekin.
- Paket (piyasa.yml untar) `docs/owner.json`'ı ezmemeli; bu dosya artık çalışma verisi (onay listesi). Pakete koymayın.

## 2026-12-13 düzeltme (APPV 68)
- Telefonda GitHub anahtarı (ghtok) kayıtlıysa üyelik ekranı artık açılışta onu sessizce dener ve sahibi otomatik yönetici sayar; sahibi kendi uygulamasının dışında kalmaz.

## 2026-12-13 tek telefon (APPV 70)
- Her cihaz rastgele bir kimlik (`did`, localStorage) üretir; kayıt/giriş/günlük açılış kayıtlarında şifreli gider.
- owner.json yeni alanlar: `tekCihaz` (açık/kapalı), `cihaz` {e-posta karması: cihaz karması}. Yalnız karma tutulur.
- Ayarlar → Üyeler → "Her üyelik tek telefonda": açılınca onay da açılır, mevcut üyeler onaylanır ve son telefonlarına bağlanır. Cihazı henüz bilinmeyen üyeler, yönetici listeyi bir sonraki açışında otomatik bağlanır.
- Başka telefondan aynı e-postayla girilirse o telefon "Bu üyelik başka telefonda" ekranında kalır; yöneticide "Başka telefondan giriş" + "Yeni telefona taşı".
- Sınır: iPhone'da Safari ve ana ekran uygulaması ayrı cihaz sayılır; uygulamayı silmek/veri temizlemek yeni cihaz demektir. Bilgili biri cihaz kimliğini kopyalayarak atlatabilir (site herkese açık).

## 2026-12-13 davet kodu (APPV 71)
- owner.json yeni alanlar: `davet` (açık/kapalı), `kodlar` [kod karması], `kullanilan` {kod karması: e-posta karması}. Kodun kendisi repoya yazılmaz, yalnız `mHash('kod:'+KOD)`.
- Ayarlar → Üyeler: "Kayıt için davet kodu gerekli" anahtarı, "Davet kodu üret" (XXX-XXX, paylaş düğmesi). Üretilen kodların açık hali yalnız yöneticinin telefonunda (localStorage `kodlarim`).
- Kayıt formunda kod alanı; geçersiz ya da başkasının kullandığı kod reddedilir. Geçerli kodu olan, onay açık olsa da beklemeden girer.
- Kodu kimin kullandığı yönetici listeyi açınca owner.json'a yazılır (üyeler repoya yazamaz). Bu arada ikinci kişi aynı kodu kullanırsa, işaretlemeden sonra "Davet kodu başkasına ait" ekranına düşer.

## 2026-12-13 davet linki (APPV 87)
- "Davet linki oluştur" kod üretir; "Linki paylaş" telefonun paylaş menüsünü açar (yoksa panoya kopyalar). Link, uygulamanın o an açıldığı adresten üretilir (`davetLink`, `?davet=KOD`); alan adı değişse de çalışır.
- Linkle açılışta kod `davetKod` olarak saklanır, adres çubuğundan silinir, kayıt ekranı kod dolu açılır. Kod zorunluluğu kapalıysa link yalnız kayıt ekranını açar ve kodu not olarak gösterir.
- iPhone: linke Safari'den dokunulur; ana ekran uygulaması ayrı depolama kullandığı için orada kod yeniden istenebilir (ekranda not var).

## 2026-12-13 kilit (APPV 88 'Kilit')
- Davet zorunluluğu artık varsayılan açık (`owner.json` içinde `davet:false` yoksa açık).
- Kodlar 7 gün geçerli (`kodSon`), tek kullanımlık. Kayıt olan telefon ntfy konusuna yalnız karmalardan oluşan bir bildirim yollar ({t:'kod',k,h}); `engine/members.py` bunu okuyup kodu `kullanilan`'a yazar. `uyeler.yml` artık 10 dakikada bir çalışıyor ve owner.json'ı da commit ediyor.
- `uyeler` listesi (e-posta karmaları): yönetici Ayarlar → Üyeler'i ilk açtığında oluşur. Liste oluşunca "Giriş yap" yalnız bilinen üyeye çalışır; listede olmayan, kodu da olmayan cihaz "Davet gerekli" ekranında kalır. Liste oluşmadan kimse kilitlenmez (Pusula kilitlenmesi tekrarlanmasın diye).
- Portföy koluna not: `engine/members.py` ve `.github/workflows/uyeler.yml` dosyalarına dokundum (davet kodu işleme, cron 10 dk, owner.json commit). Alarm tarafına dokunulmadı.
- Sınır: site ve docs/*.json veri dosyaları herkese açık adreste. Kilit uygulama ekranını kapatır; teknik biri ham veriye yine ulaşabilir.

## 2026-12-13 güvenlik düzeltmeleri (APPV 89, Güvenlik kolu bulgu 3 ve 4)
- Davet kodu 16 karakter (XXXX-XXXX-XXXX-XXXX, ~3·10^23 olasılık, rastgelelik sapmasız). Link kullanıldığı için uzunluk kullanıcıyı yormaz.
- Kod harcama artık kanıt istiyor: kayıt olan telefon kodun kendisini yollar, `engine/members.py` karmasını owner.json'daki listeyle karşılaştırır. owner.json'dan kopyalanan karmayla sahte bildirim kod harcayamaz. Yöneticinin telefonu artık (sahtelenebilen) üye kayıtlarından kod işaretlemiyor.
- Telefon bağlama yalnız tek telefonu görülmüş üyede kendiliğinden; birden çok telefon görülmüşse yönetici "Son telefona bağla" ile karar verir (sahte kayıtla başkasının üyeliğini ele geçirme kapandı).
- Süresi dolmuş, kullanılmamış kodlar hem yeni kod üretilirken hem members.py'de listeden düşer.
- Gizli tuz önerisini uygulamadım: üyenin telefonu kodu doğrulamak için tuzu bilmek zorunda, statik sitede tuz gizli kalamaz; uzun kod aynı korumayı sağlıyor.

## 2026-12-13 kod açık yazılmıyor (APPV 90, Güvenlik kolu bulgu 3 kalan not)
- Kod üretilirken owner.json'a `kodKanit[kh] = H('kk:'+H('kanit:'+KOD))` da yazılır. Kayıt bildirimi kodun kendisi yerine `p = H('kanit:'+KOD)` yollar; members.py `H('kk:'+p)` ile doğrular. Kanalı izleyen biri p'yi görse de kodu çıkaramaz, kayıt olamaz; p'yi tekrar yollaması da işe yaramaz (ilk gelen kazanır).
- kodKanit'i olmayan (v89'da üretilmiş) kodlar için eski açık kod biçimi hâlâ kabul edilir; kodKanit'i olan kod için açık kod bildirimi yok sayılır.

## 2026-12-13 davet düzeni (APPV 96)
- Davet linki 10 dakika geçerli (`kodSon`). Süre, bildirimin gönderildiği ana göre ölçülür: 9. dakikada kaydolan, members.py geç çalışsa da kodu alır. Üyenin telefonu da kendi kayıt anına göre bakar (mSt/kodOk'a `ts`).
- Süresi dolmuş, kullanılmamış kodlar 1 saat payla owner.json'dan düşer (uygulama ve members.py).
- Ayarlar → Üyeler: "Davet linki oluştur" düğmesi kalır; linkler kapalı duran "Davet linkleri" bölümünde (aktif · kullanıldı sayısı). Aktifte kalan dakika ve Paylaş, kullanılanlarda kimin kullandığı. Süresi dolan kullanılmamışlar yerel listeden de silinir.
