"""Bugün kırılıma yakın veya yeni kırmış boğa formasyonları."""
import sys; sys.path.insert(0, ".")
import numpy as np, pandas as pd
from formasyon import bull_patterns, teyit_gostergeleri
pan = pd.read_pickle("data/abd.pkl")
spy = pan["SPY"]["Close"].dropna()
rows, keep = [], {}
for t in [t for t in pan.columns.get_level_values(0).unique() if t not in ("SPY", "QQQ")]:
    df = pan[t].dropna()
    if len(df) < 300 or df.index[-1] != spy.index[-1]: continue
    n = len(df) - 1; px = df["Close"].iloc[-1]
    s = spy.reindex(df.index).ffill()
    for p in bull_patterns(df):
        k = p["kirilim_idx"]
        lvl = p["kenar"]
        if p["durum"] == "oluşuyor":
            if not (0 <= (lvl - px) / lvl <= 0.05): continue
            if n - p["sag"] > 60: continue
            durum = "kırılıma yakın"
        else:
            if n - k > 10 or px < lvl or px > lvl * 1.08: continue
            durum = f"kırdı ({n - k} gün önce)"
        stop = p.get("stop", p.get("kulp_dip", p["dip_fiyat"]))
        g = teyit_gostergeleri(df, n, s)
        key = (t, p["tip"])
        rows.append(dict(hisse=t, formasyon=p["tip"], durum=durum, fiyat=round(px, 2),
                         kirilim_seviyesi=round(lvl, 2), hedef=round(p["hedef"], 2),
                         potansiyel=round(p["hedef"] / px - 1, 3), stop=round(stop, 2),
                         risk=round(1 - stop / px, 3), odul_risk=round((p["hedef"] / px - 1) / max(1e-6, 1 - stop / px), 2),
                         basla=str(df.index[p["sol"]].date()), **{k_: round(v, 3) for k_, v in g.items()}))
        keep[len(rows) - 1] = (t, p)
r = pd.DataFrame(rows)
r = r.sort_values(["hisse", "formasyon", "basla"]).drop_duplicates(["hisse", "formasyon"], keep="last")
# Puan: kanıtı en az zayıf olan teyitler (0-100). Ağırlıklar eşit, ayarlanmadı.
rk = lambda x, asc=True: x.rank(pct=True, ascending=asc)
r["puan"] = (100 * (rk(r.getiri_6a) + rk(r.trend_sablonu) + rk(r.hacim_kuruma, asc=False)
                    + rk(r.zirve_orani) + rk(r.odul_risk.clip(upper=5))) / 5).round(0)
r = r.sort_values("puan", ascending=False)
r.to_csv("bugun.csv", index=False)
pd.to_pickle({i: keep[i] for i in r.index}, "bugun_pat.pkl")
pd.set_option("display.width", 250)
print(len(r)); print(r.drop(columns=["basla"]).head(30).to_string())
