import sys, time, pandas as pd, yfinance as yf
sys.path.insert(0, "hisse"); from evren import TICKERS
out = {}
for i in range(0, len(TICKERS), 40):
    ch = TICKERS[i:i+40]
    for k in range(3):
        df = yf.download(ch, start="1999-01-01", progress=False, auto_adjust=True, threads=True, group_by="ticker")
        if len(df): break
        time.sleep(5)
    for t in ch:
        try:
            d = df[t][["Open","High","Low","Close","Volume"]].dropna(how="all")
            if len(d) > 300: out[t] = d
        except Exception as e: print("yok", t, e)
    time.sleep(1)
pan = pd.concat(out, axis=1); pan.index = pd.to_datetime(pan.index).tz_localize(None)
pan.to_parquet("data/hisse_ohlcv.parquet") if False else pan.to_pickle("data/hisse_ohlcv.pkl")
print(len(out), pan.index[0], pan.index[-1]); print([t for t in TICKERS if t not in out])
