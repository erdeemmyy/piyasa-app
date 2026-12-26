# Organizasyon (2026-12-13'ten itibaren)

Hiçbir kol kapatılmadı. Kollar aynı dallarda, aynı not dosyalarıyla çalışmaya devam eder; yalnız dört müdürlüğe bağlandılar.

```
Direktör (Koordinatör, kol/koordinator) – müdürlükler arası birleştirme, sürüm, main'e geçiş, kullanıcı kararları
├── Motor Müdürlüğü          lider: Motor-ABD     → mudurluk-motor.md
│     motor-abd · motor-bist-kripto · uzun-vade · opsiyon · profil
├── Ar-Ge ve Kalite Müdürlüğü lider: Algoritma    → mudurluk-arge.md
│     algoritma · kripto-algoritma · arge · celiski
├── Ürün Müdürlüğü           lider: Tasarım       → mudurluk-urun.md
│     tasarim · uyelik · app (beklemede)
└── Portföy ve Bildirim Müdürlüğü lider: Portföy  → mudurluk-portfoy.md
      portfoy
```

## Her kol işe başlarken yalnız şunları okur
1. Bu dosya
2. Kendi müdürlük dosyası
3. Kendi not dosyası

Başka kolların not dosyaları okunmaz. Bir şey lazımsa müdürlük dosyasındaki "Müdürlükler arası" satırında yazar.

## Kurallar
- Her kol yalnız kendi dalında (`kol/<ad>`) çalışır. Main'e doğrudan yazılmaz.
- **Müdürlük içi** çakışmayı ve iş sırasını o müdürlüğün **lider kolu** çözer, müdürlük dosyasını da o günceller.
  Dosyayı kısa tutar: yalnız Açık işler, Birleşme bekleyen dallar, Müdürlükler arası notlar.
- **Müdürlükler arası** konular (iki müdürlüğün dosyası, ortak dosyalar, sürüm) Direktör'e gider.
- Ortak dosyalar Direktör'ündür: `engine/app_build.py`, `engine/run_all.sh`, `docs/app.js` (APPV), `docs/sw.js` (pf-vNN),
  `.github/workflows/piyasa.yml`. Bunlara dokunacak kol önce kendi notuna yazar.
- `engine/formasyon.py` kullanıcının kuralıdır, değiştirilmez.
- `docs/owner.json` ve `docs/members.jsonl` çalışma verisidir; pakete konmaz, ezilmez.
- Kullanıcı kararı gereken her şey `KARARLAR.md`'ye bir satır olarak yazılır (soru + kolun önerisi).

## Not dosyası boyutu (kullanımı azaltmak için)
- Kendi not dosyan **en fazla ~60 satır**: Durum (3–5 satır), Bekleyen işler, Diğer kollara notlar.
- Eski "Yapılanlar" ve sınama ayrıntıları `arsiv/<kol>.md` dosyasına taşınır. Bunu her kol bir sonraki oturumunda
  kendi dosyası için yapar (başkasının dosyasına dokunulmaz).
- Sınama tabloları ve uzun sonuçlar not dosyasına değil, kodun yanındaki sonuç dosyasına (`*.json`, `*.csv`) yazılır;
  notta tek satırlık özet ve dosya yolu kalır.

## Sürüm
Her yayında `docs/app.js` içindeki APPV ve `docs/sw.js` önbellek adı (pf-vNN) birlikte artırılır; bunu Direktör yapar.
Yayın kaydı kök dizindeki `SURUMLER.md`'dedir.

Not: `docs/` GitHub Pages'te yayınlandığı için bu notlar sitede açık durur; gizli bilgi yazmayın.
