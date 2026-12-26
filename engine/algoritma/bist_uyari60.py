"""Gece 25 Ara 2026 — hipotez: BIST ekranındaki tepe / dip uyarısı, sonraki 60 işlem günü için bilgi taşıyor mu?

  python algoritma/bist_uyari60.py --denetim    (yalnız sinyal sayısı ve olay tarihleri; getiri yazmaz)
  python algoritma/bist_uyari60.py              (tam çalışma)

ÖN KAYIT (bu betiğin sonucu görülmeden yazıldı)
- Neden: ekranda 'Sinyal sonrası 60 günde ortalama %6,9 (dip) / −%2,5 (tepe); tüm günler %0,8' yazıyor. Bu, sinyal GÜNLERİNİN ortalamasıdır; aynı
  olayın ardışık günleri ayrı ayrı sayılır. Ayrıca izlemede bist_kod + anahtar kötüleşti; nedenin uyarının kendisi olup olmadığına bakılıyor.
- Önceden bilinenler (kör değil): dt_piyasa.csv gün ortalamaları (dip %7,4, tepe −%2,5) ve 24 Ara gecesinin sonucu (anahtar politikası 2012-18 kötü,
  2019-26 iyi). Olay bazlı sonuç, yarıların 60 günlük değeri ve p değerleri bilinmiyordu.
- Sinyal: tara.bist_taban (düzeltilmiş tam OOS skor, %95 genişleyen eşik, 500 gün ısınma bir kez). Ölçü: XU100 USD, getiri t+1 kapanışından t+61 kapanışına.
- OLAY = önceki 60 işlem gününde aynı sinyal yokken gelen ilk sinyal günü. ANA ölçü: olay ortalaması − aynı dönemin tüm gün ortalaması (puan).
- Dönem 2012-2026; yarılar 2012-18 / 2019-26; 60 günlük sonucu dönem sınırını aşan günler hem olaydan hem tüm günlerden düşer.
- Şans payı: sinyal dizisi dönem içinde dairesel kaydırılır (60 … n−60 arası BÜTÜN kaymalar), olaylar her kaymada yeniden bulunur; tek yanlı p, iki uyarı
  için Holm düzeltmesi.
- 'Bilgi taşıyor' demek için hepsi: (1) ana ölçü tüm dönemde ve iki yarıda doğru işaretli (dip +, tepe −); (2) Holm p < 0,05; (3) gün ortalaması farkı da
  üç dönemde doğru işaretli; (4) XBANK'ta (aynı sinyal, USD) tüm dönem doğru işaretli; (5) tek bir olay çıkarılınca işaret dönmüyor.
- Karar: geçse bile bu gece motora kural bağlanmaz (işlem kuralı 24 Ara'da reddedildi). Geçmezse ekrandaki 60 gün cümlesi için düzeltme önerilir.
- Bilgi (karar ölçütü değil): benzer düşüş derinliği kıyası (252 günlük zirveye uzaklığı ±5 puan içinde, olaya 60 günden uzak günler);
  olay arası 20 gün; ufuk 20 / 120 gün; eşik %90 / %92,5 / %97,5; XU030; eşit ağırlıklı evren (sağkalım yanlılığı var, yalnız zaman farkı okunur).
- Sonuçtan sonra eklenen tek şey: gün ortalamasında tek olayın payını yazan satır (bilgi; karar ölçütü değil).
Motor dosyası değiştirilmez."""
import os, sys
import numpy as np, pandas as pd
BURA = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(BURA); sys.path[:0] = [BURA, ENG]
import veri, tara, bist_tl_faiz as TF
SON = tara.SON; BAS, BOLME = pd.Timestamp("2012-01-01"), pd.Timestamp("2019-01-01")
DONEM = {"tümü": (BAS, None), "2012-18": (BAS, BOLME), "2019-26": (BOLME, None)}; YON = {"dip": 1, "tepe": -1}


