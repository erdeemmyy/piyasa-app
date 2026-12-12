"""Bugün kırılıma yakın veya yeni kırmış long (boğa) ve short (ayı) formasyonları.
Kullanım: python tara_ls.py [veri.pkl] -> bugun_long_short.csv, bugun_ls_pat.pkl"""
import sys, os; sys.path.insert(0, os.environ.get("FX_KOD", "."))
import numpy as np, pandas as pd
from formasyon import bull_patterns, bear_patterns, teyit_gostergeleri
VERI = sys.argv[1] if len(sys.argv) > 1 else "data/abd.pkl"
REJIM = os.environ.get("PF_REJIM", "/mnt/project-files/piyasa-yonu/results/v4_sinyaller_SP500.csv")
pan = pd.read_pickle(VERI)
spy = pan["SPY"]["Close"].dropna()
rejim = pd.read_csv(REJIM).iloc[-1]["durum"]
rows, pats = [], []
for t in [t for t in pan.columns.get_level_values(0).unique() if t not in ("SPY", "QQQ")]:
    df = pan[t].dropna()
    if len(df) < 300 or df.index[-1] != spy.index[-1]: continue
    n = len(df) - 1; px = df["Close"].iloc[-1]
    s = spy.reindex(df.index).ffill()
    for p in bull_patterns(df) + bear_patterns(df):
        short = p.get("yon") == "short"
        k, lvl = p["kirilim_idx"], p["kenar"]
        uz = (px - lvl) / lvl if short else (lvl - px) / lvl      # kırılıma uzaklık
        if p["durum"] == "oluşuyor":
            if not (0 <= uz <= 0.05) or n - p["sag"] > 60: continue
            durum = "kırılıma yakın"
        else:
            if n - k > 10 or uz > 0 or uz < -0.08: continue
            durum = "bugün kırdı" if n == k else f"{n - k} gün önce kırdı"
        stop = p.get("stop", p.get("kulp_dip", p.get("dip_fiyat")))
        pot = (p["hedef"] / px - 1) * (-1 if short else 1)
        risk = (stop / px - 1) * (1 if short else -1)
        g = teyit_gostergeleri(df, n, s)
        rows.append(dict(yon="SHORT" if short else "LONG", hisse=t, formasyon=p["tip"], durum=durum,
                         fiyat=round(px, 2), kirilim=round(lvl, 2), hedef=round(p["hedef"], 2),
                         potansiyel=round(pot, 3), stop=round(stop, 2), risk=round(risk, 3),
                         odul_risk=round(pot / max(risk, 1e-6), 2), basla=str(df.index[p["sol"]].date()),
                         **{k_: round(v, 3) for k_, v in g.items()}))
        pats.append((t, p))
r = pd.DataFrame(rows)
r["_i"] = range(len(r))
r = r.sort_values("basla").drop_duplicates(["hisse", "formasyon"], keep="last")
rk = lambda x, asc=True: x.rank(pct=True, ascending=asc)
out = []
for yon, g in r.groupby("yon"):
    up = yon == "LONG"
    g = g.copy()
    g["puan"] = (100 * (rk(g.getiri_6a, up) + rk(g.trend_sablonu, up) + rk(g.zirve_orani, up)
                        + rk(g.odul_risk.clip(upper=5))) / 4).round(0)
    out.append(g.sort_values("puan", ascending=False))
r = pd.concat(out)
r.insert(0, "rejim", rejim)
r.drop(columns="_i").to_csv("bugun_long_short.csv", index=False)
pd.to_pickle([pats[i] for i in r["_i"]], "bugun_ls_pat.pkl")
pd.set_option("display.width", 250)
print("rejim", rejim, "| long", (r.yon == "LONG").sum(), "short", (r.yon == "SHORT").sum())
print(r[["yon","hisse","formasyon","durum","fiyat","kirilim","hedef","potansiyel","stop","risk","trend_sablonu","getiri_6a","puan"]].to_string())
