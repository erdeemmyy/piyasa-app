"""Tur 4c: büyüme-trend (işsizlik + SMA) kuralının bağımsız doğrulaması: ABD'nin diğer endeksleri, 1950-1962 dönemi, nakit faizi.
Kural (parametre ayarı yok, literatürdeki merkez değerler): fiyat SMA200 altında VE işsizlik (45 gün gecikmeli) 12 aylık ortalamasının üstünde -> tepe/çık;
fiyat SMA200 üstünde YA DA işsizlik ortalamanın altında -> dip/gir."""
import os, sys, warnings
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
BURA = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BURA)
import veri, tara2 as T2, makro as MK, hizli as Hz

H = veri._yf(["^GSPC", "^IXIC", "^DJI", "^RUT", "^IRX"], "1927-01-01")
G = H["^GSPC"]
satir = []
for tk, isim in (("^GSPC", "S&P 500"), ("^IXIC", "Nasdaq"), ("^DJI", "Dow"), ("^RUT", "Russell 2000")):
    E = H[tk]; c = E.Close.values; idx = E.index; mu, mk_ = Hz.ortalamalar(c); rg = np.r_[0.0, c[1:] / c[:-1] - 1]
    mk = MK.abd_makro(idx); rf = (H["^IRX"].Close.reindex(idx).ffill().fillna(0).values / 100) / 252
    dip, tepe = MK.issizlik(E, mk=mk, n=200, m=252)
    dip = np.nan_to_num(np.asarray(dip, float)).astype(bool); tepe = np.nan_to_num(np.asarray(tepe, float)).astype(bool)
    for pol in ("motor_piyasa", "sert", "anahtar0"):
        w = T2.agirlik(c, mu, mk_, dip, tepe, pol)
        for nakit in (0, 1):
            r = T2.getiri(rg, w) + (nakit * (1 - np.r_[1.0, 1.0, w[:-2]]) * rf)
            o = dict(endeks=isim, kural=f"büyüme-trend [{pol}]", nakit_faizi=nakit)
            for k, (a, b) in dict(d1950_62=("1950-01-01", "1963-01-01"), d1963_00=("1963-01-01", "2001-01-01"), d2001_13=("2001-01-01", "2014-01-01"),
                                  d2014_26=("2014-01-01", None), d2001_26=("2001-01-01", None)).items():
                m = T2.donem(r, idx, a, b); o.update({f"{k}_{x}": v for x, v in m.items()})
            satir.append(o)
    for nakit in (0,):
        o = dict(endeks=isim, kural="al-tut", nakit_faizi=0)
        for k, (a, b) in dict(d1950_62=("1950-01-01", "1963-01-01"), d1963_00=("1963-01-01", "2001-01-01"), d2001_13=("2001-01-01", "2014-01-01"),
                              d2014_26=("2014-01-01", None), d2001_26=("2001-01-01", None)).items():
            m = T2.donem(rg, idx, a, b); o.update({f"{k}_{x}": v for x, v in m.items()})
        satir.append(o)
S = pd.DataFrame(satir); S.to_csv(os.path.join(T2.SON, "dogrula_buyume_trend.csv"), index=False, float_format="%.3f")
pd.set_option("display.width", 300)
c = ["endeks", "kural", "nakit_faizi"] + [f"{d}_{x}" for d in ("d1950_62", "d1963_00", "d2001_13", "d2014_26", "d2001_26") for x in ("yillik", "mdd", "sharpe")]
print(S[c].to_string(float_format="%.2f"))
