"""Gece 26 Ara 2026 — hipotez: ABD ekranındaki S&P 500 dip / tepe uyarısı (Dip / tepe modeli kartı) olay bazında sayılınca da bilgi taşıyor mu?

  python algoritma/abd_uyari60.py --denetim    (sinyal sayısı, olay tarihleri, ekrandaki isabet sayılarının yeniden üretimi; GETİRİ yazmaz)
  python algoritma/abd_uyari60.py              (tam çalışma)

ÖN KAYIT (getiri sonucu görülmeden yazıldı)
- Neden: ekranda 'dip sinyali günlerinin %34'ü gerçek dip bölgesinde (rastgele %2), 22 dipten 16'sı yakalandı; 20 günde dip %38, tepe %19 (rastgele %7)'
  yazıyor. Bunlar sinyal GÜNÜ sayımı; BIST'te aynı tür sayının tek olaydan geldiği görüldü (25 Ara). Ayrıca bu uyarının sonraki getirisi hiç yazılmamış.
- Kör olmayan bilgi: ekrandaki sayılar; dt_poz sınaması (eski kural 2001-13 iyi, 2014-26 al-tuttan kötü); --denetim çıktısı (olay sayısı, gün isabeti).
  Olay bazlı isabet ve 60 günlük getiriler görülmedi.
- Sinyal: abd_dt_yeniden.py'nin yürüyen skoru (eğitim dosyaları depoda yok; dağılımı canlı modelin kayıtlı yüzdelikleriyle örtüşüyor), genişleyen %95 eşik,
  500 gün ısınma. Seri ^GSPC. Dönem 2001-2026; yarılar 2001-13 / 2014-26. Getiri t+1 kapanışından t+61 kapanışına.
- OLAY = önceki 60 işlem gününde aynı sinyal yokken gelen ilk sinyal günü. Yöntem ve kod bist_uyari60.py ile aynı.
- Sınanan 4 uyarı: dip bölgesi, tepe bölgesi, 20 günde dip, 20 günde tepe. (60 günlük iki uyarı yalnız bilgi.)
- SORU A (ekrandaki iddia): olayın ilk günü modelin kendi hedefini tutturuyor mu? Ölçü: olay isabeti − tüm günlerin oranı.
  Geçer: tüm dönemde ve iki yarıda artı + kaydırma p Holm (4) < 0,05.
- SORU B (kullanıcıya yararı): sonraki 60 gün getirisi. 'Bilgi taşıyor' için hepsi: (1) olay ortalaması − tüm gün ortalaması üç dönemde de doğru işaretli
  (dip +, tepe −); (2) Holm (4) p < 0,05; (3) gün ortalaması farkı da üç dönemde doğru işaretli; (4) Nasdaq, Dow ve Russell 2000'in üçünde de tüm dönem
  doğru işaretli; (5) tek olay çıkarılınca işaret dönmüyor.
- Şans payı: sinyal dizisinin 60 … n−60 arası bütün dairesel kaymaları, olaylar her kaymada yeniden bulunur, tek yanlı p.
- Karar: geçse bile bu gece motora kural bağlanmaz (uyarı etiketi ağırlığı değiştirmiyor; piyasa ağırlığı büyüme-trend). Geçmezse ekran cümlesi için
  düzeltme önerilir, erdem onayı olmadan ekrana girmez.
- Bilgi (ölçüt değil): benzer düşüş derinliği kıyası; ufuk 20 / 120; olay arası 20; eşik %90 / %97,5; 60 günlük uyarılar; tek olayın gün sayımındaki payı.
- Sonuçtan SONRA eklenen tek şey (bilgi, ölçüt değil): SORU A ilk günü sayar, oysa dip bölgesi sinyali erken gelir; bu yüzden 'aynı olayın herhangi bir
  gününde ya da ilk 60 günde hedef tuttu mu' ve ilk sinyalden sonraki 60 günde en derin kapanış da yazılır.
Motor dosyası değiştirilmez."""
import os, sys
import numpy as np, pandas as pd
BURA = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(BURA); sys.path[:0] = [BURA, ENG]
import veri, bist_uyari60 as BU
SON = BU.SON; BAS, BOLME = pd.Timestamp("2001-01-01"), pd.Timestamp("2014-01-01")
DONEM = {"tümü": (BAS, None), "2001-13": (BAS, BOLME), "2014-26": (BOLME, None)}; BU.DONEM = DONEM
ANA = ("dip", "tepe", "dip20", "tepe20"); HEPSI = ANA + ("dip60", "tepe60"); YON = {h: 1 if h.startswith("dip") else -1 for h in HEPSI}
AD = {"dip": "dip bölgesi", "tepe": "tepe bölgesi", "dip20": "20 günde dip", "tepe20": "20 günde tepe", "dip60": "60 günde dip", "tepe60": "60 günde tepe"}


