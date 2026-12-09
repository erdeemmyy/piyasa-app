"""Veri katmani: ucretsiz kaynaklardan gunluk veri indirir ve data/ klasorune CSV olarak onbellekler.

Kaynaklar
- Yahoo Finance (yfinance): SPY, sektor ETF'leri, VIX, VIX3M, petrol, dolar endeksi, faizler, bakir, altin, HYG/IEF...
- FRED (anahtarsiz CSV ucu): getiri egrisi (T10Y2Y, T10Y3M), genis dolar endeksi, NFCI
- CNN Fear & Greed gecmisi: github.com/whit3rabbit/fear-greed-data (2011'den bugune, gunluk guncellenir)
- San Francisco Fed Gunluk Haber Duygu Endeksi (1980'den bugune; ABD gazetelerindeki ekonomi haberleri)
- GDELT DOC 2.0: sektor bazli gunluk haber tonu (scripts/fetch_gdelt.py ile indirilir; istege bagli)
"""
from __future__ import annotations
import io, json, pathlib
import pandas as pd
import requests

SECTORS = {
    "XLK": "Teknoloji", "XLF": "Finans", "XLE": "Enerji", "XLV": "Saglik", "XLI": "Sanayi",
    "XLY": "Tuketici (dongusel)", "XLP": "Tuketici (temel)", "XLU": "Kamu hizmetleri",
    "XLB": "Hammadde", "XLRE": "Gayrimenkul", "XLC": "Iletisim",
}
MARKET = "SPY"
YAHOO = [MARKET, *SECTORS, "RSP", "IWM", "HYG", "IEF", "TLT", "LQD",
         "^VIX", "^VIX3M", "^SKEW", "CL=F", "BZ=F", "DX-Y.NYB", "^TNX", "^IRX", "GC=F", "HG=F"]
FRED = ["T10Y2Y", "T10Y3M", "BAA10Y", "DCOILBRENTEU", "DGS10", "DTB3", "CPIAUCSL", "UNRATE"]
SFFED_URL = "https://www.frbsf.org/wp-content/uploads/news_sentiment_data.xlsx"
FG_URL = "https://raw.githubusercontent.com/whit3rabbit/fear-greed-data/main/fear-greed.csv"


def download_yahoo(start="1993-01-01") -> pd.DataFrame:
    import yfinance as yf
    frames = {}
    for t in YAHOO:
        df = yf.download(t, start=start, progress=False, auto_adjust=True, threads=False)
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        frames[t] = df["Close"]
    out = pd.DataFrame(frames)
    out.index = pd.to_datetime(out.index).tz_localize(None)
    return out


OPTIONS = ["^VIX", "^VIX3M", "^VIX9D", "^VVIX", "^SKEW", "^MOVE"]


def download_options(start="1990-01-01") -> pd.DataFrame:
    """Opsiyon piyasasi gostergeleri (Yahoo): VIX, VIX3M, VIX9D, VVIX, SKEW, MOVE."""
    import yfinance as yf
    fr = {}
    for t in OPTIONS:
        df = yf.download(t, start=start, progress=False, auto_adjust=True, threads=False)
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        fr[t] = df["Close"]
    out = pd.DataFrame(fr); out.index = pd.to_datetime(out.index).tz_localize(None)
    return out


def download_fred() -> pd.DataFrame:
    cols = {}
    for sid in FRED:
        r = requests.get(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}", timeout=60)
        r.raise_for_status()
        df = pd.read_csv(io.StringIO(r.text))
        df.columns = ["date", sid]
        s = pd.to_numeric(df[sid], errors="coerce")
        s.index = pd.to_datetime(df["date"])
        cols[sid] = s.dropna()
    return pd.DataFrame(cols)


def download_fear_greed() -> pd.Series:
    r = requests.get(FG_URL, timeout=60)
    r.raise_for_status()
    df = pd.read_csv(io.StringIO(r.text))
    s = pd.to_numeric(df["Fear Greed"], errors="coerce")
    s.index = pd.to_datetime(df["Date"])
    return s[~s.index.duplicated(keep="first")].dropna().sort_index().rename("FG")


def download_sffed_news() -> pd.Series:
    r = requests.get(SFFED_URL, timeout=60)
    r.raise_for_status()
    df = pd.read_excel(io.BytesIO(r.content), sheet_name="Data")
    s = pd.Series(df.iloc[:, 1].values, index=pd.to_datetime(df.iloc[:, 0])).dropna()
    return s.rename("sffed_news")


def load_gdelt(folder) -> pd.DataFrame:
    """fetch_gdelt.py ciktilarini (ton + hacim) tek tabloya cevirir. Sutunlar: <ad>_tone, <ad>_vol (UTC gunu)."""
    folder = pathlib.Path(folder)
    cols = {}
    for f in sorted(folder.glob("*_timeline*.json")):
        name, mode = f.stem.rsplit("_", 1)
        d = json.loads(f.read_text())
        if not d.get("timeline"):
            continue
        rows = d["timeline"][0]["data"]
        s = pd.Series({pd.to_datetime(r["date"][:8]): float(r["value"]) for r in rows})
        cols[f"{name}_{'tone' if mode == 'timelinetone' else 'vol'}"] = s
    return pd.DataFrame(cols).sort_index()


def refresh(data_dir="data", gdelt_dir=None):
    d = pathlib.Path(data_dir); d.mkdir(exist_ok=True)
    download_yahoo().to_csv(d / "yahoo.csv")
    download_fred().to_csv(d / "fred.csv")
    download_options().to_csv(d / "options.csv")
    download_fear_greed().to_csv(d / "fear_greed.csv")
    download_sffed_news().to_csv(d / "news_sffed.csv")
    if gdelt_dir and any(pathlib.Path(gdelt_dir).glob("*_timeline*.json")):
        load_gdelt(gdelt_dir).to_csv(d / "news_gdelt.csv")


def load(data_dir="data") -> dict:
    d = pathlib.Path(data_dir)
    rd = lambda n: pd.read_csv(d / n, index_col=0, parse_dates=True)
    out = {"yahoo": rd("yahoo.csv"), "fred": rd("fred.csv"), "fg": rd("fear_greed.csv")["FG"]}
    out["options"] = rd("options.csv") if (d / "options.csv").exists() else None
    out["news_sffed"] = rd("news_sffed.csv")["sffed_news"]
    out["news_gdelt"] = rd("news_gdelt.csv") if (d / "news_gdelt.csv").exists() else None
    return out
