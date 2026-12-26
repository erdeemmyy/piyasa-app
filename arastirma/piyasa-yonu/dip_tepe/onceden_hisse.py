import sys; sys.path.insert(0, "dip_tepe"); sys.path.insert(0, "hisse")
import numpy as np, pandas as pd, time
from fit import *; from onceden import *; import ozellik as OZ
THR = 0.20; HS = (20, 60)
def panel(fn, ev, M, idx_close, days):
    pan = pd.read_pickle(fn); rows = []; pv = {}
    for t in pan.columns.get_level_values(0).unique():
        df = pan[t].dropna(subset=["Close"]); df = df[df.index >= "1990-01-01"]
        if len(df) < 800: continue
        c = df.Close; f = OZ.teknik(df); sp = idx_close.reindex(c.index).ffill(); r = c.pct_change()
        for n in (20, 60, 250): f[f"rel{n}"] = c.pct_change(n)-sp.pct_change(n)
        f["beta120"] = r.rolling(120).cov(sp.pct_change())/sp.pct_change().rolling(120).var(); f["dd_tum"] = c/c.cummax()-1
        f = f.join(dongu(c, THR, "hd_")); f["hb_r500"] = c.pct_change(500); f["hb_oynaklik_yuzdelik"] = r.rolling(20).std().rolling(500).rank(pct=True); f["hb_zirvede_gun60"] = (c >= c.rolling(252).max()*0.99).rolling(60).sum()
        for H in HS:
            L, piv = onceden_etiket(c, THR, H); f[f"tepe{H}"] = L[f"tepe{H}"]; f[f"dip{H}"] = L[f"dip{H}"]; f[f"bil{H}"] = [c.index[int(k)] if k == k else pd.NaT for k in L[f"bilinme{H}"]]
        pv[t] = [(c.index[i], tp) for i, tp, cf in piv]
        for Hh in (20, 60): f[f"y{Hh}"] = c.shift(-(Hh+1))/c.shift(-1)-1
        f["mdd60"] = c[::-1].rolling(60).min()[::-1].shift(-2)/c.shift(-1)-1; f["mup60"] = c[::-1].rolling(60).max()[::-1].shift(-2)/c.shift(-1)-1
        f = f.iloc[520:]; f = f[f.index.isin(days)]; f["ticker"] = t; f["evren"] = ev; rows.append(f)
    return pd.concat(rows).reset_index(names="tarih").merge(M, on="tarih", how="left"), pv
def walk2(Dtr, Dte, F, hedef, H, years, leaf=300):
    out = []; rng = np.random.default_rng(0)
    for yr in list(years)[::2]:
        t0 = pd.Timestamp(f"{yr}-01-01"); t1 = pd.Timestamp(f"{yr+2}-01-01"); tr = Dtr[(Dtr[f"bil{H}"] < t0) & Dtr[hedef].notna()]; tr = tr[rng.random(len(tr)) < 0.35]; te = Dte[(Dte.tarih >= t0) & (Dte.tarih < t1)]
        if len(te) == 0 or tr[hedef].sum() < 300: continue
        Fk = [f for f in F if tr[f].notna().mean() >= 0.02]; m = model("gbm", leaf).fit(temiz(tr[Fk]), tr[hedef].astype(int)); o = te[["tarih", "ticker", "evren"]].copy(); o["p"] = m.predict_proba(temiz(te[Fk]))[:, 1]; out.append(o)
    return pd.concat(out)
