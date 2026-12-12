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
