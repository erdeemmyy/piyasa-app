"""Fiyat dışı veriler ve bunlarla kurulan dip/tepe kural aileleri (tur 4). Hepsi nedensel ve yayın gecikmeli.

ABD (piyasa_yonu/data/fred.csv önbelleği, Yahoo):
  issizlik  UNRATE, 45 gün gecikme (yayın tarihi). Büyüme-trend zamanlaması: fiyat SMA'nın altında VE işsizlik kendi ortalamasının üstündeyse çık.
  kredi     BAA10Y kredi farkı (1 gün gecikme), kendi ortalamasının k üstüne çıkınca risk.
  egri      10y - 3a faiz farkı (DGS10 - DTB3, 1962+), son N gün içinde ters dönmüş olması.
  vixort    VIX kendi ortalamasının k katı üstünde (korku) / altında.
  oy        Yukarıdakiler + fiyat trendi: kötü koşul sayısı >= e ise tepe, <= 0 ise dip.
BIST (Yahoo): USDTRY momentumu (kur şoku), S&P 500 trendi, VIX, EEM (gelişen piyasalar) trendi."""
import os
import numpy as np, pandas as pd

BURA = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(BURA)
FRED = os.path.join(ENG, "piyasa_yonu", "data", "fred.csv")


def _hiz(s, idx, gecikme_gun):
    s = s.dropna().copy(); s.index = s.index + pd.Timedelta(days=gecikme_gun)
    return s.reindex(s.index.union(idx)).ffill().reindex(idx)


def abd_makro(idx, vix=None):
    f = pd.read_csv(FRED, index_col=0, parse_dates=True)
    M = pd.DataFrame(index=idx)
    M["unrate"] = _hiz(f.UNRATE, idx, 45)
    M["baa"] = _hiz(f.BAA10Y, idx, 1)
    M["egri"] = _hiz(f.DGS10, idx, 1) - _hiz(f.DTB3, idx, 1)
    M["vix"] = vix.reindex(idx).ffill() if vix is not None else np.nan
    return M


def _sma_alt(c, n, t=0.0):
    m = c.rolling(n, min_periods=n).mean(); return c < m * (1 - t), c > m * (1 + t)


