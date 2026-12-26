import sys; sys.path.insert(0, "dip_tepe"); sys.path.insert(0, "hisse")
import pandas as pd, numpy as np
from fit import *; import piyasa as PY
D = pd.read_pickle("data/dt_piyasa.pkl"); grp = pd.read_csv("data/dt_grup.csv", index_col=0).iloc[:, 0]; F = list(grp.index); rows = []
piv = __import__("etiket").etiketle(D.set_index("tarih").fiyat, PY.THR, PY.W, PY.TOL).attrs["donumler"]; D.attrs["donumler"] = piv
cfg = [("hepsi", F)] + [("yalniz " + g, [f for f in F if grp[f] == g]) for g in grp.unique()] + [("hepsi - " + g, [f for f in F if grp[f] != g]) for g in grp.unique()]
for ad, fs in cfg:
    for hedef in ("dip", "tepe"):
        o = walk(D, fs, hedef, range(1997, 2027), "gbm", leaf=30); r, _ = PY.degerlendir(o, D, hedef, 0.95, ad); r["n_ozellik"] = len(fs); rows.append(r)
        pd.DataFrame(rows).to_csv("results/dt_piyasa_grup.csv", index=False)
R = pd.DataFrame(rows); print(R[["model", "hedef", "n_ozellik", "auc", "isabet", "yakalanan", "donum", "s_y20", "s_y60", "s_mdd60"]].round(2).to_string(index=False))
