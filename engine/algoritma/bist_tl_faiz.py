"""Gece 24 Ara 2026 — hipotez: BIST'te nakit TL faizi kazanınca piyasadan çıkma uyarıları al-tutu geçiyor mu?

  python algoritma/bist_tl_faiz.py --denetim    (yalnız veri ve sinyal denetimi; getiri yazmaz)
  python algoritma/bist_tl_faiz.py              (tam çalışma)

ÖN KAYIT (sonuç görülmeden yazıldı)
- Neden: bugüne kadarki BIST sınamalarında nakit = getirisiz dolar. Uygulamada çıkan kişi TL faizi alabilir.
- Faiz: bist_kod/data/fred_IRSTCI01TRM156N.csv (aylık, TCMB gecelik faiz; 2011'de %1,5, 2013'te %3,5 olduğundan borç ALMA tarafıdır, yani piyasada
  alınabilecek repo / mevduat faizinin altındadır). Boş aylar (2023 Şub-Haz ve Eyl-Ara) ve son aydan sonrası önceki değerle doldurulur. Günlük
  getiri = faiz × takvim günü / 365, bileşik. Vergi ana hesapta yok, duyarlılıkta var.
- Çerçeve TL: endeks TL kapanışı, nakit TL faizi. Yıllık getiri ve en büyük düşüş TL. Sharpe = (getiri − TL faizi) üzerinden; faizi düşmeyen Sharpe
  yüksek faiz döneminde her nakit ağırlıklı kuralı iyi gösterir, kullanılmaz.
- Dönem 2012-2026; yarılar 2012-18 / 2019-26. İşlem t+1, getiri t+2, geçişte %0,1 maliyet (tara2.getiri ile aynı).
- ANA kural: bist_kod dip / tepe sinyali (tam OOS 2010+ skor, %95 genişleyen eşik, 500 gün ısınma BİR kez) + anahtar politikası (tepede nakit, dipte tam).
  Taban: aynı sinyal + motor politikası (motor_piyasa). Bilgi: sert, anahtar50.
- İKİNCİL kural: trend ailesi, XU100 TL kapanışı kendi SMA'sının üstündeyse içeride; n = 100, 125, …, 250 × tampon %0 / %2 (14 aday). Aile topluluğu (ağırlık
  ortalaması) ve her yıl başında yalnız geçmişe (2007+) bakan yürüyen seçim (fazla Sharpe).
- Kıyaslar: al-tut; hep nakit; SABİT KARIŞIM (kuralın o dönemdeki ortalama hisse payı her gün sabit): zamanlama ile 'az hisse tutma' ayrılır.
- Şans payı: ağırlık dizisi 2012-26 içinde dairesel kaydırılır (5.000 rastgele kayma, en az 60 gün); tek yanlı p = kaydırılmışların fazla Sharpe'ı ≥ gerçek.
- Başka endeks: XU030 ve XBANK. Ana kuralda XU100 ağırlığı aynen, trend ailesinde kendi fiyatı; parametre değişmez.
- 'Geçti' demek için hepsi: (1) tüm dönem ve iki yarıda fazla Sharpe al-tuttan VE tabandan yüksek; (2) aynı üç dönemde en büyük düşüş ikisinden de küçük ya da
  eşit; (3) tüm dönem ve iki yarıda sabit karışımdan yüksek fazla Sharpe; (4) kaydırma p < 0,05; (5) XU030 ve XBANK'ta tüm dönem fazla Sharpe al-tuttan yüksek.
  Bir tanesi tutmazsa motora bağlanmaz.
- Duyarlılık (karar ölçütü değil): faizden %15 stopaj; faiz +3 / +6 puan; endekse yılda +%3 temettü (XU100 fiyat endeksidir, temettü içermez).
Motor dosyası değiştirilmez."""
import os, sys
import numpy as np, pandas as pd
BURA = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(BURA); sys.path[:0] = [BURA, ENG]
import veri, tara, tara2 as T2, hizli as Hz
SON = os.path.join(BURA, "sonuclar"); BAS, BOLME = pd.Timestamp("2012-01-01"), pd.Timestamp("2019-01-01")
DONEM = {"tümü": (BAS, None), "2012-18": (BAS, BOLME), "2019-26": (BOLME, None)}
TREND = [(n, t) for n in range(100, 251, 25) for t in (0.0, 0.02)]