def sinyal(p, q=0.95):
    th = p.expanding().quantile(q).shift(1); th[p.expanding().count() <= 500] = np.nan
    return (p >= th).fillna(False).values.astype(bool)


def etiketler(c):
    """Modelin hedefleri (gelecek bilgisi; yalnız isabet ölçmek için). Kesinleşmemiş günler NaN."""
    sys.path.insert(0, os.path.join(ENG, "piyasa_yonu", "dip_tepe"))
    from etiket import etiketle
    from onceden import onceden_etiket
    E = etiketle(c, 0.10, 10, 0.04); L = pd.DataFrame(dict(dip=E.dip, tepe=E.tepe))
    for H in (20, 60): x, _ = onceden_etiket(c, 0.10, H); L[f"dip{H}"], L[f"tepe{H}"] = x[f"dip{H}"], x[f"tepe{H}"]
    return L, [(g, t) for g, t, _, _ in E.attrs["donumler"]]


def don(idx, a, b): return np.asarray((idx >= a) & ((idx < b) if b is not None else True))


def isabet(idx, y, s, a, b):
    m = don(idx, a, b) & ~np.isnan(y); e = BU.olaylar(s); e = e[m[e]]; return y[m].mean(), int(y[e].sum()), len(e), y[s & m].mean(), int((s & m).sum())


def isabet_p(idx, y, s):
    ii = np.flatnonzero(don(idx, BAS, None) & ~np.isnan(y)); S, Y = s[ii], y[ii]; ist = lambda q: Y[BU.olaylar(q)].mean()
    x = ist(S); z = np.array([ist(np.roll(S, k)) for k in range(60, len(ii) - 60)]); return (1 + (z >= x - 1e-12).sum()) / (len(z) + 1)


def holm(P):
    o = sorted(P, key=P.get); out = {}; t = 0
    for i, k in enumerate(o): t = max(t, min(1, (len(o) - i) * P[k])); out[k] = round(t, 4)
    return out


