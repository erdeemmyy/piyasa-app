"""Gostergeler. Hepsi genis tablolarla (tarih x hisse) calisir ve yalnizca gecmis veriyi kullanir."""
import numpy as np
import pandas as pd


def sma(x, n):
    return x.rolling(n, min_periods=n).mean()


def ema(x, n):
    return x.ewm(span=n, adjust=False, min_periods=n).mean()


def rsi(c, n=14):
    """Wilder RSI."""
    d = c.diff()
    up = d.clip(lower=0).ewm(alpha=1 / n, adjust=False, min_periods=n).mean()
    dn = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False, min_periods=n).mean()
    rs = up / dn.replace(0, np.nan)
    out = 100 - 100 / (1 + rs)
    return out.where(dn != 0, 100.0).where(up.notna())


def atr(h, l, c, n=14):
    """Wilder ATR."""
    pc = c.shift(1)
    tr = np.maximum(h - l, np.maximum((h - pc).abs(), (l - pc).abs()))
    tr = pd.DataFrame(tr, index=c.index, columns=c.columns)
    return tr.ewm(alpha=1 / n, adjust=False, min_periods=n).mean()


def ibs(h, l, c):
    """Internal bar strength: kapanisin gun ici araliktaki yeri (0 = dipte, 1 = tepede)."""
    rng = (h - l).replace(0, np.nan)
    return (c - l) / rng


def macd(c, a=12, b=26, s=9):
    m = ema(c, a) - ema(c, b)
    sig = ema(m, s)
    return m, sig, m - sig


def momentum_12_1(c):
    """Jegadeesh-Titman: son ay haric 12 aylik getiri (t-252 .. t-21)."""
    return c.shift(21) / c.shift(252) - 1


def zirve52_orani(c):
    """George-Hwang: fiyat / 52 hafta en yuksek kapanis."""
    return c / c.rolling(252, min_periods=200).max()


def gunluk_getiri(c):
    return c.pct_change(fill_method=None)


def dolar_hacim(c, v, n=20):
    return (c * v).rolling(n, min_periods=n).mean()


def artik_getiri_z(c, faktor, k=5, pencere=60):
    """Avellaneda-Lee / Da-Liu-Schaumburg tipi artik (residual) getiri z-skoru.
    faktor: her hisse icin eslesen faktor kapanisi (ayni sekil, sektor ETF veya SPY).
    beta 60 gunluk kayan regresyondan; k gunluk artik getiri, artik oynakligina bolunur."""
    r = gunluk_getiri(c)
    f = gunluk_getiri(faktor)
    cov = (r * f).rolling(pencere, min_periods=40).mean() - r.rolling(pencere, min_periods=40).mean() * f.rolling(pencere, min_periods=40).mean()
    var = f.rolling(pencere, min_periods=40).var(ddof=0)
    beta = (cov / var).clip(-1, 3)
    e = r - beta.shift(1) * f            # beta dunku tahminle (look-ahead yok)
    sd = e.rolling(pencere, min_periods=40).std()
    ek = e.rolling(k, min_periods=k).sum()
    return ek / (sd * np.sqrt(k)), beta


def beta_piyasa(c, piyasa, pencere=252):
    """Her hissenin SPY'ye karsi kayan betasi (gunluk getirilerle)."""
    r = gunluk_getiri(c)
    m = gunluk_getiri(piyasa.reindex(c.index))
    mp = m.rolling(pencere, min_periods=200)
    cov = r.mul(m, axis=0).rolling(pencere, min_periods=200).mean() - r.rolling(pencere, min_periods=200).mean().mul(mp.mean(), axis=0)
    return cov.div(mp.var(ddof=0), axis=0)


def max_getiri(c, n=21):
    """Bali-Cakici-Whitelaw MAX: son n gunun en yuksek tek gunluk getirisi."""
    return gunluk_getiri(c).rolling(n, min_periods=n).max()


def ozgul_oynaklik(c, piyasa, beta, n=60):
    """Ang ve dig. ozgul (idiosyncratic) oynaklik: piyasa etkisi cikarilmis gunluk getirinin yillik std'si."""
    r = gunluk_getiri(c)
    m = gunluk_getiri(piyasa.reindex(c.index))
    e = r - beta.shift(1).mul(m, axis=0)
    return e.rolling(n, min_periods=40).std() * np.sqrt(252)
