"""Dip / tepe uyarı kuralı aileleri ve parametre ızgaraları. Hepsi nedensel: t günü sinyali yalnızca t kapanışına kadarki veriyle.
Her kural (dip, tepe) iki bool dizisi döndürür. Işlem t+1'de yapılır (degerlendir.py).

Aileler (teori kaynağı kısaca):
 rsi      Wilder RSI aşırı satım / alım; isteğe bağlı uzun trend filtresi (Connors: trend yönünde geri çekilme)
 bant     Bollinger: kapanış n günlük ortalamadan k standart sapma uzakta (ortalamaya dönüş)
 zatr     Ortalamadan ATR cinsinden uzaklık (oynaklığa göre ölçekli aşırılık)
 dusus    Zirveden d kadar düşüş + kısa ortalamanın üstüne dönüşle teyit (kapitülasyon sonrası dönüş); tepe: dipten u yükseliş + kısa ortalamanın altına iniş
 zigzag   Nedensel zigzag: dip, en düşükten thr kadar yükselişle teyit edildiği gün (mevcut etiketleyiciyle aynı tanım, gecikmeli)
 hacim    Hacim patlaması (k × 20g ort.) + günün alt/üst ucunda kapanış + n günün en düşüğü/yükseği (satış/alış doruğu)
 macd     MACD histogramının sıfır altında/üstünde yön değiştirmesi + RSI teyidi (momentum dönüşü)
 vix      (yalnız ABD endeksi) VIX'in 1 yıllık yüzdeliği / sıçraması: korku doruğu dip, aşırı sakinlik tepe
"""
import itertools
import numpy as np, pandas as pd


def _rsi(c, n):
    d = c.diff(); u = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean(); a = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    return 100 - 100 / (1 + u / a.replace(0, np.nan))


def _atr(df, n=14):
    c = df.Close; tr = pd.concat([df.High - df.Low, (df.High - c.shift()).abs(), (df.Low - c.shift()).abs()], axis=1).max(axis=1)
    return tr.ewm(alpha=1 / n, adjust=False).mean()