def yukle():
    fn = os.path.join(veri.VERI, "bist_tl.pkl")
    if os.path.exists(fn): return pd.read_pickle(fn)
    H = veri._yf(["XU100.IS", "XU030.IS", "XBANK.IS"], "2004-01-01", auto_adjust=False)
    if len(H) < 3: raise SystemExit("endeks verisi eksik geldi, yeniden dene")
    C = pd.DataFrame({k.replace(".IS", ""): d.Close for k, d in H.items()}); C = C[C.XU100.notna()].ffill()
    os.makedirs(veri.VERI, exist_ok=True); pd.to_pickle(C, fn); return C


def faiz(idx, stopaj=0.0, ek=0.0):
    f = pd.read_csv(os.path.join(ENG, "bist_kod", "data", "fred_IRSTCI01TRM156N.csv"), index_col=0, parse_dates=True).iloc[:, 0].astype(float)
    y = (f.ffill().reindex(idx, method="ffill") + ek) / 100 * (1 - stopaj); gun = np.r_[0, np.diff(idx.values).astype("timedelta64[D]").astype(int)]
    if y[idx >= "2006-01-01"].isna().any(): raise SystemExit("faiz serisinde boşluk")
    return np.nan_to_num(y.shift(1).values) * gun / 365          # dünden bugüne tutulan nakit, dünkü faizle


def getiri(rg, w, rf):
    """tara2.getiri + dışarıdaki pay TL faizi alır."""
    return T2.getiri(rg, w) + (1 - np.r_[1.0, 1.0, w[:-2]]) * rf


def olc(r, rf, m):
    a = r[m]; f = a - rf[m]; s = f.std(); eq = np.cumprod(1 + a)
    return dict(yillik=100 * (eq[-1] ** (252 / len(a)) - 1), mdd=100 * (eq / np.maximum.accumulate(np.r_[1.0, eq])[1:] - 1).min(), fsharpe=f.mean() / s * np.sqrt(252) if s > 1e-12 else np.nan)


def trend_w(c, n, t):
    """İçeri: kapanış > SMA×(1+t); dışarı: kapanış < SMA×(1−t); arada durum korunur."""
    s = pd.Series(c).rolling(n).mean().values
    return Hz.anahtar(np.nan_to_num(c < s * (1 - t)).astype(np.bool_), np.nan_to_num(c > s * (1 + t)).astype(np.bool_), 0.0)


def maske(idx, a, b): return np.asarray((idx >= a) & ((idx < b) if b is not None else True))


def kaydirma(rg, w, rf, m, n=5000):
    r = np.random.default_rng(2412); ii = np.flatnonzero(m); W = w[ii]; g = lambda v: olc(getiri(rg[ii], v, rf[ii]), rf[ii], slice(None))["fsharpe"]
    x = g(W); k = r.integers(60, len(ii) - 60, n); return (1 + sum(g(np.roll(W, q)) >= x for q in k)) / (n + 1)


def seriler(c, idx, rf, bk):
    """{ad: (ağırlık, getiri)}. bk: XU100 sinyallerinden hazır ağırlıklar."""
    rg = np.r_[0.0, c[1:] / c[:-1] - 1]; S = {"al-tut": np.ones(len(c)), **bk}; TW = {p: trend_w(c, *p) for p in TREND}
    S["trend ailesi topluluğu"] = np.mean(list(TW.values()), axis=0)
    R = {a: (w, getiri(rg, w, rf)) for a, w in S.items()}; R["hep nakit"] = (np.zeros(len(c)), rf.copy())
    TR = {p: getiri(rg, w, rf) for p, w in TW.items()}; r = np.zeros(len(c)); w = np.ones(len(c)); sec = []
    for y in range(2012, idx[-1].year + 1):
        egit = maske(idx, pd.Timestamp("2007-01-01"), pd.Timestamp(f"{y}-01-01")); p = max(TREND, key=lambda q: olc(TR[q], rf, egit)["fsharpe"])
        te = idx.year == y; r[te] = TR[p][te]; w[te] = TW[p][te]; sec.append(f"{y}:{p[0]}/{p[1]:.0%}")
    R["trend yürüyen seçim"] = (w, r); return rg, R, TR, sec


def tablo(rg, R, rf, idx, endeks):
    sat = []
    for ad, (w, r) in R.items():
        for d, (a, b) in DONEM.items():
            m = maske(idx, a, b); pay = np.r_[1.0, 1.0, w[:-2]][m].mean(); sab = pay * rg + (1 - pay) * rf
            o = olc(r, rf, m); s = olc(sab, rf, m)
            sat.append(dict(endeks=endeks, kural=ad, donem=d, hisse_payi=100 * pay, **o, sabit_yillik=s["yillik"], sabit_mdd=s["mdd"], sabit_fsharpe=s["fsharpe"]))
    return sat


