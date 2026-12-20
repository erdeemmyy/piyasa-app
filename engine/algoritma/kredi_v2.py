"""Gece 18 Ara 2026 (17 Ara gecesi): seçici kredi tetiği, v1 VE v2 tabanında yeniden (Bekleyen işler: "2020 tipi ani çöküş").
  taban v1: kötü = işsizlik > 12a ortalaması;  taban v2 (Sahm): kötü = işsizlik 12a dibinden >= 0,5 puan yukarıda
  tepe(çık) = fiyat < SMA200 VE kötü
  + kredi (aday): YA DA (BAA10Y L günde >= %j sıçradı [son T gün içinde] VE fiyat < SMA200 x (1-g))
  Merkez (14 Ara'da önceden sabitlenmiş, ayar yok): L=20, j=0,30, T=20, g=0,05. Seçim şansı: 27 adaylık aile topluluğu (L x j x g).
Dönemler 1990-2000 (BAA10Y 1986'dan), 2001-13, 2014-26, son 3 yıl, 2001-26; krizler 2008, 2020, 2022. 4 endeks. Politika: motor (dt_poz piyasa).
İşsizlik FRED bu ortamda kapalı -> piyasa_yonu/data/fred.csv önbelleği (makro.abd_makro)."""
import os, sys, warnings, itertools
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
BURA = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BURA)
import veri, tara2 as T2, makro as MK, hizli as Hz

SON3 = (pd.Timestamp.today() - pd.DateOffset(years=3)).strftime("%Y-%m-%d")
DON = dict(d1990_00=("1990-01-01", "2001-01-01"), d2001_13=("2001-01-01", "2014-01-01"), d2014_26=("2014-01-01", None),
           son3=(SON3, None), d2001_26=("2001-01-01", None),
           c2008=("2007-06-01", "2009-12-31"), c2020=("2020-01-01", "2020-12-31"), c2022=("2022-01-01", "2022-12-31"))


def sinyal(E, mk, surum, kredi, L=20, j=0.30, g=0.05, T=20):
    c = E.Close; sma = c.rolling(200, min_periods=200).mean(); alt, ust = c < sma, c > sma
    u = mk.unrate
    if surum == 1: kotu = u > u.rolling(252, min_periods=126).mean()
    else: kotu = (u - u.rolling(252, min_periods=126).min()) >= 0.5
    kotu = kotu.fillna(False); tepe = alt & kotu
    if kredi:
        b = mk.baa; sic = ((b / b.shift(L) - 1) >= j).astype(float).rolling(T, min_periods=1).max().fillna(0) > 0
        ani = sic & (c < sma * (1 - g)); tepe = tepe | ani; kotu = kotu | ani
    tepe = tepe.fillna(False).values; dip = ((ust | ~kotu).fillna(False).values) & ~tepe
    return dip, tepe


if __name__ == "__main__":
    H = veri._yf(["^GSPC", "^IXIC", "^DJI", "^RUT"], "1985-01-01")
    satir = []
    for tk, isim in (("^GSPC", "S&P 500"), ("^IXIC", "Nasdaq"), ("^DJI", "Dow"), ("^RUT", "Russell 2000")):
        E = H[tk]; c = E.Close.values; idx = E.index; mu, mk_ = Hz.ortalamalar(c); rg = np.r_[0.0, c[1:] / c[:-1] - 1]
        mk = MK.abd_makro(idx); W = {}
        for s in (1, 2):
            W[f"v{s}"] = T2.agirlik(c, mu, mk_, *sinyal(E, mk, s, False), "motor_piyasa")
            W[f"v{s}+kredi"] = T2.agirlik(c, mu, mk_, *sinyal(E, mk, s, True), "motor_piyasa")
            W[f"v{s}+kredi topluluk"] = np.mean([T2.agirlik(c, mu, mk_, *sinyal(E, mk, s, True, L, j, g), "motor_piyasa")
                                                 for L, j, g in itertools.product((10, 20, 40), (0.2, 0.3, 0.5), (0.0, 0.05, 0.10))], axis=0)
        W["al-tut"] = None
        for ad, w in W.items():
            r = rg if w is None else T2.getiri(rg, w)
            o = dict(endeks=isim, kural=ad)
            for d, (a, b) in DON.items(): o.update({f"{d}_{x}": v for x, v in T2.donem(r, idx, a, b).items()})
            if w is not None: o["cik_orani_2001_26"] = float(100 * (w[idx >= "2001-01-01"] < 0.5).mean())
            satir.append(o)
    S = pd.DataFrame(satir); S.to_csv(os.path.join(T2.SON, "kredi_v2_ozet.csv"), index=False, float_format="%.3f")
    pd.set_option("display.width", 400)
    for grup in (("d1990_00", "d2001_13", "d2014_26"), ("son3", "d2001_26"), ("c2008", "c2020", "c2022")):
        cols = ["endeks", "kural"] + [f"{d}_{x}" for d in grup for x in ("yillik", "mdd", "sharpe")]
        print(S[cols].to_string(float_format="%.2f"), "\n")
