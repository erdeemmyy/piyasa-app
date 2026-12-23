# Üyelik kolu (kol/uyelik) · Ürün Müdürlüğü

## Durum
- Üyelik açık: kayıt ekranı, Ayarlar → Üyeler (şifreli liste, Onayla/Kaldır), tek telefon, davet zorunlu (varsayılan açık).
- Davet linki tek kişilik, 10 dakika geçerli; kod harcama kanıtla (`kodKanit`) `engine/members.py` + `uyeler.yml` (10 dk) ile yapılır.
- Son iş (2026-12-13): 10 dakikalık link + kapalı "Davet linkleri" bölümü (aktif · kullanılanlar). APPV/sw'ye dokunulmadı, Direktör artırır.

- 2026-12-14: üyelik ekranlarına sade açıklamalar (kayıt/giriş/yönetici kutusu, Üyeler'de "Nasıl çalışır?" + durum anlamları). Geç gelme düzeltmesi: üye olmayan telefonda uygulama hemen "Yükleniyor…" ile örtülür (önce içerik görünüp sonra kayıt ekranı fırlamaz); owner.json yerelde önbelleklenir (`ownerC`); Üye ol/Giriş yap sekmeleri arası geçiş ağı beklemez (`gate(1)`).
- 2026-12-14: davet linkiyle doğrudan giriş: link açılınca yalnız "Ad soyad" + "Gir" (e-posta, telefon, onay kutusu yok). Üye kimliği telefonda üretilen rastgele `id:<hex>` (member.email alanında; karması diğer listelerde aynı yerde). iPhone Safari'de linkle açılınca önce "Ana Ekrana Ekle" yönergesi + kodu kopyala (ana ekran uygulaması ayrı depolama kullanır). Eski e-postalı üyeler "Giriş yap" ile girebilir.
- 2026-12-18: davet paylaşım metni (`davetMetni`) kurulum anlatır: linkle giriş, ana ekrana ekleme (Android/iPhone), kendi ücretsiz Finnhub anahtarını alıp Ayarlar > Canlı fiyat'a ekleme. erdem kendi anahtarının paylaşılmamasını seçti; anahtar hiçbir yere yazılmıyor. Kullanım kılavuzuna (Tasarım alanı) aynı anlatım eklenebilir.
- 2026-12-18: GitHub 401 (anahtar süresi dolmuş/silinmiş) için ownerCheck anlaşılır mesaj veriyor. Direktör/Tasarım alanına küçük dokunuş: Ayarlar > "Analizi başlat" hata mesajı artık koda göre nedeni yazıyor (401/403/404/422).
- 2026-12-19: "Davet kodu geçersiz" hatası: raw.githubusercontent owner.json'ı ~5 dk önbellekliyor, yeni kod hemen görünmüyordu. Kayıtta ve onay bekleyen/davetsiz açılışta `loadOwnerTaze()` GitHub API içerik ucundan güncel dosyayı okuyor (anahtarsız).
- 2026-12-20: ChatGPT PR #14 incelendi, işe yarayan kısımlar kendi kodumla: eski davetten çıkış ("Bu daveti bırak"), kayıt/kod bildirimi ulaşmazsa içeri almama + tekrar denemede aynı kimlik (`davetDeneme`), kod kutusuna tam link yapıştırma, çift dokunma kilidi, "Kopyala" düğmesi; uyeler.yml her denemede main'in son hâli üzerinde yeniden işler, yazamazsa kırmızı biter. Sınama: `node tests/uyelik_davet.cjs` (sahte ağ; 227 öncesi kodda önbellek hatasını yakalıyor).

## owner.json alanları (çalışma verisi, pakete konmaz)
pk, topic, gate, onay, ok[], ban[], tekCihaz, cihaz{e→c}, davet, kodlar[], kodSon{k→zaman}, kodKanit{k→kanıt}, kullanilan{k→e}, uyeler[], kodTs{e→zaman}, kodAd{e→ad, sahibin anahtarıyla şifreli}, goc (1 = kimlik göçü yapıldı).
Hepsi karma (SHA-256(topic:...) ilk 16 hane); isim/e-posta açık yazılmaz.

## 20 Ara gece: "Kayıt iletilemedi"
Neden: ntfy.sh, Origin/Referer başka site olan tarayıcı yayınlarını 403 `{"code":40399,"error":"blocked","origin":"ntlb"}` ile reddediyor (GET okuma açık). 16 Ara'dan beri hiçbir kayıt/açılış ulaşmadı. Engeli aşmaya çalışmıyoruz (Referer gizleme vb. yok).
Çözüm: önceden kayıtlı davet. Link oluşturulurken üye kimliği `id:`+H('uye:'+KOD) belirlenir, karması kullanilan/uyeler/ok'a yazılır; linki 30 dk içinde açan telefon kimliği kendi hesaplar, ağa yazmadan girer. Süre dolunca link yeni telefonda açılmaz, giren üye içeride kalır. Bedeli: kim girdi/açılış kaydı artık gelmiyor; 10 dk içinde iletilen link aynı üyelikle ikinci telefonda açılabilir; tek telefon bağlama bu üyeler için çalışmaz. Eski tür linkler "yeni link iste" der. Test: tests/uyelik_davet.cjs (22).

## Bekleyen işler
- Gerçek gizlilik (veri herkese açık adreste): verileri şifrelemek ya da Cloudflare Access; erdem kararı bekliyor.
- SMS/e-posta doğrulaması: erdem şimdilik istemedi.

## Diğer kollara notlar
- Direktör: `docs/app.js` üyelik bölümüne dokunuyorum (gate, loadMembers, kodListHTML, membersHTML, bindOwner, davet linki okuma). `engine/members.py` ve `uyeler.yml` de bende.
- Portföy: members.py'deki alarm dışı kısım (davet kodu işleme) üyeliğin; alarm tarafına dokunulmadı.
- Sınır: kilit uygulama ekranını kapatır; docs/*.json veriye teknik biri yine ulaşabilir.

Eski ayrıntılar: `docs/notlar/arsiv/uyelik.md`.

## 21 Ara: kimlik göçü (erdem 8 evet, ChatGPT denetim bulgusu)
Eski üye karmaları e-postadan türetilmişti (tahmin doğrulanabiliyordu). engine/uye_goc.py (members.py her 10 dk çağırır, bir kez): telefona bağlı her eski üye → H('id:goc:'+cihaz[eski]); uyeler/ok/ban/kullanilan/cihaz çevrilir, goc=1. Uygulama aynı telefonda yeni kimliği kendisi hesaplar (gate), kimse yeniden kayıt olmaz. Canlı veride 3 eski üyenin 3'ü de telefona bağlı → 0 kişi yeniden girer. Sınır: git geçmişinde eski karmalar duruyor (silmek main geçmişini yeniden yazmayı gerektirir, ayrı karar). Test: tests/uyelik_davet.cjs (28).
