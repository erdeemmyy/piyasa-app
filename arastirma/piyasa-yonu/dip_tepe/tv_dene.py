"""TradingView gostergeleri (Williams Vix Fix, Squeeze Momentum, SuperTrend yonu) dip/tepe modellerine katki sagliyor mu?
Ayni walk-forward duzeninde 'onceki ozellikler' ile 'onceki + TV' karsilastirmasi. Hisse modelinde evren 2 hic egitilmez.
Kullanim (piyasa-yonu klasorunden):
  python dip_tepe/tv_dene.py piyasa
  python dip_tepe/tv_dene.py hisse_panel
  python dip_tepe/tv_dene.py hisse <hedef> <onceki|tv>     # hedef: tepe20 tepe60 dip20 dip60
  python dip_tepe/tv_dene.py hisse_ozet
"""
import sys, os, time; sys.path.insert(0, "dip_tepe"); sys.path.insert(0, "hisse"); sys.path.insert(0, "../tv-gostergeler")
import numpy as np, pandas as pd
from fit import *; import tv_gosterge as TV
mode = sys.argv[1]; os.makedirs("results/tv", exist_ok=True)

if mode == "piyasa":
    import piyasa as PZ, onceden_piyasa as OP
    g = pd.read_pickle("data/endeks_ohlcv.pkl")["^GSPC"].dropna(); X = TV.ozellikler(g, "p_"); TVF = list(X.columns)
    # 1) bolge modeli (dip/tepe +-10 gun)
    D, F = PZ.hazirla(); D.to_pickle("data/dt_piyasa.pkl"); pd.Series(PZ.OZ.GRUP).to_csv("data/dt_grup.csv")
    Dx = D.merge(X.reset_index(names="tarih"), on="tarih", how="left"); Dx.attrs = D.attrs; rows = []
    for ad, fs in (("onceki", F), ("onceki + TV", F + TVF), ("yalniz TV", TVF)):
        for h in ("dip", "tepe"):
            o = walk(Dx, fs, h, range(1997, 2027), "gbm", leaf=30); r, oo = PZ.degerlendir(o, Dx, h, 0.95, ad)
            for per, m in (("1997-2011", oo.tarih < "2012-01-01"), ("2012-2026", oo.tarih >= "2012-01-01")):
                v = oo[m].dropna(subset=[h]); r[f"auc_{per}"] = roc_auc_score(v[h], v.p)
            rows.append(r); print(ad, h, round(r["auc"], 3), flush=True)
    pd.DataFrame(rows).to_csv("results/tv/piyasa_bolge.csv", index=False)
    # 2) onceden modeli (20/60 gun icinde donum)
    D, grp = OP.hazirla(); D.to_pickle("data/on_piyasa.pkl"); pd.Series(grp).to_csv("data/on_grup.csv"); F = list(grp)
    Dx = D.merge(X.reset_index(names="tarih"), on="tarih", how="left"); Dx.attrs = D.attrs; rows = []
    for ad, fs in (("onceki", F), ("onceki + TV", F + TVF), ("yalniz TV", TVF)):
        for H in OP.HS:
            for tur in ("tepe", "dip"):
                h = f"{tur}{H}"; o = OP.walkH(Dx, fs, h, H, range(1997, 2027), "gbm"); r, oo = OP.degerlendir(o, Dx, h, H, ad)
                for per, m in (("1997-2011", oo.tarih < "2012-01-01"), ("2012-2026", oo.tarih >= "2012-01-01")):
                    v = oo[m].dropna(subset=[h]); r[f"auc_{per}"] = roc_auc_score(v[h], v.p)
                rows.append(r); print(ad, h, round(r["auc"], 3), flush=True)
    pd.DataFrame(rows).to_csv("results/tv/piyasa_onceden.csv", index=False)

