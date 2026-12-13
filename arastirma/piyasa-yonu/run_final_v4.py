"""Surum 4 backtest: v3 ile yan yana (20 varlik) + ERKEN FIRSAT olay calismasi + bugunku durum.  python run_final_v4.py"""
import numpy as np, pandas as pd, warnings, pathlib
warnings.filterwarnings("ignore"); pd.set_option("display.width", 250)
from phantom_direction import data, features2 as F2, regime3 as R3, regime4 as R4, context as C, backtest as B, episodes as E
RES = pathlib.Path("results")
d = data.load("data"); y = d["yahoo"]; fred = d["fred"]
x = pd.read_csv("data/extra.csv", index_col=0, parse_dates=True); op = pd.read_csv("data/options.csv", index_col=0, parse_dates=True)
ctx = C.context(y, fred, d["news_sffed"]); puan = C.firsat_puani(ctx)
vixL = op["^VIX"].dropna(); irx = y["^IRX"].dropna()
KW = dict(gate=True, quality_exit=True, early_exit=False, min_puan=3)
JOBS = [("SPY", "S&P 500 (SPY)", "tasarim", y["SPY"], "2002-01-01", "2026-12-31", False), ("^GSPC", "S&P 500 1990-2001", "eski donem", x["^GSPC"], "1990-06-01", "2001-12-31", False)]
NM = {"QQQ": "Nasdaq 100", "IWM": "Russell 2000", "EFA": "Gelismis ulkeler", "EEM": "Gelisen ulkeler", "^GDAXI": "DAX", "^FTSE": "FTSE 100", "^N225": "Nikkei 225"}
JOBS += [(t, NM[t], "endeks", x[t], "1990-06-01", "2026-12-31", t in ("^GDAXI", "^FTSE", "^N225")) for t in NM]
JOBS += [(t, n, "sektor", y[t], "1990-06-01", "2026-12-31", False) for t, n in data.SECTORS.items()]

def v4(p, foreign=False):
    sh = lambda s: (op[s].shift(1) if foreign else op[s])
    return R4.run(p, sh("^VIX").reindex(p.index, method="ffill"), fred.BAA10Y, fred.T10Y3M, ctx, puan, sh("^VVIX"), sh("^VIX9D"), **KW)
def v3(p, foreign=False):
    return R3.run(p, (vixL.shift(1) if foreign else vixL).reindex(p.index, method="ffill"), fred.BAA10Y, fred.T10Y3M, use_fast=False, opp_exits_bear=False)
def perf(out, a, b):
    p = out.fiyat; ret = p.pct_change(); held = (1 - out.ayi.astype(float)).shift(2)
    c = (irx.reindex(ret.index, method="ffill") / 100 / 252).shift(1).fillna(0); a = max(pd.Timestamp(a), p.index[250])
    s = (held * ret + (1 - held) * c - held.diff().abs().fillna(0) * 5 / 1e4)[a:b].dropna(); ps = B.perf(s); sp = R3.spells(out.loc[a:b])
    return {"CAGR": ps["CAGR"], "MDD": ps["maks_dusus"], "Sharpe": ps["Sharpe"], "ayi_donem": len(sp), "karli": int((sp.fayda > 0).sum()) if len(sp) else 0,
            "islem": int(held[a:b].diff().abs().sum())}, B.perf(ret[a:b].dropna()), sp
rows, evs, sps, outs = [], [], [], {}
for name, label, grp, price, a, b, foreign in JOBS:
    p = price.dropna(); o4, o3 = v4(p, foreign), v3(p, foreign); outs[name] = o4
    r4, bh, sp4 = perf(o4, a, b); r3, _, _ = perf(o3, a, b)
    rows.append({"varlik": name, "ad": label, "grup": grp, **{f"v4_{k}": v for k, v in r4.items()}, **{f"v3_{k}": v for k, v in r3.items()},
                 "altut_CAGR": bh["CAGR"], "altut_MDD": bh["maks_dusus"], "altut_Sharpe": bh["Sharpe"]})
    sp4.insert(0, "varlik", name); sps.append(sp4)
    a2 = max(pd.Timestamp(a), pd.Timestamp("2007-06-01")); eps = E.drawdown_episodes(p[a2:b], 0.15)
    for flag in ("erken_firsat_bayrak", "firsat_bayrak"):
        ev = o4.index[o4[flag].values & (o4.index >= a2) & (o4.index <= b)]
        t = pd.DataFrame({"varlik": name, "grup": grp, "bayrak": flag, "tarih": ev, "puan": o4.puan.reindex(ev).values,
                          **{f"getiri_{h}g": F2.fwd_return(p, h).reindex(ev).values for h in (20, 60, 120, 250)}, "maxdusus_60g": F2.fwd_max_drawdown(p, 60).reindex(ev).values})
        lag, above = [], []
        for tt in ev:      # en yakin (sonraki 120 gun icinde biten veya onceki 120 gun icinde bitmis) dip
            c = eps[(eps.dip >= tt - pd.Timedelta(days=120)) & (eps.zirve <= tt)]
            if len(c):
                e = c.iloc[-1]; lag.append((tt - e.dip).days); above.append(p[tt] / p[e.dip] - 1)
            else: lag.append(np.nan); above.append(np.nan)
        t["dipten_gun"] = lag; t["dibin_ustu"] = above; evs.append(t)
