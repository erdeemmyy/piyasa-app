# Ürün Müdürlüğü (kullanılabilirlik, tasarım, üyelik)

Lider: **Tasarım**. Bu dosyayı lider günceller (kısa tut).

| Kol | Dal | Alanı |
|---|---|---|
| Tasarım | kol/tasarim | `docs/style.css`, `docs/i18n.js`, `docs/app.js` görünüm/akış, ikonlar |
| Üyelik | kol/uyelik | `docs/app.js` üyelik bölümü (gate, loadMembers, membersHTML, bindOwner), `uyeler.yml` |
| App | kol/app | Beklemede (iş durduruldu, nerede bırakıldığı kendi notunda) |

`docs/app.js` tek dosya ve herkes dokunuyor: her kol yalnız kendi bölüm işaretinin içinde çalışır,
APPV ve `sw.js` sürümüne dokunmaz (Direktör artırır).

## Açık işler (öncelik sırasıyla) · güncelleme 2026-12-13, Tasarım
Kapandı (main'de): çelişki bulguları arayüz kısmı (76), kripto başlığı BTC kuralı + ktrend kartı + 50G rozeti + boş liste
yazısı (77), Şirket sekmesi her hissede (69), fs2 gösterimi (78), günlük ABD listesinde "başa baş" uyarısı, CSP + link süzgeci (90).
1. Tasarım: BIST haberlerinde kaynak "KAP / Google Haberler" + KAP rozeti.
2. Tasarım: Portföy kolunun yeni metinlerinin EN karşılıkları; EN modu anahtar tabanlı değil (13).
3. Tasarım: piyasa geçişinde sayfa yeniden yükleniyor (4); style.css katmanları (10); düşük öncelikliler.
4. Ar-Ge önerileri 2 (faktör kartı) ve 4 (ısı haritası): erdem kararı bekliyor (KARARLAR.md).
5. Opsiyon sayfası için yer: opsiyon verisi onaylanırsa (artık "Daha fazla" yok; Analiz ya da Uzun vade altında).
6. docs/market.js yüklenmiyor; ölü dosya mı, Direktör kararı.
7. Gerçek veriyle mobilde kontrol (katlanır kutular, piyasa yönü kartları, CSP sonrası canlı fiyat rozeti).

## Birleşme bekleyen dallar
- **kol/tasarim**: main (90) birleşik + H1/H2/stop girişe göre % (trade kartı, Plan), takip süre uzatma/başa baş
  (Motor-ABD a683b12 ile birlikte), takip süresi işlem günü. APPV/sw Direktör artırır.
- kol/uyelik: birleştirildi (88–90).
- kol/app: 1 commit (durdurma notu), beklemede.

## Müdürlükler arası
- → **Motor:** EN mod için `type_en` / `why_en` alanları gerekiyor.
- → **Direktör:** UI-only yayınlarda `summary.appver` eski kalabilir; app.js yalnız sunucudaki sürüm daha büyükse yeniden yükler (döngü kapalı).
- → **Portföy:** portföy kartında kullanıcının alışına göre H1/H2/stop yüzdesi (kp() hazır).
- Güvenlik: GitHub anahtarı telefonda localStorage'da; yalnız bu depoya sınırlı ince ayarlı anahtar.