def issizlik(df, mk=None, n=200, m=252, **_):
    c = df.Close; alt, ust = _sma_alt(c, n); u = mk.unrate; kotu = u > u.rolling(m, min_periods=m // 2).mean()
    return (ust | ~kotu).values, (alt & kotu).values


def kredi(df, mk=None, m=126, k=0.10, fiyat=1, n=200, **_):
    c = df.Close; b = mk.baa; kotu = b > b.rolling(m, min_periods=m // 2).mean() * (1 + k)
    alt, ust = _sma_alt(c, n)
    tepe = (kotu & alt) if fiyat else kotu
    return (~kotu & (ust if fiyat else True)).fillna(False).values, tepe.fillna(False).values


def egri(df, mk=None, N=252, fiyat=1, n=200, **_):
    c = df.Close; ters = (mk.egri < 0).astype(float).rolling(N, min_periods=1).max() > 0
    alt, ust = _sma_alt(c, n); tepe = (ters & alt) if fiyat else ters
    return (ust | ~ters).values, tepe.values


def vixort(df, mk=None, m=50, k=1.3, **_):
    v = mk.vix; a = v.rolling(m, min_periods=m // 2).mean()
    if v.isna().all(): z = np.zeros(len(df), bool); return z, z
    return ((v < a) & (v.shift() >= a.shift() * k).rolling(10, min_periods=1).max().astype(bool)).values, (v > a * k).values


def oy(df, mk=None, n=200, e=2, m=252, **_):
    c = df.Close; alt, _u = _sma_alt(c, n)
    k = [alt,
         mk.unrate > mk.unrate.rolling(m, min_periods=m // 2).mean(),
         mk.baa > mk.baa.rolling(126, min_periods=63).mean() * 1.1,
         (mk.egri < 0).astype(float).rolling(252, min_periods=1).max() > 0]
    if not mk.vix.isna().all(): k.append(mk.vix > mk.vix.rolling(50, min_periods=25).mean() * 1.2)
    say = sum(x.fillna(False).astype(int) for x in k)
    return (say == 0).values | ((~alt) & (say < e)).values, (say >= e).values


AILE_ABD = dict(issizlik=issizlik, kredi=kredi, egri=egri, vixort=vixort, oy=oy)
IZGARA_ABD = dict(
    issizlik=dict(n=[100, 150, 200, 250], m=[126, 252, 378]),
    kredi=dict(m=[63, 126, 252], k=[0.0, 0.05, 0.10, 0.20], fiyat=[0, 1], n=[100, 200]),
    egri=dict(N=[126, 252, 504], fiyat=[0, 1], n=[100, 200]),
    vixort=dict(m=[20, 50, 100], k=[1.2, 1.3, 1.5, 1.8]),
    oy=dict(n=[100, 150, 200], e=[2, 3], m=[126, 252]),
)


# ---------------- BIST ----------------
def bist_makro(idx):
    import veri
    fn = os.path.join(veri.VERI, "bist_makro.pkl")
    if os.path.exists(fn): X = pd.read_pickle(fn)
    else:
        X = veri._yf(["USDTRY=X", "^GSPC", "^VIX", "EEM", "DX-Y.NYB"], "2004-01-01", auto_adjust=False); pd.to_pickle(X, fn)
    M = pd.DataFrame(index=idx)
    for k, t in (("kur", "USDTRY=X"), ("spx", "^GSPC"), ("vix", "^VIX"), ("eem", "EEM"), ("dxy", "DX-Y.NYB")):
        M[k] = X[t].Close.reindex(X[t].index.union(idx)).ffill().reindex(idx) if t in X else np.nan
    return M


def kur(df, mk=None, n=63, x=0.10, **_):
    r = mk.kur / mk.kur.shift(n) - 1
    return (r < x / 2).values, (r > x).values


def kurtrend(df, mk=None, n=100, t=0.02, **_):
    k = mk.kur; m = k.rolling(n, min_periods=n).mean()
    return (k < m * (1 + t / 2)).values, (k > m * (1 + t)).values


def kuresel(df, mk=None, seri="spx", n=200, **_):
    s = mk[seri]; m = s.rolling(n, min_periods=n).mean(); iyi, kotu = s > m, s < m
    if seri == "dxy": iyi, kotu = kotu, iyi          # güçlü dolar gelişen piyasalar için olumsuz
    return iyi.values, kotu.values


def bistoy(df, mk=None, n=200, kn=63, kx=0.08, e=2, **_):
    c = df.Close; m = c.rolling(n, min_periods=n).mean()
    k = [c < m, (mk.kur / mk.kur.shift(kn) - 1) > kx, mk.spx < mk.spx.rolling(200, min_periods=200).mean(),
         mk.eem < mk.eem.rolling(200, min_periods=200).mean(), mk.vix > mk.vix.rolling(50, min_periods=25).mean() * 1.2]
    say = sum(x.fillna(False).astype(int) for x in k)
    return (say <= 1).values if e > 1 else (say == 0).values, (say >= e).values


AILE_BIST = dict(kur=kur, kurtrend=kurtrend, kuresel=kuresel, bistoy=bistoy)
IZGARA_BIST = dict(
    kur=dict(n=[10, 20, 42, 63, 126], x=[0.02, 0.04, 0.06, 0.08, 0.10, 0.15]),
    kurtrend=dict(n=[20, 50, 100, 200], t=[0.0, 0.02, 0.04, 0.08]),
    kuresel=dict(seri=["spx", "eem", "dxy"], n=[50, 100, 200]),
    bistoy=dict(n=[100, 200], kn=[21, 63], kx=[0.04, 0.08], e=[1, 2, 3]),
)