def degerlendir(o, P, pv, hedef, H, ad, q=0.95):
    tur = "tepe" if hedef.startswith("tepe") else "dip"; tip = 1 if tur == "tepe" else -1
    o = o.merge(P[["tarih", "ticker", hedef, "y20", "y60", "mdd60", "mup60", "hd_son_teyit_tepe"]], on=["tarih", "ticker"]); e1 = o[o.evren == 1].copy(); e1["esik"] = esik_genisleyen(e1, q, 20000)
    o["esik"] = o.tarih.map(e1.drop_duplicates("tarih").set_index("tarih").esik); o["sinyal"] = o.p >= o.esik; cal = np.sort(P.tarih.unique()); res = []; Hw = H//5
    for ev in (1, 2):
        e = o[(o.evren == ev) & o.esik.notna()]; v = e.dropna(subset=[hedef]); S = e[e.sinyal]; Sv = S.dropna(subset=[hedef]); t0, t1 = e.tarih.min(), v.tarih.max(); n = h = 0; lead = []
        sg = {k: np.searchsorted(cal, g.values) for k, g in S.groupby("ticker").tarih}
        for tk in e.ticker.unique():
            s = sg.get(tk, np.array([], dtype=int))
            for d, tp in pv.get(tk, []):
                if tp != tip or not (t0 <= d <= t1): continue
                i = np.searchsorted(cal, np.datetime64(d)); w = s[(s < i) & (s >= i-Hw)]; n += 1; h += len(w) > 0; lead += [5*(i-w.min())] if len(w) else []
        st = v[v.hd_son_teyit_tepe == (0 if tur == "tepe" else 1)]
        res.append(dict(model=ad, hedef=hedef, evren=ev, auc=roc_auc_score(v[hedef], v.p), auc_durum_ici=roc_auc_score(st[hedef], st.p), baz=100*v[hedef].mean(), sinyal=len(S), isabet=100*Sv[hedef].mean(), donum=n, onceden_yakalama=100*h/max(n, 1),
                        medyan_onculuk_gun=np.median(lead) if lead else np.nan, s_y20=100*S.y20.mean(), s_y60=100*S.y60.mean(), s_y60_arti=100*(S.y60.dropna() > 0).mean(), s_mdd60=100*S.mdd60.mean(), s_mdd60_20=100*(S.mdd60.dropna() <= -.20).mean(), s_mup60=100*S.mup60.mean(),
                        tum_y20=100*e.y20.mean(), tum_y60=100*e.y60.mean(), tum_y60_arti=100*(e.y60.dropna() > 0).mean(), tum_mdd60=100*e.mdd60.mean(), tum_mdd60_20=100*(e.mdd60.dropna() <= -.20).mean(), tum_mup60=100*e.mup60.mean()))
    return res, o
if __name__ == "__main__":
    g = pd.read_pickle("data/endeks_ohlcv.pkl")["^GSPC"].dropna(); Dm = pd.read_pickle("data/on_piyasa.pkl"); grp = pd.read_csv("data/on_grup.csv", index_col=0).iloc[:, 0]; MF = list(grp.index)
    M = Dm[["tarih"] + MF]; days = set(g.index[g.index >= "1992-01-01"][::5]); t = time.time()
    import os
    if os.path.exists("data/on_hisse_panel.pkl"): P = pd.read_pickle("data/on_hisse_panel.pkl"); pv = pd.read_pickle("data/on_hisse_donum.pkl")
    else:
        P1, pv1 = panel("data/hisse_ohlcv_1990.pkl", 1, M, g.Close, days); P2, pv2 = panel("data/hisse2_ohlcv.pkl", 2, M, g.Close, days); P = pd.concat([P1, P2], ignore_index=True); pv = {**pv1, **pv2}
        P.to_pickle("data/on_hisse_panel.pkl"); pd.to_pickle(pv, "data/on_hisse_donum.pkl")
    LAB = {"tepe20", "tepe60", "dip20", "dip60", "bil20", "bil60", "y20", "y60", "mdd60", "mup60", "ticker", "evren", "tarih"}; F = [c for c in P.columns if c not in LAB]; HF = [c for c in F if c not in MF]; rows = []; keep = {}; P1 = P[P.evren == 1]
    for ad, fs in (("gbm hepsi", F),):
        for H in HS:
            for tur in ("tepe", "dip"):
                h = f"{tur}{H}"; t = time.time(); o = walk2(P1, P, fs, h, H, range(1997, 2027)); r, oo = degerlendir(o, P, pv, h, H, ad); rows += r; keep[(ad, h)] = oo[["tarih", "ticker", "evren", "p", "esik", "sinyal"]]
                pd.DataFrame(rows).to_csv("results/on_hisse.csv", index=False); print(ad, h, round(time.time()-t), flush=True); pd.to_pickle(keep, "data/on_hisse_oos.pkl")
    pd.to_pickle(keep, "data/on_hisse_oos.pkl")