def sinyaller(idx, q=0.95):
    if q == 0.95: return dict(zip(("dip", "tepe"), tara.bist_taban(idx)))
    o = pd.read_csv(os.path.join(SON, "bist_oos_tam.csv"), parse_dates=["tarih"]).set_index("tarih"); out = {}
    for ad, k in (("dip", "odip20"), ("tepe", "tepe")):
        p = o[k]; th = p.expanding().quantile(q).shift(1); th[p.expanding().count() <= 500] = np.nan
        out[ad] = (p >= th).reindex(idx).fillna(False).values.astype(bool)
    return out


def olaylar(s, ara=60):
    """Önceki `ara` işlem gününde sinyal yokken gelen ilk sinyal günlerinin sırası."""
    k = np.flatnonzero(s)
    return k[np.r_[True, np.diff(k) > ara]] if len(k) else k


def ileri(c, h):
    y = np.full(len(c), np.nan); y[:-(h + 1)] = c[h + 1:] / c[1:-h] - 1; return 100 * y


def gecerli(idx, y, h, a, b):
    """Dönem içinde başlayan ve sonucu (t+h+1) dönem bitmeden kesinleşen günler."""
    son = np.full(len(idx), np.datetime64("2100-01-01"), dtype="datetime64[ns]"); son[:-(h + 1)] = idx.values[h + 1:]
    m = (idx >= a) & ~np.isnan(y)
    return np.asarray(m & (son < np.datetime64(b)) if b is not None else m)


def olc(idx, c, s, h=60, ara=60):
    y = ileri(c, h); ev = olaylar(s, ara); sat = {}
    for d, (a, b) in DONEM.items():
        m = gecerli(idx, y, h, a, b); e = ev[m[ev]]; g = np.flatnonzero(s & m); t = y[m].mean()
        sat[d] = dict(tum=t, olay_n=len(e), olay=y[e].mean() if len(e) else np.nan, olay_medyan=np.median(y[e]) if len(e) else np.nan,
                      olay_arti=100 * (y[e] > 0).mean() if len(e) else np.nan, tum_arti=100 * (y[m] > 0).mean(), gun_n=len(g),
                      gun=y[g].mean() if len(g) else np.nan, fark=(y[e].mean() if len(e) else np.nan) - t, gun_fark=(y[g].mean() if len(g) else np.nan) - t)
    return sat


def kaydirma(idx, c, s, yon, h=60, ara=60, a=BAS, b=None):
    """Bütün dairesel kaymalarla olay ortalamasının tek yanlı p değeri."""
    y = ileri(c, h); ii = np.flatnonzero((idx >= a) & ((idx < b) if b is not None else True)); S = s[ii]; Y = np.where(gecerli(idx, y, h, a, b), y, np.nan)[ii]
    def ist(q):
        v = Y[olaylar(q, ara)]; v = v[~np.isnan(v)]; return yon * v.mean() if len(v) else np.nan
    x = ist(S); z = np.array([ist(np.roll(S, k)) for k in range(60, len(ii) - 60)]); z = z[~np.isnan(z)]
    return (1 + (z >= x - 1e-12).sum()) / (len(z) + 1), z.std()


def derinlik(idx, c, s, h=60, ara=60, tol=5.0):
    """Olay getirisi − benzer düşüş derinliğindeki günlerin ortalaması (olaya 60 günden uzak)."""
    y = ileri(c, h); dd = 100 * (c / pd.Series(c).rolling(252, min_periods=200).max().values - 1); ev = olaylar(s, ara); out = {}
    for d, (a, b) in DONEM.items():
        m = gecerli(idx, y, h, a, b); f = []
        for e in ev[m[ev]]:
            k = m & (np.abs(dd - dd[e]) <= tol) & (np.abs(np.arange(len(c)) - e) > h)
            if k.sum() >= 20: f.append(y[e] - y[k].mean())
        out[d] = (np.mean(f) if f else np.nan, len(f))
    return out


