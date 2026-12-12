import sys; sys.path.insert(0, "dip_tepe"); sys.path.insert(0, "hisse")
import numpy as np, pandas as pd, time
from etiket import etiketle; from fit import *; import ozellik as OZ
from evren import SEKTOR; from evren2 import SEKTOR2
THR, W, TOL = 0.20, 10, 0.06
def panel(fn, ev, M, idx_close, days):
    pan = pd.read_pickle(fn); rows = []; piv = {}
    for t in pan.columns.get_level_values(0).unique():
        df = pan[t].dropna(subset=["Close"]); df = df[df.index >= "1990-01-01"]
        if len(df) < 600: continue
        f = OZ.teknik(df); c = df.Close; sp = idx_close.reindex(c.index).ffill(); r = c.pct_change()
        for n in (20, 60, 250): f[f"rel{n}"] = c.pct_change(n)-sp.pct_change(n)
        f["beta120"] = r.rolling(120).cov(sp.pct_change())/sp.pct_change().rolling(120).var(); f["dd_tum"] = c/c.cummax()-1
        L = etiketle(c, THR, W, TOL); piv[t] = L.attrs["donumler"]; f = f.join(L[["dip", "tepe"]]); f["bilinme_tarihi"] = [c.index[int(k)] if k == k else pd.NaT for k in L.bilinme]
        for H in (20, 60, 120): f[f"y{H}"] = c.shift(-(H+1))/c.shift(-1)-1
        f["mdd60"] = c[::-1].rolling(60).min()[::-1].shift(-2)/c.shift(-1)-1; f["mup60"] = c[::-1].rolling(60).max()[::-1].shift(-2)/c.shift(-1)-1
        f["fiyat"] = c; f = f.iloc[260:]; f = f[f.index.isin(days)]; f["ticker"] = t; f["evren"] = ev; rows.append(f)
    P = pd.concat(rows).reset_index(names="tarih").merge(M, on="tarih", how="left"); return P, piv
if __name__ == "__main__":
    g = pd.read_pickle("data/endeks_ohlcv.pkl")["^GSPC"].dropna(); Dm = pd.read_pickle("data/dt_piyasa.pkl"); grp = pd.read_csv("data/dt_grup.csv", index_col=0).iloc[:, 0]
    MF = list(grp.index); M = Dm[["tarih"] + MF]; days = set(g.index[g.index >= "1991-01-01"][::5])
    t = time.time(); P1, pv1 = panel("data/hisse_ohlcv_1990.pkl", 1, M, g.Close, days); P2, pv2 = panel("data/hisse2_ohlcv.pkl", 2, M, g.Close, days)
    P = pd.concat([P1, P2], ignore_index=True); P.to_pickle("data/dt_hisse_panel.pkl"); pd.to_pickle({**pv1, **pv2}, "data/dt_hisse_donum.pkl")
    print(P.shape, "dip %.3f tepe %.3f" % (P.dip.mean(), P.tepe.mean()), round(time.time()-t), "sn", flush=True)
