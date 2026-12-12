"""Olay çalışması: geçmiş kırılımlardan sonraki 20/60 günlük getiri (SPY'ye göre)."""
import sys; sys.path.insert(0, ".")
import numpy as np, pandas as pd
from formasyon import bull_patterns, teyit_gostergeleri
pan = pd.read_pickle("data/abd.pkl")
spy = pan["SPY"]["Close"].dropna()
rows, base = [], []
T = [t for t in pan.columns.get_level_values(0).unique() if t not in ("SPY", "QQQ")]
for n, t in enumerate(T):
    df = pan[t].dropna()
    if len(df) < 400: continue
    c = df["Close"]
    s = spy.reindex(df.index).ffill()
    # temel oran: her 20 günde bir rastgele gün
    for i in range(260, len(df) - 60, 20):
        base.append(dict(t=t, r20=c.iloc[i+20]/c.iloc[i]-1-(s.iloc[i+20]/s.iloc[i]-1),
                         r60=c.iloc[i+60]/c.iloc[i]-1-(s.iloc[i+60]/s.iloc[i]-1)))
    for p in bull_patterns(df):
        k = p["kirilim_idx"]
        if k is None or k < 260 or k + 60 >= len(df): continue
        g = teyit_gostergeleri(df, k, s)
        stop = p.get("stop", p.get("kulp_dip", p["dip_fiyat"]))
        px = c.iloc[k]
        fw = c.iloc[k+1:k+61]
        hit_stop = (df["Low"].iloc[k+1:k+61] < stop).idxmax() if (df["Low"].iloc[k+1:k+61] < stop).any() else None
        hit_tgt = (df["High"].iloc[k+1:k+61] >= p["hedef"]).idxmax() if (df["High"].iloc[k+1:k+61] >= p["hedef"]).any() else None
        rows.append(dict(t=t, tip=p["tip"], tarih=df.index[k], **g,
                         potansiyel=p["hedef"]/px-1, risk=1-stop/px,
                         r20=c.iloc[k+20]/px-1-(s.iloc[k+20]/s.iloc[k]-1),
                         r60=c.iloc[k+60]/px-1-(s.iloc[k+60]/s.iloc[k]-1),
                         ham60=c.iloc[k+60]/px-1,
                         hedef_once=(hit_tgt is not None and (hit_stop is None or hit_tgt < hit_stop)),
                         stop_once=(hit_stop is not None and (hit_tgt is None or hit_stop <= hit_tgt))))
    if n % 50 == 0: print(n, len(rows), flush=True)
r = pd.DataFrame(rows); b = pd.DataFrame(base)
r.to_csv("olaylar.csv", index=False); b.to_csv("taban.csv", index=False)
print("olay", len(r), "taban", len(b))
