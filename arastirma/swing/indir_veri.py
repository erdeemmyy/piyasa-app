"""Hisse evrenlerinin OHLCV verisini indirir -> data/evren1.pkl (endeks ETF'leri dahil), data/evren2.pkl."""
import os, sys, time, pandas as pd, yfinance as yf
os.makedirs("data", exist_ok=True)
sys.path.insert(0, os.path.join(os.environ.get("PF_PIYASA_DIR", "/mnt/project-files/piyasa-yonu"), "hisse"))
from evren import TICKERS as T1
from evren2 import SEKTOR2
T2 = [t for t in SEKTOR2 if t not in T1]
def indir(tickers, fn):
    out = {}
    for i in range(0, len(tickers), 40):
        ch = tickers[i:i+40]
        for k in range(4):
            df = yf.download(ch, start="1993-01-01", progress=False, auto_adjust=True, threads=True, group_by="ticker")
            if len(df): break
            time.sleep(10)
        for t in ch:
            try:
                d = df[t][["Open","High","Low","Close","Volume"]].dropna(how="all")
                if len(d) > 300: out[t] = d
            except Exception as e: print("yok", t, e)
        time.sleep(2)
    pan = pd.concat(out, axis=1); pan.index = pd.to_datetime(pan.index).tz_localize(None)
    pan.to_pickle(fn); print(fn, len(out), pan.index[0], pan.index[-1], flush=True)
indir(["SPY","QQQ","IWM","DIA","^VIX"] + T1, "data/evren1.pkl")
indir(T2, "data/evren2.pkl")
