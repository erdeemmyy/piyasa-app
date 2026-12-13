"""Veri yukleme: Yahoo OHLCV paneli (pickle) ve sektor ETF kapanislari."""
import os, sys
import pandas as pd

PY_DIR = os.environ.get("PF_PIYASA_DIR", "/mnt/project-files/piyasa-yonu")
SEKTOR_ETF = ["XLK", "XLF", "XLE", "XLV", "XLI", "XLY", "XLP", "XLU", "XLB", "XLRE", "XLC"]


def sektor_haritasi():
    """Hisse -> sektor ETF (piyasa-yonu/hisse/evren*.py)."""
    sys.path.insert(0, os.path.join(PY_DIR, "hisse"))
    from evren import SEKTOR
    from evren2 import SEKTOR2
    m = dict(SEKTOR2); m.update(SEKTOR)
    return m


def panel_yukle(yol):
    """MultiIndex sutunlu (ticker, alan) pickle -> {'Open': df, 'High': df, ...} genis tablolar."""
    pan = pd.read_pickle(yol)
    out = {}
    for alan in ["Open", "High", "Low", "Close", "Volume"]:
        df = pan.xs(alan, axis=1, level=1)
        out[alan] = df.sort_index()
    return out


def indir(tickers, start="1993-01-01"):
    """Yahoo'dan duzeltilmis OHLCV indirir (yfinance). Uygulamada lisansli kaynakla degistirilmeli."""
    import yfinance as yf, time
    parcalar = {}
    for i in range(0, len(tickers), 40):
        ch = tickers[i:i + 40]
        for _ in range(4):
            df = yf.download(ch, start=start, progress=False, auto_adjust=True, threads=True, group_by="ticker")
            if len(df):
                break
            time.sleep(10)
        for t in ch:
            try:
                d = df[t][["Open", "High", "Low", "Close", "Volume"]].dropna(how="all")
                if len(d) > 300:
                    parcalar[t] = d
            except Exception:
                pass
    pan = pd.concat(parcalar, axis=1)
    pan.index = pd.to_datetime(pan.index).tz_localize(None)
    return pan


def sektor_kapanis():
    """Sektor ETF ve SPY kapanislari (piyasa-yonu/data/yahoo.csv)."""
    y = pd.read_csv(os.path.join(PY_DIR, "data", "yahoo.csv"), index_col=0, parse_dates=True)
    return y[["SPY"] + [s for s in SEKTOR_ETF if s in y.columns]]


def piyasa_durumu():
    """Piyasa yonu algoritmasi (v4) gunluk durumu: NORMAL / AYI / FIRSAT."""
    yol = os.path.join(PY_DIR, "results", "v4_sinyaller_SP500.csv")
    if not os.path.exists(yol):
        return None
    return pd.read_csv(yol, index_col=0, parse_dates=True)["durum"]