def main():
    C = yukle(); idx = C.index; E = veri.bist()["endeks"].Close; cu = E.reindex(idx).ffill().bfill().values; rf = faiz(idx)
    bd, bt = tara.bist_taban(idx); bk = {}
    mu, mk = Hz.ortalamalar(cu)      # motor politikasının ortalama koşulu, tara2 ile aynı USD kapanıştan
    for ad, pol in (("bist_kod + motor (taban)", "motor_piyasa"), ("bist_kod + anahtar (ANA)", "anahtar0"), ("bist_kod + sert", "sert"), ("bist_kod + anahtar50", "anahtar50")):
        bk[ad] = T2.agirlik(cu, mu, mk, bd, bt, pol)
    if "--denetim" in sys.argv:
        g = C.pct_change().abs(); print("endeks", idx[0].date(), idx[-1].date(), len(idx), "en büyük günlük |değişim|", (100 * g[idx >= "2007"].max()).round(1).to_dict())
        print("%12 üstü günler:", [(k, str(d.date()), round(100 * v, 1)) for k in C for d, v in C[k].pct_change()[lambda s: (s.abs() > .12) & (s.index >= "2007")].items()])
        print("sinyal günü dip/tepe", int(bd.sum()), int(bt.sum()), "ilk", idx[bd | bt][0].date()); y = pd.Series(rf, idx).groupby(idx.year).sum() * 100
        print("yıllık toplam faiz %", y[y.index >= 2007].round(1).to_dict()); w = trend_w(C.XU100.values, 200, .02); k = 3000
        print("trend nedensel:", np.array_equal(trend_w(C.XU100.values[:k], 200, .02), w[:k])); return
    sat = []; P = {}; tm = maske(idx, BAS, None)
    for e in C:
        rg, R, TR, sec = seriler(C[e].values, idx, rf, bk); sat += tablo(rg, R, rf, idx, e)
        if e == "XU100":
            for ad in ("bist_kod + anahtar (ANA)", "bist_kod + motor (taban)", "trend ailesi topluluğu"): P[ad] = kaydirma(rg, R[ad][0], rf, tm)
            print("yürüyen seçim:", " ".join(sec)); ay = pd.DataFrame([dict(n=p[0], tampon=p[1], **{d: olc(TR[p], rf, maske(idx, *DONEM[d]))["fsharpe"] for d in DONEM}) for p in TREND])
            ay.round(3).to_csv(os.path.join(SON, "bist_tl_faiz_trend.csv"), index=False); print(ay.round(2).to_string(index=False))
            yil = pd.DataFrame({ad: pd.Series(1 + R[ad][1], idx).groupby(idx.year).prod().sub(1).mul(100) for ad in ("al-tut", "hep nakit", "bist_kod + anahtar (ANA)", "trend ailesi topluluğu")})
            yil[yil.index >= 2012].round(1).to_csv(os.path.join(SON, "bist_tl_faiz_yillik.csv")); print(yil[yil.index >= 2012].round(1).to_string())
    T = pd.DataFrame(sat).round(3); T.to_csv(os.path.join(SON, "bist_tl_faiz_ozet.csv"), index=False)
    pd.set_option("display.width", 220); print(T.round(2).to_string(index=False)); print("kaydırma p:", {k: round(v, 4) for k, v in P.items()})
    c = C.XU100.values; du = []
    for ad, kw, tem in (("ana hesap", {}, 0), ("%15 stopaj", dict(stopaj=.15), 0), ("faiz +3", dict(ek=3), 0), ("faiz +6", dict(ek=6), 0), ("temettü +%3", {}, .03)):
        rf2 = faiz(idx, **kw); rg = np.r_[0.0, c[1:] / c[:-1] - 1] + tem / 252
        for k, w in (("al-tut", np.ones(len(c))), ("bist_kod + anahtar (ANA)", bk["bist_kod + anahtar (ANA)"]), ("trend ailesi topluluğu", np.mean([trend_w(c, *p) for p in TREND], axis=0))):
            r = getiri(rg, w, rf2); du.append(dict(durum=ad, kural=k, **{f"{d} {q}": v for d in DONEM for q, v in olc(r, rf2, maske(idx, *DONEM[d])).items() if q != "mdd"}))
    D = pd.DataFrame(du).round(2); D.to_csv(os.path.join(SON, "bist_tl_faiz_duyarlilik.csv"), index=False); print(D.to_string(index=False))


if __name__ == "__main__":
    main()
