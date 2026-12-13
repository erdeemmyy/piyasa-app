import pandas as pd, numpy as np
from sklearn.metrics import roc_auc_score
P = pd.read_pickle("data/on_hisse_panel.pkl")[["tarih", "ticker", "tepe20", "dip20", "tepe60", "dip60", "y60", "mdd60"]]; B = pd.read_pickle("data/on_hisse_oos.pkl"); N = pd.read_pickle("data/poz_hisse_oos.pkl"); rows = []
for h in ("tepe20", "dip20", "tepe60", "dip60"):
    if ("poz", h) not in N: continue
    b = B[("gbm hepsi", h)].merge(P, on=["tarih", "ticker"]); n = N[("poz", h)].merge(P, on=["tarih", "ticker"])
    for ev in (1, 2):
        for ad, o in (("onceki", b), ("aciga satis + pozisyon ekli", n)):
            for per, m in (("2012-2026", o.tarih >= "2012-01-01"), ("1999-2011", o.tarih < "2012-01-01")):
                x = o[m & (o.evren == ev) & o.esik.notna()]; v = x.dropna(subset=[h]); S = v[v.sinyal]
                rows.append(dict(hedef=h, evren=ev, donem=per, model=ad, auc=roc_auc_score(v[h], v.p), baz=100*v[h].mean(), isabet=100*S[h].mean(), sinyal=len(S), s_y60=100*x[x.sinyal].y60.mean(), s_mdd20=100*(x[x.sinyal].mdd60.dropna() <= -.2).mean()))
R = pd.DataFrame(rows); R.to_csv("results/poz_hisse_karsilastirma.csv", index=False); print(R.round(3).to_string(index=False))
