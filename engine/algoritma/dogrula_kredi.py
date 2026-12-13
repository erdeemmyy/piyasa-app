"""Gece 13 Ara 2026: büyüme-trend + kredi farkı hipotezi.
Soru: büyüme-trendin zayıf yanı işsizliğin gecikmesi (2020 çöküşünden kaçmıyor). Makro "kötü" koşuluna hızlı bir kredi göstergesi eklemek düzeltir mi?
  BT  (motordaki): çık = fiyat < SMA200 VE işsizlik > 12a ortalaması
  BTK (aday)     : çık = fiyat < SMA200 VE (işsizlik > 12a ort. YA DA BAA10Y > 126g ort. x 1,10)   [makro.oy'daki merkez değerler, ayar yok]
  BTK topluluğu  : kredi parametrelerinin tümü (m 63/126/252, k 0/0,05/0,10/0,20) ağırlık ortalaması -> seçim şansı ölçüsü
Dönemler: 1987-2000 (BAA10Y 1986'da başlıyor), 2001-2013, 2014-2026, 2001-2026. Endeksler: S&P 500, Nasdaq, Dow, Russell 2000. Politika: motor (dt_poz piyasa)."""
import os, sys, warnings, itertools
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
BURA = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BURA)
import veri, tara2 as T2, makro as MK, hizli as Hz

DON = dict(d1987_00=("1987-01-01", "2001-01-01"), d2001_13=("2001-01-01", "2014-01-01"), d2014_26=("2014-01-01", None), d2001_26=("2001-01-01", None),
           c2020=("2020-01-01", "2020-12-31"), c2022=("2022-01-01", "2022-12-31"), c2008=("2007-06-01", "2009-12-31"))


def sinyal(E, mk, krediyle, m=126, k=0.10):
    c = E.Close; sma = c.rolling(200, min_periods=200).mean(); alt, ust = c < sma, c > sma
    u = mk.unrate; kotu = u > u.rolling(252, min_periods=126).mean()
    if krediyle:
        b = mk.baa; kotu = kotu | (b > b.rolling(m, min_periods=m // 2).mean() * (1 + k)).fillna(False)
    tepe = (alt & kotu).fillna(False).values; dip = ((ust | ~kotu).fillna(False).values) & ~tepe
    return dip, tepe


H = veri._yf(["^GSPC", "^IXIC", "^DJI", "^RUT"], "1985-01-01")
satir = []; gun = []
for tk, isim in (("^GSPC", "S&P 500"), ("^IXIC", "Nasdaq"), ("^DJI", "Dow"), ("^RUT", "Russell 2000")):
    E = H[tk]; c = E.Close.values; idx = E.index; mu, mk_ = Hz.ortalamalar(c); rg = np.r_[0.0, c[1:] / c[:-1] - 1]
    mk = MK.abd_makro(idx)
    W = {}
    W["BT (motor)"] = T2.agirlik(c, mu, mk_, *sinyal(E, mk, False), "motor_piyasa")
    W["BTK (aday)"] = T2.agirlik(c, mu, mk_, *sinyal(E, mk, True), "motor_piyasa")
    W["BTK topluluğu"] = np.mean([T2.agirlik(c, mu, mk_, *sinyal(E, mk, True, m, k), "motor_piyasa")
                                  for m, k in itertools.product((63, 126, 252), (0.0, 0.05, 0.10, 0.20))], axis=0)
    W["al-tut"] = None
    for ad, w in W.items():
        r = rg if w is None else T2.getiri(rg, w)
        o = dict(endeks=isim, kural=ad)
        for d, (a, b) in DON.items(): o.update({f"{d}_{x}": v for x, v in T2.donem(r, idx, a, b).items()})
        if w is not None: o["cik_orani_2001_26"] = float(100 * (w[idx >= "2001-01-01"] < 0.5).mean())
        satir.append(o)
S = pd.DataFrame(satir); S.to_csv(os.path.join(T2.SON, "dogrula_kredi.csv"), index=False, float_format="%.3f")
pd.set_option("display.width", 400)
for grup in (("d1987_00", "d2001_13", "d2014_26", "d2001_26"), ("c2008", "c2020", "c2022")):
    cols = ["endeks", "kural"] + [f"{d}_{x}" for d in grup for x in ("yillik", "mdd", "sharpe")]
    print(S[cols].to_string(float_format="%.2f"), "\n")
print(S[["endeks", "kural", "cik_orani_2001_26"]].dropna().to_string(float_format="%.1f"))
