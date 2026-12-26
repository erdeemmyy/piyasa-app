import sys; sys.path.insert(0, "dip_tepe"); sys.path.insert(0, "hisse")
import numpy as np, pandas as pd
from etiket import etiketle; from fit import *; import ozellik as OZ
THR, W, TOL = 0.10, 10, 0.04
def hazirla():
    g = pd.read_pickle("data/endeks_ohlcv.pkl")["^GSPC"].dropna()
    c1 = pd.read_pickle("data/hisse_ohlcv_1990.pkl").xs("Close", axis=1, level=1); c2 = pd.read_pickle("data/hisse2_ohlcv.pkl").xs("Close", axis=1, level=1)
    G = OZ.genislik(pd.concat([c1, c2], axis=1).reindex(g.index))
    X = OZ.piyasa_ozellik(g, G); L = etiketle(g.Close, THR, W, TOL); D = X.join(L); D["fiyat"] = g.Close
    D["bilinme_tarihi"] = [g.index[int(k)] if k == k else pd.NaT for k in D.bilinme]
    c = g.Close
    for H in (20, 60, 120): D[f"y{H}"] = c.shift(-(H+1))/c.shift(-1)-1; D[f"mdd{H}"] = c[::-1].rolling(H).min()[::-1].shift(-2)/c.shift(-1)-1; D[f"mup{H}"] = c[::-1].rolling(H).max()[::-1].shift(-2)/c.shift(-1)-1
    D = D[D.index >= "1990-06-01"].reset_index(names="tarih"); D.attrs["donumler"] = L.attrs["donumler"]
    return D, [k for k in X.columns]
def degerlendir(o, D, hedef, q=0.95, ad=""):
    o = o.merge(D[["tarih", hedef, "y20", "y60", "y120", "mdd60", "mup60", "fiyat"]], on="tarih"); o["esik"] = esik_genisleyen(o, q, 500); o["sinyal"] = o.p >= o.esik
    v = o.dropna(subset=[hedef]); S = o[o.sinyal]; tip = -1 if hedef == "dip" else 1
    piv = [d for d, t, k, p in D.attrs["donumler"] if t == tip and d >= o.tarih[o.esik.notna()].min() and d <= v.tarih.max()]
    days = o.tarih.values; sig = o.tarih[o.sinyal].values; hit = []; lead = []
    for d in piv:
        i = np.searchsorted(days, np.datetime64(d)); near = [np.searchsorted(days, s)-i for s in sig if abs(np.searchsorted(days, s)-i) <= W]
        hit.append(len(near) > 0); lead += [min(near, key=abs)] if near else []
    Sv = S.dropna(subset=[hedef])
    r = dict(model=ad, hedef=hedef, auc=roc_auc_score(v[hedef], v.p), baz=100*v[hedef].mean(), sinyal_gun=len(S), isabet=100*Sv[hedef].mean() if len(Sv) else np.nan, donum=len(piv), yakalanan=sum(hit), yakalama=100*np.mean(hit) if piv else np.nan,
             medyan_gun_farki=np.median(lead) if lead else np.nan, s_y20=100*S.y20.mean(), s_y60=100*S.y60.mean(), s_y120=100*S.y120.mean(), s_y60_arti=100*(S.y60.dropna() > 0).mean(), s_mdd60=100*S.mdd60.mean(), s_mup60=100*S.mup60.mean(),
             tum_y20=100*o.y20.mean(), tum_y60=100*o.y60.mean(), tum_y120=100*o.y120.mean(), tum_y60_arti=100*(o.y60.dropna() > 0).mean(), tum_mdd60=100*o.mdd60.mean(), tum_mup60=100*o.mup60.mean())
    return r, o
if __name__ == "__main__":
    D, F = hazirla(); D.to_pickle("data/dt_piyasa.pkl"); pd.Series(OZ.GRUP).to_csv("data/dt_grup.csv")
    print(len(D), len(F), "ozellik; dip orani %.3f tepe %.3f" % (D.dip.mean(), D.tepe.mean())); years = range(1997, 2027); rows = []; keep = {}
    for kind in ("gbm", "logit"):
        for hedef in ("dip", "tepe"):
            o = walk(D, F, hedef, years, kind, leaf=30); r, oo = degerlendir(o, D, hedef, 0.95, kind); rows.append(r); keep[(kind, hedef)] = oo
    R = pd.DataFrame(rows); R.to_csv("results/dt_piyasa_ilk.csv", index=False); pd.to_pickle(keep, "data/dt_piyasa_oos.pkl"); print(R.round(2).T.to_string())
