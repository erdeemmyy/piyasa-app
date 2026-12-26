import numpy as np, pandas as pd, warnings
warnings.filterwarnings("ignore"); pd.set_option("display.width", 250)
from phantom_direction import data, features2 as F2, regime3 as R3, regime4 as R4, context as C, backtest as B
d = data.load("data"); y = d["yahoo"]; fred = d["fred"]
x = pd.read_csv("data/extra.csv", index_col=0, parse_dates=True); op = pd.read_csv("data/options.csv", index_col=0, parse_dates=True)
ctx = C.context(y, fred, d["news_sffed"]); puan = C.firsat_puani(ctx)
vixL = op["^VIX"].dropna(); irx = y["^IRX"].dropna()
JOBS = [("SPY", "tasarim", y["SPY"], "2002-01-01", "2026-12-31", False), ("^GSPC", "eski", x["^GSPC"], "1990-06-01", "2001-12-31", False)]
JOBS += [(t, "endeks", x[t], "1990-06-01", "2026-12-31", t in ("^GDAXI", "^FTSE", "^N225")) for t in ("QQQ", "IWM", "EFA", "EEM", "^GDAXI", "^FTSE", "^N225")]
JOBS += [(t, "sektor", y[t], "1990-06-01", "2026-12-31", False) for t in data.SECTORS]
VAR = {"kapi+cikis3": dict(gate=True, quality_exit=True, min_puan=3), "kapi+cikis3+erken": dict(gate=True, quality_exit=True, early_exit=True, min_puan=3), "v3": None, "kapi": dict(gate=True, quality_exit=False), "cikis": dict(gate=False, quality_exit=True),
       "kapi+cikis": dict(gate=True, quality_exit=True), "kapi+cikis+erken": dict(gate=True, quality_exit=True, early_exit=True),
       "cikis+erken": dict(gate=False, quality_exit=True, early_exit=True)}
def perf(out, a, b):
    p = out.fiyat; ret = p.pct_change(); held = (1 - out.ayi.astype(float)).shift(2)
    c = (irx.reindex(ret.index, method="ffill") / 100 / 252).shift(1).fillna(0)
    a = max(pd.Timestamp(a), p.index[250])
    s = (held * ret + (1 - held) * c - held.diff().abs().fillna(0) * 5 / 1e4)[a:b].dropna()
    pb = B.perf(ret[a:b].dropna()); ps = B.perf(s); sp = R3.spells(out.loc[a:b])
    return {"CAGR": ps["CAGR"], "CAGR_fark": ps["CAGR"] - pb["CAGR"], "MDD": ps["maks_dusus"], "MDD_altut": pb["maks_dusus"], "Sharpe": ps["Sharpe"], "Sharpe_altut": pb["Sharpe"],
            "ayi_donem": len(sp), "karli": int((sp.fayda > 0).sum()) if len(sp) else 0, "piyasada": held[a:b].mean()}
rows = []
for name, grp, price, a, b, foreign in JOBS:
    p = price.dropna(); v = (vixL.shift(1) if foreign else vixL).reindex(p.index, method="ffill")
    sh = lambda s: (op[s].shift(1) if foreign else op[s])
    for vn, kw in VAR.items():
        o = R3.run(p, v, fred.BAA10Y, fred.T10Y3M, use_fast=False, opp_exits_bear=False) if kw is None else R4.run(p, v, fred.BAA10Y, fred.T10Y3M, ctx, puan, sh("^VVIX"), sh("^VIX9D"), **kw)
        rows.append({"varlik": name, "grup": grp, "surum": vn, **perf(o, a, b)})
R = pd.DataFrame(rows); R.to_csv("results/v4_varyantlar.csv", index=False)
g = R.groupby(["grup", "surum"], sort=False).agg(CAGR_fark=("CAGR_fark", "mean"), MDD=("MDD", "mean"), MDD_altut=("MDD_altut", "mean"), Sharpe=("Sharpe", "mean"), Sharpe_altut=("Sharpe_altut", "mean"), ayi_donem=("ayi_donem", "sum"), karli=("karli", "sum"), piyasada=("piyasada", "mean"))
print(g.round(3).to_string())
