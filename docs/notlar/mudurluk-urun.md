# Ürün Müdürlüğü (kullanılabilirlik, tasarım, üyelik)

Lider: **Tasarım**. Bu dosyayı lider günceller (kısa tut).

| Kol | Dal | Alanı |
|---|---|---|
| Tasarım | kol/tasarim | `docs/style.css`, `docs/i18n.js`, `docs/app.js` görünüm/akış, ikonlar |
| Üyelik | kol/uyelik | `docs/app.js` üyelik bölümü (gate, loadMembers, membersHTML, bindOwner), `uyeler.yml` |
| App | kol/app | Beklemede (iş durduruldu, nerede bırakıldığı kendi notunda) |

`docs/app.js` tek dosya ve herkes dokunuyor: her kol yalnız kendi bölüm işaretinin içinde çalışır,
APPV ve `sw.js` sürümüne dokunmaz (Direktör artırır).

## Açık işler (öncelik sırasıyla)
1. Çelişki bulguları (Ar-Ge'den): Kripto başlığı ↔ BTC kapısı; Genel ↔ ABD sekmesi yönü; listeden AL / aramadan ALMA; EN sınama kartında sabit metin (~366).
2. Kripto: `summary.ktrend` kartı ("BTC: NAKİT · 50 gün ort. %-27 altında") ve satırlarda `trend50` rozeti; rejim kapalıyken boş listede "kurulumlar Riskli sekmesinde" yazısı (onay: KARARLAR.md).
3. BIST haberlerinde kaynak "KAP / Google Haberler" + KAP rozeti (app.js ~558).
4. `openTrade`'de şirket kartı (profil.md'deki satır) – Profil kolu hazırladı, uygulama burada.
5. `fs2` "makul fiyatlı büyüme" skorunun gösterimi; günlük listeye "deneysel" etiketi (karar bekliyor).
6. Tasarım bekleyenleri: piyasa geçişinde sayfa yeniden yükleniyor (4); EN modu anahtar tabanlı değil (13); style.css katmanları (10); düşük öncelikliler (5, 11, 12).
7. Portföy'ün yeni metinlerinin (Fiyat alarmları, Kapanan pozisyonlar, Yedek, Gün sonu özeti) EN karşılıkları.
8. Ar-Ge önerileri 2 (faktör kartı) ve 4 (ısı haritası), 6 rozetle birlikte.
9. Opsiyon sayfası için "Daha fazla" menüsünde yer (opsiyon verisi onaylanırsa).
10. `docs/market.js` index.html'de yüklenmiyor; ölü dosya mı, karar.
11. Gerçek veriyle mobilde kontrol (katlanır kutular, piyasa yönü kartları).

## Birleşme bekleyen dallar
- kol/uyelik – birleştirildi (88 Kilit, 89 Kilit+, 90 Kalkan ile birlikte).
- **kol/app** – 1 commit (durdurma notu). Dal açık, beklemede.
- kol/tasarim – main ile güncel.

## Müdürlükler arası
- → **Motor:** EN mod için `type_en` / `why_en` alanları gerekiyor.
- → **Direktör:** UI-only yayınlarda `summary.appver` eski kalıyor (yeniden yükleme döngüsü).
- Güvenlik: GitHub anahtarı telefonda localStorage'da; yalnız bu depoya sınırlı ince ayarlı anahtar.
