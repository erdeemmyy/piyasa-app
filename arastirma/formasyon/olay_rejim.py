"""Olay çalışması, piyasa durumuna göre: geçmiş kırılımlar ve aynı durumdaki rastgele günler."""
import sys, os; sys.path.insert(0, os.environ.get("FX_KOD", "."))
import numpy as np, pandas as pd
from formasyon import bull_patterns, teyit_gostergeleri
VERI = sys.argv[1] if len(sys.argv) > 1 else "data/abd_uzun.pkl"
REJIM = os.environ.get("PF_REJIM", "/mnt/project-files/piyasa-yonu/results/v4_sinyaller_SP500.csv")
pan = pd.read_pickle(VERI)
spy = pan["SPY"]["Close"].dropna()
rj = pd.read_csv(REJIM, parse_dates=["Date"]).set_index("Date")["durum"]
rj = rj.shift(1)                                   # bir gün gecikmeli: sinyal ertesi gün bilinir
spy200 = spy > spy.rolling(200).mean()
spy6a = spy.pct_change(126)

def piyasa(d):
    r = rj.asof(d)
    return dict(rejim=r if isinstance(r, str) else "YOK",
                spy_200_ustu=bool(spy200.asof(d)),
                spy_6a=float(spy6a.asof(d)))

rows, base = [], []
T = [t for t in pan.columns.get_level_values(0).unique() if t not in ("SPY", "QQQ")]
for n, t in enumerate(T):
    df = pan[t].dropna()
    if len(df) < 400: continue
    c = df["Close"]; s = spy.reindex(df.index).ffill()
    for i in range(260, len(df) - 60, 10):
        d = df.index[i]
        base.append(dict(t=t, tarih=d, **piyasa(d),
                         ham60=c.iloc[i+60]/c.iloc[i]-1,
                         r60=c.iloc[i+60]/c.iloc[i]-1-(s.iloc[i+60]/s.iloc[i]-1),
                         ham20=c.iloc[i+20]/c.iloc[i]-1))
    for p in bull_patterns(df):
        k = p["kirilim_idx"]
        if k is None or k < 260 or k + 60 >= len(df): continue
        d = df.index[k]; px = c.iloc[k]
        g = teyit_gostergeleri(df, k, s)
        rows.append(dict(t=t, tip=p["tip"], tarih=d, **piyasa(d), **g,
                         potansiyel=p["hedef"]/px-1,
                         ham20=c.iloc[k+20]/px-1, ham60=c.iloc[k+60]/px-1,
                         r20=c.iloc[k+20]/px-1-(s.iloc[k+20]/s.iloc[k]-1),
                         r60=c.iloc[k+60]/px-1-(s.iloc[k+60]/s.iloc[k]-1),
                         hedef_60=bool((df["High"].iloc[k+1:k+61] >= p["hedef"]).any())))
    if n % 60 == 0: print(n, len(rows), flush=True)
r = pd.DataFrame(rows).drop_duplicates(["t", "tip", "tarih"]); b = pd.DataFrame(base)
r.to_csv("olaylar_rejim.csv", index=False); b.to_csv("taban_rejim.csv", index=False)
print("olay", len(r), "taban", len(b))
