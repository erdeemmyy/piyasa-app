"""Short olay çalışması: ikili tepe / OBO kırılımlarından sonra 20/60 günlük getiri,
aynı rejimdeki rastgele günlerle karşılaştırma (short için düşük getiri iyidir)."""
import sys, os; sys.path.insert(0, os.environ.get("FX_KOD", "."))
import numpy as np, pandas as pd
from formasyon import bear_patterns, teyit_gostergeleri
VERI = sys.argv[1] if len(sys.argv) > 1 else "data/abd.pkl"
REJIM = os.environ.get("PF_REJIM", "/mnt/project-files/piyasa-yonu/results/v4_sinyaller_SP500.csv")
pan = pd.read_pickle(VERI)
spy = pan["SPY"]["Close"].dropna()
rj = pd.read_csv(REJIM, parse_dates=["Date"]).set_index("Date")["durum"].shift(1)
rows = []
for t in [t for t in pan.columns.get_level_values(0).unique() if t not in ("SPY", "QQQ")]:
    df = pan[t].dropna()
    if len(df) < 400: continue
    c = df["Close"]; s = spy.reindex(df.index).ffill()
    for p in bear_patterns(df):
        k = p["kirilim_idx"]
        if k is None or k < 260 or k + 60 >= len(df): continue
        d = df.index[k]; px = c.iloc[k]
        r_ = rj.asof(d)
        g = teyit_gostergeleri(df, k, s)
        lo60 = df["Low"].iloc[k+1:k+61]; hi60 = df["High"].iloc[k+1:k+61]
        ts = (hi60 > p["stop"]).idxmax() if (hi60 > p["stop"]).any() else None
        tt = (lo60 <= p["hedef"]).idxmax() if (lo60 <= p["hedef"]).any() else None
        rows.append(dict(t=t, tip=p["tip"], tarih=d, rejim=r_ if isinstance(r_, str) else "YOK", **g,
                         ham20=c.iloc[k+20]/px-1, ham60=c.iloc[k+60]/px-1,
                         r60=c.iloc[k+60]/px-1-(s.iloc[k+60]/s.iloc[k]-1),
                         hedef_once=tt is not None and (ts is None or tt < ts)))
r = pd.DataFrame(rows).drop_duplicates(["t", "tip", "tarih"])
r.to_csv("olaylar_short.csv", index=False); print(len(r))
