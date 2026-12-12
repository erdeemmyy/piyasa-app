import os, sys, time, pandas as pd, yfinance as yf
os.makedirs("data", exist_ok=True)
sys.path.insert(0, "/mnt/project-files/piyasa-yonu/hisse")
from evren import TICKERS as T1
from evren2 import SEKTOR2
T = ["SPY", "QQQ"] + list(dict.fromkeys(list(T1) + list(SEKTOR2)))
out = {}
for i in range(0, len(T), 50):
    ch = T[i:i+50]
    for k in range(4):
        df = yf.download(ch, start=os.environ.get("FX_BASLA", "2019-01-01"), progress=False, auto_adjust=True, threads=True, group_by="ticker")
        if len(df): break
        time.sleep(10)
    for t in ch:
        try:
            d = df[t][["Open","High","Low","Close","Volume"]].dropna(how="all")
            if len(d) > 300: out[t] = d
        except Exception as e: print("yok", t, e)
    time.sleep(2)
pan = pd.concat(out, axis=1); pan.index = pd.to_datetime(pan.index).tz_localize(None)
pan.to_pickle("data/abd.pkl"); print(len(out), pan.index[0], pan.index[-1])
