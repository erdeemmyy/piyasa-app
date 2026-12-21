"""Al-tut, büyüme-trend v1 (etkin) ve v2 (Sahm tipi, kapalı) — 1990'dan bugüne alt dönemler, 4 ABD endeksi.
Çıktı: sonuclar/bt2_tablo_1990.csv ve .md   python algoritma/bt2_tablo.py"""
import os, sys, warnings
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
BURA = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(BURA); sys.path[:0] = [BURA, ENG]
import veri, tara2 as T2, hizli as Hz, buyume_trend as BT, dt_poz

H = veri._yf(["^GSPC", "^IXIC", "^DJI", "^RUT"], "1960-01-01"); u, _ = BT.unrate(); p = dt_poz.PAR["piyasa"]; satir = []
for tk, ad in (("^GSPC", "S&P 500"), ("^IXIC", "Nasdaq"), ("^DJI", "Dow"), ("^RUT", "Russell 2000")):
    c = H[tk].Close; idx = c.index; rg = np.r_[0.0, c.values[1:] / c.values[:-1] - 1]
    son3 = (idx[-1] - pd.Timedelta(days=365 * 3)).strftime("%Y-%m-%d")
    DON = [("1990-1999", "1990-01-01", "2000-01-01"), ("2000-2009", "2000-01-01", "2010-01-01"), ("2010-2019", "2010-01-01", "2020-01-01"),
           ("2020-2026", "2020-01-01", None), ("1990-2000", "1990-01-01", "2001-01-01"), ("2001-2013", "2001-01-01", "2014-01-01"),
           ("2014-2026", "2014-01-01", None), ("son 3 yıl", son3, None), ("1990-2026", "1990-01-01", None)]
    seri = {"altut": rg}
    for v in (1, 2):
        tp, dp, *_ = BT.sinyaller(c, u, surum=v)
        seri[f"v{v}"] = T2.getiri(rg, Hz.politika(c.values, tp.values, dp.values, p["a"], p["b"], p["c"], p["K"]))
    for dn, a, b in DON:
        if idx[0] > pd.Timestamp(a) + pd.Timedelta(days=30): continue
        o = dict(endeks=ad, donem=dn)
        for k, r in seri.items():
            m = T2.donem(r, idx, a, b); o.update({f"{k}_yillik": m["yillik"], f"{k}_mdd": m["mdd"], f"{k}_sharpe": m["sharpe"]})
        satir.append(o)
S = pd.DataFrame(satir); S.to_csv(os.path.join(T2.SON, "bt2_tablo_1990.csv"), index=False, float_format="%.2f")
f = lambda x, d=1: f"{x:.{d}f}".replace(".", ",")
L = ["| Endeks | Dönem | Al-tut yıllık / düşüş / Sharpe | v1 (etkin) | v2 (Sahm) |", "|---|---|---|---|---|"]
for r in S.itertuples():
    g = lambda k: f"%{f(getattr(r, k+'_yillik'))} / −%{f(-getattr(r, k+'_mdd'), 0)} / " + f(getattr(r, k+'_sharpe'), 2).replace('-', '−')
    L.append(f"| {r.endeks} | {r.donem} | {g("altut")} | {g('v1')} | {g('v2')} |")
L = [x.replace("%-", "−%") for x in L]; open(os.path.join(T2.SON, "bt2_tablo_1990.md"), "w").write("\n".join(L) + "\n")
print("\n".join(L))
