"""Pozisyonlanma verisinin katkisi: ayni walk-forward duzeninde 'hepsi' (onceki model) ile 'hepsi + pozisyon' karsilastirmasi."""
import sys; sys.path.insert(0, "dip_tepe"); sys.path.insert(0, "hisse")
import numpy as np, pandas as pd, time
from fit import *; import poz, onceden_piyasa as OP, onceden_hisse as OH
mode = sys.argv[1]
D = pd.read_pickle("data/on_piyasa.pkl"); grp = pd.read_csv("data/on_grup.csv", index_col=0).iloc[:, 0].to_dict(); ix = pd.DatetimeIndex(D.tarih); c = D.set_index("tarih").fiyat
sv = pd.read_pickle("data/poz/sv_tablo.pkl"); P0 = pd.read_pickle("data/on_hisse_panel.pkl") if mode == "hisse" else None
L, PM = poz.aciga_satis_ozellik(sv, P0.ticker.unique() if P0 is not None else [])
Z = pd.concat([poz.cot_ozellik(ix), poz.marj_ozellik(ix, c), PM.reindex(ix, method="ffill", limit=7)], axis=1); Z.index = ix; ZF = list(Z.columns)
if mode == "piyasa":
    piv = D.attrs.get("donumler"); D2 = D.merge(Z.reset_index(names="tarih"), on="tarih", how="left"); D2.attrs["donumler"] = OP.hazirla()[0].attrs["donumler"]; D2.to_pickle("data/on_piyasa2.pkl")
    for k in ZF: grp[k] = "pozisyon"
    pd.Series(grp).to_csv("data/on_grup2.csv"); F = list(grp); rows = []; keep = {}
    cfg = [("hepsi + pozisyon", F), ("yalniz pozisyon", ZF), ("yalniz COT", [f for f in ZF if "cot" in f]), ("yalniz kredili islem", [f for f in ZF if "marj" in f])]
    for ad, fs in cfg:
        for H in OP.HS:
            for tur in ("tepe", "dip"):
                h = f"{tur}{H}"; o = OP.walkH(D2, fs, h, H, range(1997, 2027), "gbm"); r, oo = OP.degerlendir(o, D2, h, H, ad); rows.append(r); keep[(ad, h)] = oo
        pd.DataFrame(rows).to_csv("results/poz_piyasa.csv", index=False); pd.to_pickle(keep, "data/poz_piyasa_oos.pkl"); print(ad, flush=True)
else:
    P = P0.merge(Z.reset_index(names="tarih"), on="tarih", how="left").merge(L, on=["tarih", "ticker"], how="left"); pv = pd.read_pickle("data/on_hisse_donum.pkl"); P.to_pickle("data/on_hisse_panel2.pkl")
    print(P.shape, P.hs_svr.notna().mean().round(3), P[P.tarih >= "2011-01-01"].hs_svr.notna().mean().round(3), flush=True)
    LAB = {"tepe20", "tepe60", "dip20", "dip60", "bil20", "bil60", "y20", "y60", "mdd60", "mup60", "ticker", "evren", "tarih"}; F = [c_ for c_ in P.columns if c_ not in LAB]; rows = []; keep = {}; P1 = P[P.evren == 1]
    for H in OH.HS:
        for tur in ("tepe", "dip"):
            h = f"{tur}{H}"; t = time.time(); o = OH.walk2(P1, P, F, h, H, range(1997, 2027)); r, oo = OH.degerlendir(o, P, pv, h, H, "hepsi + pozisyon + aciga satis"); rows += r; keep[("poz", h)] = oo[["tarih", "ticker", "evren", "p", "esik", "sinyal"]]
            pd.DataFrame(rows).to_csv("results/poz_hisse.csv", index=False); pd.to_pickle(keep, "data/poz_hisse_oos.pkl"); print(h, round(time.time()-t), flush=True)