def _trend(c, n):
    if not n: return pd.Series(True, index=c.index)
    return c > c.rolling(n, min_periods=n // 2).mean()


def rsi(df, n=14, lo=30, hi=70, trend=0, **_):
    c = df.Close; r = _rsi(c, n); t = _trend(c, trend)
    return ((r < lo) & t).values, ((r > hi) & (~t if trend else True)).values


def bant(df, n=20, k=2.0, trend=0, **_):
    c = df.Close; m = c.rolling(n).mean(); s = c.rolling(n).std(); t = _trend(c, trend)
    return ((c < m - k * s) & t).values, ((c > m + k * s) & (~t if trend else True)).values


def zatr(df, n=50, z=3.0, **_):
    c = df.Close; x = (c - c.rolling(n).mean()) / _atr(df)
    return (x < -z).values, (x > z).values


def dusus(df, n=252, d=0.15, m=10, u=None, **_):
    c = df.Close; u = d if u is None else u; e = c.ewm(span=m, adjust=False).mean()
    dd = c / c.rolling(n, min_periods=20).max() - 1; ru = c / c.rolling(n, min_periods=20).min() - 1
    yuk = (c > e) & (c.shift() <= e.shift()); asa = (c < e) & (c.shift() >= e.shift())
    dd20 = dd.rolling(20, min_periods=1).min(); ru20 = ru.rolling(20, min_periods=1).max()      # son 20 günde derin düşüş yaşandı mı
    return (yuk & (dd20 <= -d)).values, (asa & (ru20 >= u)).values


def zigzag(df, thr=0.10, **_):
    c = df.Close.values; n = len(c); dip = np.zeros(n, bool); tepe = np.zeros(n, bool)
    hi = lo = 0; yon = 0
    for i in range(1, n):
        if yon >= 0 and c[i] > c[hi]: hi = i
        if yon <= 0 and c[i] < c[lo]: lo = i
        if yon >= 0 and c[i] <= c[hi] * (1 - thr): tepe[i] = True; yon = -1; lo = i
        elif yon <= 0 and c[i] >= c[lo] * (1 + thr): dip[i] = True; yon = 1; hi = i
    return dip, tepe


def hacim(df, k=2.0, n=20, uc=0.3, **_):
    c, h, l = df.Close, df.High, df.Low; v = df.Volume; vm = v.rolling(20).mean()
    yer = (c - l) / (h - l).replace(0, np.nan); pat = v > k * vm
    return (pat & (yer > 1 - uc) & (l <= l.rolling(n).min())).values, (pat & (yer < uc) & (h >= h.rolling(n).max())).values


def macd(df, h=0, lo=40, hi=60, **_):
    c = df.Close; m = c.ewm(span=12, adjust=False).mean() - c.ewm(span=26, adjust=False).mean(); hs = m - m.ewm(span=9, adjust=False).mean()
    r = _rsi(c, 14); don_y = (hs > hs.shift()) & (hs.shift() <= hs.shift(2)); don_a = (hs < hs.shift()) & (hs.shift() >= hs.shift(2))
    return (don_y & (hs < -h * c / 100) & (r < lo)).values, (don_a & (hs > h * c / 100) & (r > hi)).values


def vix(df, vx=None, pdip=0.95, ptepe=0.05, sic=0.0, **_):
    if vx is None: return np.zeros(len(df), bool), np.zeros(len(df), bool)
    v = vx.reindex(df.index).ffill(); p = v.rolling(252, min_periods=120).rank(pct=True)
    s = v / v.rolling(10).min() - 1
    return ((p >= pdip) & (s >= sic) & (v < v.shift())).values, (p <= ptepe).values      # korku doruğu: yüzdelik yüksek ve VIX geri dönmeye başladı


def trend(df, n=200, t=0.0, **_):
    """Trend seviyesi: kapanış SMA(n)'nin t kadar altına inince tepe/çıkış, t kadar üstüne çıkınca dip/giriş (Faber 2007 tipi)."""
    c = df.Close; m = c.rolling(n, min_periods=n).mean()
    return (c > m * (1 + t)).values, (c < m * (1 - t)).values


def macapraz(df, f=50, s=200, **_):
    """Kısa/uzun ortalama kesişimi (altın / ölüm kesişimi), seviye olarak."""
    c = df.Close; a = c.rolling(f, min_periods=f).mean(); b = c.rolling(s, min_periods=s).mean()
    return (a > b).values, (a < b).values


def momentum(df, n=252, e=0.0, **_):
    """Zaman serisi momentumu (Moskowitz-Ooi-Pedersen 2012): n günlük getiri > e ise giriş, < -e ise çıkış."""
    c = df.Close; r = c / c.shift(n) - 1
    return (r > e).values, (r < -e).values


AILE = dict(trend=trend, macapraz=macapraz, momentum=momentum, rsi=rsi, bant=bant, zatr=zatr, dusus=dusus, zigzag=zigzag, hacim=hacim, macd=macd, vix=vix)

IZGARA = dict(
    trend=dict(n=[50, 100, 150, 200, 250], t=[0.0, 0.01, 0.02, 0.03, 0.05]),
    macapraz=dict(f=[10, 20, 50, 100], s=[50, 100, 150, 200, 250]),
    momentum=dict(n=[63, 126, 189, 252], e=[0.0, 0.02, 0.05]),
    rsi=dict(n=[2, 3, 5, 9, 14, 21], lo=[5, 10, 15, 20, 25, 30, 35], hi=[65, 70, 75, 80, 85, 90, 95], trend=[0, 100, 200]),
    bant=dict(n=[10, 20, 40, 60], k=[1.5, 2.0, 2.5, 3.0], trend=[0, 200]),
    zatr=dict(n=[20, 50, 100, 200], z=[1.5, 2.0, 3.0, 4.0, 5.0, 6.0]),
    dusus=dict(n=[63, 126, 252], d=[0.07, 0.10, 0.15, 0.20, 0.30, 0.40], m=[5, 10, 20], u=[0.10, 0.20, 0.30, 0.50]),
    zigzag=dict(thr=[0.03, 0.05, 0.07, 0.10, 0.15, 0.20, 0.25, 0.30]),
    hacim=dict(k=[1.5, 2.0, 3.0], n=[10, 20, 60], uc=[0.25, 0.4]),
    macd=dict(h=[0, 0.5, 1.0], lo=[30, 40, 50], hi=[50, 60, 70]),
    vix=dict(pdip=[0.80, 0.90, 0.95, 0.98], ptepe=[0.02, 0.05, 0.10, 0.20], sic=[0.0, 0.2, 0.4]),
)


def kombinasyonlar(aileler=None, vix_var=False):
    for a in (aileler or AILE):
        if a == "vix" and not vix_var: continue
        g = IZGARA[a]; ks = list(g)
        for vals in itertools.product(*[g[k] for k in ks]):
            yield a, dict(zip(ks, vals))


def ad(a, p): return a + "(" + ",".join(f"{k}={v}" for k, v in p.items()) + ")"