R = pd.DataFrame(rows); R.to_csv(RES / "v4_ozet.csv", index=False); pd.concat(sps).to_csv(RES / "v4_ayi_donemleri.csv", index=False)
EV = pd.concat(evs, ignore_index=True); EV.to_csv(RES / "v4_firsat_olaylari.csv", index=False)
g = R.groupby("grup", sort=False)[["v4_CAGR", "v3_CAGR", "altut_CAGR", "v4_MDD", "v3_MDD", "altut_MDD", "v4_Sharpe", "v3_Sharpe", "altut_Sharpe"]].mean()
g2 = R.groupby("grup", sort=False)[["v4_ayi_donem", "v4_karli", "v3_ayi_donem", "v3_karli", "v4_islem", "v3_islem"]].sum()
print(g.round(3).to_string()); print(g2.to_string())
print(R[["varlik", "v4_CAGR", "v3_CAGR", "altut_CAGR", "v4_MDD", "v3_MDD", "altut_MDD", "v4_Sharpe", "v3_Sharpe", "altut_Sharpe", "v4_ayi_donem", "v4_karli"]].round(3).to_string(index=False))
EV["dip_sonrasi"] = EV.dipten_gun >= 0
st = EV.groupby(["bayrak", "grup"], sort=False).agg(olay=("tarih", "size"), r60=("getiri_60g", "mean"), r120=("getiri_120g", "mean"), kazanma120=("getiri_120g", lambda s: (s.dropna() > 0).mean()),
     mdd60=("maxdusus_60g", "mean"), dipten_gun_medyan=("dipten_gun", lambda s: s[s >= 0].median()), dibin_ustu=("dibin_ustu", lambda s: s[EV.loc[s.index, "dipten_gun"] >= 0].mean()), dip_oncesi_oran=("dipten_gun", lambda s: (s.dropna() < 0).mean()))
print(st.round(3).to_string()); st.to_csv(RES / "v4_erken_firsat_ozeti.csv")
st2 = EV[EV.bayrak == "erken_firsat_bayrak"].groupby("puan").agg(olay=("tarih", "size"), r60=("getiri_60g", "mean"), r120=("getiri_120g", "mean"), kazanma120=("getiri_120g", lambda s: (s.dropna() > 0).mean()), mdd60=("maxdusus_60g", "mean"))
print(st2.round(3).to_string()); st2.to_csv(RES / "v4_erken_firsat_puan.csv")
# S&P 500 donemleri (endeks 1990+)
full = v4(x["^GSPC"].dropna()["1989":]); pf = full.fiyat; er = []
for _, e in E.drawdown_episodes(pf["1990":], 0.10).iterrows():
    rec = {"zirve": e.zirve.date(), "dip": e.dip.date(), "dusus": e.dusus}
    w = full.ayi[e.zirve:e.dip]; on = w[w]
    if len(on):
        t = on.index[0]; rec.update(ayi_ilk=t.date(), ayi_aninda=pf[t] / pf[e.zirve] - 1)
    for flag, tag in (("erken_firsat_bayrak", "erken"), ("firsat_bayrak", "teyitli")):
        fo = full[flag][e.dip:e.dip + pd.Timedelta(days=120)]; fo = fo[fo]
        if len(fo):
            t = fo.index[0]; rec.update({f"{tag}_tarih": t.date(), f"{tag}_dipten_gun": (t - e.dip).days, f"{tag}_dibin_ustu": pf[t] / pf[e.dip] - 1, f"{tag}_puan": int(full.puan[t])})
        rec[f"{tag}_dip_oncesi"] = int(full[flag][e.zirve:e.dip - pd.Timedelta(days=1)].sum())
    er.append(rec)
ER = pd.DataFrame(er); ER.to_csv(RES / "v4_dusus_donemleri_SP500.csv", index=False); print(ER.round(3).to_string(index=False))
print(R3.spells(outs["SPY"]["2002":]).round(3).to_string(index=False))
full[["fiyat", "durum", "neden", "firsat_bayrak", "erken_firsat_bayrak", "sok_bayrak", "puan", "makro_kapi"]].to_csv(RES / "v4_sinyaller_SP500.csv")
pd.to_pickle({"outs": outs, "full": full}, RES / "v4.pkl")