def main():
    P = pd.read_csv(os.path.join(SON, "abd_dt_oos.csv"), index_col=0, parse_dates=True); G = veri.abd()["endeks"].Close; G = G[G.index >= "1990-01-01"]
    L, donum = etiketler(G); c0 = G.reindex(P.index); assert c0.notna().all(); L = L.reindex(P.index); idx = P.index; c = c0.values
    S = {h: sinyal(P[h]) for h in HEPSI}; pd.set_option("display.width", 250)
    if "--denetim" in sys.argv:
        for h in HEPSI:
            ev = BU.olaylar(S[h]); m = L[h].notna().values; print(f"{h:7s} gün {S[h].sum()} olay {len(ev)} | gün isabeti {100*L[h].values[S[h] & m].mean():.1f} tüm {100*L[h].values[m].mean():.1f}", [str(idx[i].date()) for i in ev])
        s = pd.Series(S["dip"], idx); D = [g for g, t in donum if t == -1 and g >= idx[500]]
        print("dip dönümü", len(D), "yakalanan (±10 gün, %4 içinde sinyal)", sum(bool((s & (L.dip == 1)).iloc[max(0, idx.get_loc(g) - 10):idx.get_loc(g) + 11].any()) for g in D)); return
    X = veri._yf(["^IXIC", "^DJI", "^RUT"], "1990-01-01"); ser = {"S&P 500": c, **{n: X[t].Close.reindex(idx).ffill().values for n, t in (("Nasdaq", "^IXIC"), ("Dow", "^DJI"), ("Russell 2000", "^RUT"))}}
    A, PA = [], {}
    for h in HEPSI:
        y = L[h].values
        for d, (a, b) in DONEM.items(): t, k, n, g, gn = isabet(idx, y, S[h], a, b); A.append(dict(uyari=h, donem=d, tum=100 * t, olay_isabet=k, olay_n=n, olay_oran=100 * k / n if n else np.nan, gun_oran=100 * g, gun_n=gn))
        PA[h] = isabet_p(idx, y, S[h])
    A = pd.DataFrame(A).round(1); A.to_csv(os.path.join(SON, "abd_uyari60_isabet.csv"), index=False); print("SORU A\n" + A.to_string(index=False)); print("p", {k: round(v, 4) for k, v in PA.items()}, "Holm", holm({k: PA[k] for k in ANA}))
    sat = []; ek = lambda h, seri, durum, T: [sat.append(dict(uyari=h, seri=seri, durum=durum, donem=d, **r)) for d, r in T.items()]
    for h in HEPSI:
        for e, v in ser.items(): ek(h, e, "ana" if e == "S&P 500" else "başka endeks", BU.olc(idx, v, S[h]))
        for et, kw in (("ufuk 20", dict(h=20)), ("ufuk 120", dict(h=120)), ("olay arası 20", dict(ara=20))): ek(h, "S&P 500", et, BU.olc(idx, c, S[h], **kw))
        for q in (.90, .975): ek(h, "S&P 500", f"eşik %{100*q:g}", BU.olc(idx, c, sinyal(P[h], q)))
    T = pd.DataFrame(sat).round(2); T.to_csv(os.path.join(SON, "abd_uyari60_ozet.csv"), index=False); print("SORU B\n" + T.to_string(index=False))
    PB, olay = {}, []; y = BU.ileri(c, 60); m = BU.gecerli(idx, y, 60, BAS, None); t = y[m].mean()
    for h in HEPSI:
        s = S[h]; PB[h], sd = BU.kaydirma(idx, c, s, YON[h], a=BAS); ev = BU.olaylar(s); v = y[ev[m[ev]]]; cik = [np.delete(v, i).mean() - t for i in range(len(v))]
        print(f"{h:7s} p {PB[h]:.4f} sapma {sd:.2f} | tek olay çıkınca fark {min(cik):.2f} … {max(cik):.2f} | derinlik kıyası", {d: (round(a, 2), n) for d, (a, n) in BU.derinlik(idx, c, s).items()})
        olay += [dict(uyari=h, tarih=str(idx[i].date()), getiri60=round(y[i], 1), isabet=L[h].values[i]) for i in ev]
        g = np.flatnonzero(s & don(idx, BAS, None) & L[h].notna().values); k = pd.Series(L[h].values[g]).groupby([str(idx[ev[i]].date()) for i in np.searchsorted(ev, g, side="right") - 1]).agg(["size", "sum"])
        u = k["sum"].idxmax(); print(f"        isabetli gün {int(k['sum'].sum())}/{len(g)}; en etkili olay {u}: {int(k['sum'][u])}/{k['size'][u]}; onsuz %{100*(k['sum'].sum()-k['sum'][u])/(len(g)-k['size'][u]):.1f}")
        E = ev[(ev >= np.searchsorted(idx, BAS)) & (ev + 61 < len(c))]; der = np.array([100 * (c[i:i + 61].min() / c[i] - 1) for i in E]); gun = np.array([c[i:i + 61].argmin() for i in E])
        r = np.array([100 * (c[i:i + 61].min() / c[i] - 1) for i in np.flatnonzero(m)]); her = [np.nansum(L[h].values[i:i + 61] * s[i:i + 61]) > 0 for i in E]
        print(f"        (sonradan) ilk 60 günde en az bir isabetli sinyal günü {sum(her)}/{len(E)}, 2014+ {sum(x for x, i in zip(her, E) if idx[i] >= BOLME)}/{sum(idx[E] >= BOLME)} | ilk sinyalden 60 gün içindeki en derin kapanış medyan %{np.median(der):.1f}, en kötü %{der.min():.1f}, medyan {np.median(gun):.0f}. gün (tüm günler medyan %{np.median(r):.1f})")
    print("Holm B:", holm({k: PB[k] for k in ANA})); O = pd.DataFrame(olay); O.to_csv(os.path.join(SON, "abd_uyari60_olay.csv"), index=False); print(O.to_string(index=False))


if __name__ == "__main__":
    main()
