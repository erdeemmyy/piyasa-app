import sys; sys.path.insert(0, "dip_tepe"); sys.path.insert(0, "hisse")
import numpy as np, pandas as pd, time
from fit import *
W = 10
def walk2(Dtr, Dte, F, hedef, years, kind="gbm", leaf=300):
    out = []
    rng = np.random.default_rng(0)
    for yr in list(years)[::2]:                                             # iki yilda bir yeniden egitim, sonraki iki yil tahmin
        t0 = pd.Timestamp(f"{yr}-01-01"); t1 = pd.Timestamp(f"{yr+2}-01-01")
        tr = Dtr[(Dtr.bilinme_tarihi < t0) & Dtr[hedef].notna()]; tr = tr[(tr[hedef] == 1) | (rng.random(len(tr)) < 0.3)]   # negatiflerin %30'u (hiz icin)
        te = Dte[(Dte.tarih >= t0) & (Dte.tarih < t1)]
        if len(te) == 0 or tr[hedef].sum() < 200: continue
        Fk = [f for f in F if tr[f].notna().mean() >= 0.02]
        m = model(kind, leaf).fit(temiz(tr[Fk]), tr[hedef].astype(int)); o = te[["tarih", "ticker", "evren"]].copy(); o["p"] = m.predict_proba(temiz(te[Fk]))[:, 1]; out.append(o)
    return pd.concat(out)
def degerlendir(o, P, piv, hedef, ad, q=0.95):
    o = o.merge(P[["tarih", "ticker", hedef, "y20", "y60", "y120", "mdd60", "mup60"]], on=["tarih", "ticker"]); res = []
    o["esik"] = esik_genisleyen(o[o.evren == 1], q, 20000).reindex(o.index); th = o[o.evren == 1].drop_duplicates("tarih").set_index("tarih").esik; o["esik"] = o.tarih.map(th); o["sinyal"] = o.p >= o.esik
    tip = -1 if hedef == "dip" else 1; cal = np.sort(P.tarih.unique())
    for ev in (1, 2):
        e = o[(o.evren == ev) & o.esik.notna()]; v = e.dropna(subset=[hedef]); S = e[e.sinyal]; Sv = S.dropna(subset=[hedef]); n = h = 0; t0, t1 = e.tarih.min(), v.tarih.max()
        sg = {k: np.searchsorted(cal, g.values) for k, g in S.groupby("ticker").tarih}
        for tk in e.ticker.unique():
            pd_ = [np.searchsorted(cal, np.datetime64(d)) for d, t, k, p in piv.get(tk, []) if t == tip and t0 <= d <= t1]; s = sg.get(tk, np.array([]))
            for i in pd_: n += 1; h += bool(len(s) and np.abs(s-i).min() <= 2)          # haftalik ornekleme: 2 hafta = ~10 islem gunu
        yr = Sv.groupby(Sv.tarih.dt.year)[hedef].mean(); by = v.groupby(v.tarih.dt.year)[hedef].mean()
        res.append(dict(model=ad, hedef=hedef, evren=ev, auc=roc_auc_score(v[hedef], v.p), baz=100*v[hedef].mean(), sinyal=len(S), sinyal_orani=100*len(S)/len(e), isabet=100*Sv[hedef].mean(), donum=n, yakalama=100*h/max(n, 1),
                        s_y20=100*S.y20.mean(), s_y60=100*S.y60.mean(), s_y120=100*S.y120.mean(), s_y60_arti=100*(S.y60.dropna() > 0).mean(), s_mdd60=100*S.mdd60.mean(), s_mup60=100*S.mup60.mean(),
                        tum_y20=100*e.y20.mean(), tum_y60=100*e.y60.mean(), tum_y120=100*e.y120.mean(), tum_y60_arti=100*(e.y60.dropna() > 0).mean(), tum_mdd60=100*e.mdd60.mean(), tum_mup60=100*e.mup60.mean(),
                        yil_isabet_min=100*yr[Sv.groupby(Sv.tarih.dt.year).size() >= 30].min(), bazi_gecen_yil_orani=100*(yr/by.reindex(yr.index) > 1).mean()))
    return res, o
if __name__ == "__main__":
    P = pd.read_pickle("data/dt_hisse_panel.pkl"); piv = pd.read_pickle("data/dt_hisse_donum.pkl"); grp = pd.read_csv("data/dt_grup.csv", index_col=0).iloc[:, 0]
    LAB = {"dip", "tepe", "bilinme_tarihi", "y20", "y60", "y120", "mdd60", "mup60", "fiyat", "ticker", "evren", "tarih"}
    F = [c for c in P.columns if c not in LAB]; HF = [c for c in F if c not in grp.index]; print(len(F), len(HF), flush=True)
    years = range(1997, 2027); rows = []; keep = {}; P1 = P[P.evren == 1]
    for kind, feats, ad in (("gbm", F, "gbm tum"), ("gbm", HF, "gbm yalniz hisse"), ("logit", F, "logit tum")):
        for hedef in ("dip", "tepe"):
            t = time.time(); o = walk2(P1, P, feats, hedef, years, kind); r, oo = degerlendir(o, P, piv, hedef, ad); rows += r; keep[(ad, hedef)] = oo
            print(ad, hedef, round(time.time()-t), "sn", flush=True); pd.DataFrame(rows).to_csv("results/dt_hisse_ilk.csv", index=False)
    pd.to_pickle(keep, "data/dt_hisse_oos.pkl"); print(pd.DataFrame(rows).round(2).T.to_string())
