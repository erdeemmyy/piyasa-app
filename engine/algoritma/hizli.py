"""dt_poz.politika'nın numba ile hızlandırılmış birebir kopyası + basit anahtar politikası.
Birebirlik testi: python algoritma/hizli.py  (rastgele girdilerde dt_poz.politika ile aynı w dizisini vermeli)."""
import numpy as np, pandas as pd
from numba import njit


@njit(cache=True)
def _pol(c, mu, mk, tepe, dip, a, b, cc, K, don):
    n = len(c); w = np.ones(n); cur_w = 1.0; lt = -10 ** 9; ld = -10 ** 9; dmin = np.nan; azalt = False
    for i in range(n):
        cur = cur_w; ci = c[i]
        if tepe[i]: lt = i
        if dip[i]:
            if i - ld > K: dmin = ci
            ld = i
        ta = (i - lt) <= K; da = (i - ld) <= 2 * K
        if da:
            dmin = ci if np.isnan(dmin) else min(dmin, ci)
        if ta:
            dus = (mu[i] == mu[i]) and ci < mu[i]
            hed = max(0.0, 1 - a - (b if dus else 0.0))
            if hed < cur: cur = hed
            azalt = True
        elif azalt and mu[i] == mu[i] and ci > mu[i]:
            cur = 1.0; azalt = False
        if cur < 1 and da:
            if mk[i] == mk[i] and ci > mk[i] and ci >= dmin * (1 + don):
                cur = 1.0; azalt = False
            elif dip[i]:
                cur = min(1.0, cur + cc * (1 - cur))
        cur_w = np.round(cur, 3); w[i] = cur_w
    return w


def ortalamalar(c, uzun=50, kisa=20):
    s = pd.Series(c)
    return s.rolling(uzun, min_periods=uzun // 2).mean().values, s.rolling(kisa, min_periods=kisa // 2).mean().values


def politika(c, tepe, dip, a, b, cc, K=10, don=0.03, mu=None, mk=None):
    c = np.asarray(c, float)
    if mu is None: mu, mk = ortalamalar(c)
    return _pol(c, mu, mk, np.asarray(tepe, np.bool_), np.asarray(dip, np.bool_), float(a), float(b), float(cc), int(K), float(don))


@njit(cache=True)
def anahtar(tepe, dip, alt):
    """Basit durum makinesi: tepe uyarısında w=alt, dip uyarısında w=1; arada son durum korunur."""
    n = len(tepe); w = np.ones(n); cur = 1.0
    for i in range(n):
        if tepe[i] and not dip[i]: cur = alt
        elif dip[i] and not tepe[i]: cur = 1.0
        w[i] = cur
    return w


if __name__ == "__main__":
    import os, sys
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import dt_poz
    r = np.random.default_rng(1)
    for k in range(30):
        n = 3000; c = 100 * np.exp(np.cumsum(r.normal(0.0003, 0.012, n)))
        t = r.random(n) < 0.03; d = r.random(n) < 0.03
        p = [dict(a=.3, b=.5, c=.5, K=10), dict(a=0, b=0, c=1, K=10), dict(a=.2, b=.3, c=.5, K=20)][k % 3]
        w1 = dt_poz.politika(c, t, d, p["a"], p["b"], p["c"], p["K"]); w2 = politika(c, t, d, p["a"], p["b"], p["c"], p["K"])
        assert np.allclose(w1, w2), (k, np.flatnonzero(~np.isclose(w1, w2))[:5])
    print("hizli.politika == dt_poz.politika: 30/30 tamam")