def main():
    X = veri.bist(); E = X["endeks"].Close; idx = E.index; c = E.values; S = sinyaller(idx)
    if "--denetim" in sys.argv:
        for ad, s in S.items():
            ev = olaylar(s); print(ad, "gün", int(s.sum()), "olay", len(ev), [str(idx[i].date()) for i in ev])
        y = ileri(np.arange(1.0, 201), 60); assert np.isclose(y[0], 100 * (62 / 2 - 1)) and np.isnan(y[-61:]).all() and not np.isnan(y[-62]); print("ileri() tamam"); return
    C = TF.yukle().reindex(idx).ffill(); kur = C.XU100 / E; H = pd.DataFrame({t: d.Close for t, d in X["hisse"].items()}).reindex(idx)
    esit = (1 + H.pct_change(fill_method=None).clip(-.35, .35).mean(axis=1).fillna(0)).cumprod().values
    ser = {"XU100": c, "XBANK": (C.XBANK / kur).values, "XU030": (C.XU030 / kur).values, "eşit ağırlık": esit}
    sat = []; ek = lambda **k: sat.append(k); pd.set_option("display.width", 250)
    for ad, s in S.items():
        for e, v in ser.items():
            for d, r in olc(idx, v, s).items(): ek(uyari=ad, seri=e, durum="ana" if e == "XU100" else "başka endeks", donem=d, **r)
        for et, kw in (("ufuk 20", dict(h=20)), ("ufuk 120", dict(h=120)), ("olay arası 20", dict(ara=20))):
            for d, r in olc(idx, c, s, **kw).items(): ek(uyari=ad, seri="XU100", durum=et, donem=d, **r)
        for q in (.90, .925, .975):
            for d, r in olc(idx, c, sinyaller(idx, q)[ad]).items(): ek(uyari=ad, seri="XU100", durum=f"eşik %{100*q:g}", donem=d, **r)
    T = pd.DataFrame(sat).round(2); T.to_csv(os.path.join(SON, "bist_uyari60_ozet.csv"), index=False); print(T.to_string(index=False))
    P = {}; y = ileri(c, 60); olay = []
    for ad, s in S.items():
        P[ad], sd = kaydirma(idx, c, s, YON[ad]); print(ad, "kaydırma p", round(P[ad], 4), "sapma", round(sd, 2), "| yarılar", [round(kaydirma(idx, c, s, YON[ad], a=a, b=b)[0], 3) for a, b in list(DONEM.values())[1:]])
        ev = olaylar(s); m = gecerli(idx, y, 60, BAS, None); v = y[ev[m[ev]]]; t = y[m].mean(); cik = [np.delete(v, i).mean() - t for i in range(len(v))]
        print("  tek olay çıkarınca fark en düşük / en yüksek", round(min(cik), 2), round(max(cik), 2), "| derinlik kıyası", {d: (round(a, 2), n) for d, (a, n) in derinlik(idx, c, s).items()})
        olay += [dict(uyari=ad, tarih=str(idx[i].date()), getiri60=round(y[i], 1)) for i in ev]
        g = np.flatnonzero(s & m); q = np.searchsorted(ev, g, side="right") - 1       # gün ortalamasında tek olayın payı (sonuçtan sonra eklendi, bilgi)
        t = pd.DataFrame(dict(olay=[str(idx[ev[i]].date()) for i in q], y=y[g])).groupby("olay").y.agg(["size", "mean", "sum"]); u = (YON[ad] * t["sum"]).idxmax()
        print(f"  gün ortalaması {y[g].mean():.2f}; en etkili olay {u} ({t['size'][u]} gün, ort. {t['mean'][u]:.1f}); onsuz {(y[g].sum() - t['sum'][u]) / (len(g) - t['size'][u]):.2f}")
    o = sorted(P, key=P.get); h1 = min(1, 2 * P[o[0]]); print("Holm p:", {o[0]: round(h1, 4), o[1]: round(max(h1, P[o[1]]), 4)})
    O = pd.DataFrame(olay); O.to_csv(os.path.join(SON, "bist_uyari60_olay.csv"), index=False); print(O.to_string(index=False))


if __name__ == "__main__":
    main()
