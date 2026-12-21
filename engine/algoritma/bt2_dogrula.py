"""bt2 seçilen kural (Sahm tipi: işsizlik 12 ay dibinden >= 0,5 puan yükselmiş VE fiyat SMA200 altında) ile mevcut büyüme-trendin
diğer ABD endekslerinde ve yıl yıl karşılaştırması.  python algoritma/bt2_dogrula.py"""
import os, sys, warnings
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
BURA = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(BURA); sys.path[:0] = [BURA, ENG]
import veri, tara2 as T2, hizli as Hz, buyume_trend as BT, bt2

H = veri._yf(["^GSPC", "^IXIC", "^DJI", "^RUT"], "1927-01-01"); u, _ = BT.unrate(); satir = []; yil = {}
for tk, ad in (("^GSPC", "S&P 500"), ("^IXIC", "Nasdaq"), ("^DJI", "Dow"), ("^RUT", "Russell 2000")):
    c = H[tk].Close; idx = c.index; rg = np.r_[0.0, c.values[1:] / c.values[:-1] - 1]; mu, mk = Hz.ortalamalar(c.values)
    son3 = (idx[-1] - pd.Timedelta(days=365 * 3)).strftime("%Y-%m-%d")
    for isim, (tip, s) in (("al-tut", (None, None)), ("mevcut (ortalama üstü)", ("ort", 0.0)), ("yeni (12 ay dibinden +0,5)", ("dip", 0.5))):
        if tip is None: r = rg
        else:
            dip, tepe = bt2.sinyal(c, u, 200, tip, s, 0.0); r = T2.getiri(rg, T2.agirlik(c.values, mu, mk, dip, tepe, "motor_piyasa"))
        o = dict(endeks=ad, kural=isim)
        for k, (a, b) in dict(d1963_89=("1963-01-01", "1990-01-01"), d1990_00=("1990-01-01", "2001-01-01"), d2001_13=("2001-01-01", "2014-01-01"), d2014_26=("2014-01-01", None), son3=(son3, None), d2001_26=("2001-01-01", None)).items():
            m = T2.donem(r, idx, a, b); o.update({f"{k}_{x}": v for x, v in m.items()})
        satir.append(o)
        if tk == "^GSPC": s_ = pd.Series(r, idx); yil[isim] = 100 * ((1 + s_).groupby(idx.year).prod() - 1)
S = pd.DataFrame(satir); S.to_csv(os.path.join(T2.SON, "bt2_dogrula.csv"), index=False, float_format="%.3f")
Y = pd.DataFrame(yil); Y = Y[Y.index >= 1990]; Y.to_csv(os.path.join(T2.SON, "bt2_yillik.csv"), float_format="%.2f")
pd.set_option("display.width", 300)
print(S[["endeks", "kural"] + [f"{d}_{m}" for d in ("d1963_89", "d1990_00", "d2001_13", "d2014_26", "son3", "d2001_26") for m in ("yillik", "mdd", "sharpe")]].to_string(float_format="%.2f"))
print(Y.round(1).to_string())