elif mode == "hisse_panel":
    import onceden_hisse as OH
    g = pd.read_pickle("data/endeks_ohlcv.pkl")["^GSPC"].dropna(); Dm = pd.read_pickle("data/on_piyasa.pkl"); grp = pd.read_csv("data/on_grup.csv", index_col=0).iloc[:, 0]
    M = Dm[["tarih"] + list(grp.index)]; days = set(g.index[g.index >= "1992-01-01"][::5]); t = time.time()
    P1, pv1 = OH.panel("data/hisse_ohlcv_1990.pkl", 1, M, g.Close, days); P2, pv2 = OH.panel("data/hisse2_ohlcv.pkl", 2, M, g.Close, days)
    P = pd.concat([P1, P2], ignore_index=True); pv = {**pv1, **pv2}; print("panel", P.shape, round(time.time() - t), flush=True)
    rows = []
    for fn in ("data/hisse_ohlcv_1990.pkl", "data/hisse2_ohlcv.pkl"):
        pan = pd.read_pickle(fn)
        for tk in pan.columns.get_level_values(0).unique():
            df = pan[tk].dropna(subset=["Close"]); df = df[df.index >= "1990-01-01"]
            if len(df) < 800: continue
            f = TV.ozellikler(df); f = f[f.index.isin(days)]; f["ticker"] = tk; rows.append(f.reset_index(names="tarih"))
    X = pd.concat(rows).drop_duplicates(["tarih", "ticker"]); P = P.merge(X, on=["tarih", "ticker"], how="left")
    P.to_pickle("data/tv_hisse_panel.pkl"); pd.to_pickle(pv, "data/on_hisse_donum.pkl"); print("tv", P.shape, round(time.time() - t), flush=True)

elif mode == "hisse":
    import onceden_hisse as OH
    h, ad = sys.argv[2], sys.argv[3]; H = int(h[-2:]); P = pd.read_pickle("data/tv_hisse_panel.pkl"); pv = pd.read_pickle("data/on_hisse_donum.pkl")
    LAB = {"tepe20", "tepe60", "dip20", "dip60", "bil20", "bil60", "y20", "y60", "mdd60", "mup60", "ticker", "evren", "tarih"}
    F = [c for c in P.columns if c not in LAB]; TVF = [c for c in F if c.startswith("tv_")]; fs = F if ad == "tv" else [c for c in F if c not in TVF]
    t = time.time(); o = OH.walk2(P[P.evren == 1], P, fs, h, H, range(1997, 2027)); r, oo = OH.degerlendir(o, P, pv, h, H, ad)
    oo[["tarih", "ticker", "evren", "p", "esik", "sinyal"]].to_pickle(f"data/tv_oos_{h}_{ad}.pkl"); pd.DataFrame(r).to_csv(f"results/tv/hisse_{h}_{ad}.csv", index=False)
    print(h, ad, round(time.time() - t), "sn", flush=True)

elif mode == "hisse_ozet":
    P = pd.read_pickle("data/tv_hisse_panel.pkl")[["tarih", "ticker", "tepe20", "dip20", "tepe60", "dip60", "y60", "mdd60"]]; rows = []
    for h in ("tepe20", "dip20", "tepe60", "dip60"):
        for ad in ("onceki", "tv"):
            fn = f"data/tv_oos_{h}_{ad}.pkl"
            if not os.path.exists(fn): continue
            o = pd.read_pickle(fn).merge(P, on=["tarih", "ticker"])
            for ev in (1, 2):
                for per, m in (("hepsi", o.tarih > "1900"), ("1997-2011", o.tarih < "2012-01-01"), ("2012-2026", o.tarih >= "2012-01-01")):
                    x = o[m & (o.evren == ev) & o.esik.notna()]; v = x.dropna(subset=[h]); S = v[v.sinyal]
                    rows.append(dict(hedef=h, evren=ev, donem=per, model=ad, auc=roc_auc_score(v[h], v.p), baz=100 * v[h].mean(), isabet=100 * S[h].mean(), sinyal=len(S),
                                     s_y60=100 * x[x.sinyal].y60.mean(), s_mdd20=100 * (x[x.sinyal].mdd60.dropna() <= -.2).mean()))
    R = pd.DataFrame(rows); R.to_csv("results/tv/hisse_karsilastirma.csv", index=False); print(R.round(3).to_string(index=False))
