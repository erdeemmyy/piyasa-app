"""Endeks (^GSPC, SPY) ve iki hisse evreninin 1990'dan bugune gunluk verisini indirir."""
import sys, time, pathlib, pandas as pd, yfinance as yf
ROOT = pathlib.Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT / "hisse"))
from evren import TICKERS; from evren2 import SEKTOR2
def evren(T, fn):
    out = {}
    for i in range(0, len(T), 45):
        ch = T[i:i+45]
        for k in range(2):
            df = yf.download(ch, start="1990-01-01", progress=False, auto_adjust=True, threads=True, group_by="ticker")
            if len(df): break
            time.sleep(5)
        for t in ch:
            try:
                d = df[t][["Open", "High", "Low", "Close", "Volume"]].dropna(how="all")
                if len(d) > 300: out[t] = d
            except Exception: pass
        time.sleep(1)
    if len(out) < 0.8*len(T): raise RuntimeError(f"indirme eksik: {len(out)}/{len(T)}")
    pan = pd.concat(out, axis=1); pan.index = pd.to_datetime(pan.index).tz_localize(None); pan.to_pickle(ROOT / "data" / fn); return len(out)
if __name__ == "__main__":
    print(evren(TICKERS, "hisse_ohlcv_1990.pkl"), evren(list(SEKTOR2), "hisse2_ohlcv.pkl"))
    g = yf.download(["^GSPC", "SPY"], start="1989-01-01", progress=False, auto_adjust=True, group_by="ticker"); g.index = pd.to_datetime(g.index).tz_localize(None)
    if len(g["^GSPC"].dropna()) < 9000: raise RuntimeError("endeks indirilemedi")
    g.to_pickle(ROOT / "data" / "endeks_ohlcv.pkl"); print(g.index[-1].date())
