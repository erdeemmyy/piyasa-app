"""Algoritma araştırma verisi (Yahoo). ABD ve BIST ayrı; önbellek engine/algoritma/veri/ (depoya girmez, .gitignore).

ABD:  ^GSPC (1990+), SPY, ^VIX ve izleme listesindeki hisseler (wl_list.WL), günlük OHLCV, temettü/bölünme düzeltmeli.
BIST: XU100.IS ve bist_kod evrenindeki hisseler; bist_kod/bist/veri.py'nin temizleme ve USD çevirisi aynen kullanılır
      (Yahoo .IS bölünme hataları düzeltilir; bütün fiyatlar USDTRY ile USD'ye çevrilir, testler 2006+).
Motor dosyalarına yazmaz; yalnızca okur."""
import os, sys, time
import numpy as np, pandas as pd

BURA = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(BURA)
VERI = os.environ.get("ALGO_VERI", os.path.join(BURA, "veri"))
OHLCV = ["Open", "High", "Low", "Close", "Volume"]


def _yf(tickers, start, auto_adjust=True):
    import yfinance as yf
    out = {}
    for i in range(0, len(tickers), 40):
        ch = tickers[i:i + 40]; df = None
        for _ in range(4):
            try:
                df = yf.download(ch, start=start, progress=False, auto_adjust=auto_adjust, threads=True, group_by="ticker")
                if len(df): break
            except Exception:
                pass
            time.sleep(5)
        for t in ch:
            try:
                d = df[t][OHLCV].dropna(subset=["Close"])
                if len(d) > 250: out[t] = d.astype(float)
            except Exception:
                pass
    return out


def abd(yenile=False):
    """Döner: dict(endeks=DataFrame (^GSPC), vix=Series, hisse={t: DataFrame})."""
    fn = os.path.join(VERI, "abd.pkl")
    if os.path.exists(fn) and not yenile: return pd.read_pickle(fn)
    sys.path.insert(0, ENG); from wl_list import WL
    ETF = {"DRAM", "NASA", "ARKK", "ARKG", "GLD", "CBRS", "TSAT"}
    D = _yf(["^GSPC", "^VIX", "SPY"], "1990-01-01")
    H = _yf([t for t in dict.fromkeys(WL) if t not in ETF], "2000-01-01")
    X = dict(endeks=D["^GSPC"], vix=D["^VIX"].Close, spy=D.get("SPY"), hisse=H)
    os.makedirs(VERI, exist_ok=True); pd.to_pickle(X, fn); return X


def bist(yenile=False):
    """Döner: dict(endeks=DataFrame (XU100, USD), hisse={t: DataFrame USD}). Temizleme bist_kod/bist/veri.py ile."""
    fn = os.path.join(VERI, "bist.pkl")
    if os.path.exists(fn) and not yenile: return pd.read_pickle(fn)
    sys.path.insert(0, os.path.join(ENG, "bist_kod"))
    from bist import veri as bv
    from bist.evren import SEKTOR
    ham = _yf([t + ".IS" for t in SEKTOR], "2004-01-01")
    pan = pd.concat({t.replace(".IS", ""): d for t, d in ham.items()}, axis=1)
    temiz, _ = bv.temizle(pan)
    ek = _yf(["XU100.IS", "USDTRY=X"], "2004-01-01", auto_adjust=False)
    kur = bv.kur_temizle(ek["USDTRY=X"].Close.dropna())
    def usd(d):
        k = kur.reindex(d.index).ffill(); d = d.copy()
        for a in ["Open", "High", "Low", "Close"]: d[a] = d[a] / k
        return d[d.index >= "2006-01-02"].dropna(subset=["Close"])
    H = {t: usd(temiz[t]) for t in temiz.columns.get_level_values(0).unique()}
    H = {t: d for t, d in H.items() if len(d) > 500}
    X = dict(endeks=usd(ek["XU100.IS"][OHLCV]), hisse=H)
    os.makedirs(VERI, exist_ok=True); pd.to_pickle(X, fn); return X


def yukle(piyasa, yenile=False):
    return abd(yenile) if piyasa == "abd" else bist(yenile)


def sentetik(n=6000, hisse=20, tohum=0):
    """İnternetsiz deneme için rejimli rastgele seri (sonuç üretmek için DEĞİL, yalnızca kodu sınamak için)."""
    r = np.random.default_rng(tohum); idx = pd.bdate_range("2001-01-01", periods=n)
    def seri():
        rej = np.cumsum(r.normal(0, 1, n)) / 60; mu = 0.0003 + 0.0006 * np.sin(rej); sig = 0.01 + 0.006 * (np.sin(rej) < 0)
        c = 100 * np.exp(np.cumsum(r.normal(mu, sig)))
        o = c * (1 + r.normal(0, 0.003, n)); h = np.maximum(o, c) * (1 + abs(r.normal(0, 0.006, n))); l = np.minimum(o, c) * (1 - abs(r.normal(0, 0.006, n)))
        return pd.DataFrame(dict(Open=o, High=h, Low=l, Close=c, Volume=r.lognormal(14, 0.4, n)), index=idx)
    return dict(endeks=seri(), hisse={f"S{i}": seri() for i in range(hisse)})
