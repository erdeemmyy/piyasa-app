"""abd_firsat126 sınır testleri (29 Ara düzeltmesi): kaydirma() kayma 0 istatistiği olay() ile aynı olay tanımını kullanmalı,
dönemden önce başlayıp döneme taşan olay sayılmamalı; ozet() 'yalnız ilk gün' satırı yalnız ilk günlerden hesaplanmalı."""
import os, sys
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import abd_firsat126 as F


def panel(n=1300, seed=7):
    """Rastgele günlük toplamlarla Panel (indirme yok)."""
    r = np.random.default_rng(seed); P = F.Panel.__new__(F.Panel)
    P.idx = pd.bdate_range("2017-01-02", periods=n); P.h = F.H
    P.n = r.integers(50, 60, n).astype(float); P.nh = np.floor(P.n * r.uniform(0.4, 0.8, n))
    P.a = r.integers(0, 12, n).astype(float); P.ah = np.floor(P.a * r.uniform(0.2, 0.95, n))
    P.nr = r.normal(0, 5, n) * P.n; P.ar = r.normal(0, 5, n) * P.a; P.med = r.normal(0, 1, n)
    P.son = np.full(n, np.datetime64("2100-01-01"), dtype="datetime64[ns]")
    return P


def kosul(P):
    k = np.zeros(len(P.idx), bool)
    i = P.idx.get_loc(P.idx[P.idx >= "2019-01-01"][0])
    k[i - 40:i - 30] = True; k[i + 20:i + 35] = True                     # 2018'de başlayan olay, boşluk < 126 → döneme taşar
    k[i + 300:i + 330] = True; k[i + 500:i + 520] = True                 # dönemde başlayan iki olay
    return k


def test_kayma_sifir_olay_ile_ayni():
    P = panel(); k = kosul(P)
    O = P.olay(k, "2019-01-01", None)
    assert len(O) == 2 and (O.bas >= pd.Timestamp("2019-01-01")).all()  # taşan 2018 olayı sayılmaz
    p, zo, zs, x, nk = F.kaydirma(P, k, "2019-01-01", None)
    assert abs(x - O.arti.mean()) < 1e-9
    ii = np.flatnonzero(P.gecerli("2019-01-01", None))
    assert nk == len(ii) - 2 * F.ARA and 0 < p <= 1
    # eski yöntem (kesilmiş seride yeniden kurma) taşan olayın dönem içi günlerini ayrı olay sayardı → farklı istatistik
    ix, no = F.olaylar(k[ii]); A, AH = P.a[ii], P.ah[ii]
    nn = np.bincount(no, A[ix]); xx = np.bincount(no, AH[ix]); eski = 100 * (xx[nn > 0] / nn[nn > 0]).mean()
    assert len(nn) == 3 and abs(eski - x) > 1e-6


def test_ilk_gun_ozeti():
    P = panel(); k = kosul(P)
    oz, O = F.ozet(P, k, "2019-01-01", None, ilk=True)
    ilk = [g[0] for _, g in P.gunler(k, "2019-01-01", None)]
    assert oz["hisse_gun"] == int(P.a[ilk].sum()) and (O.gun == 1).all()
    assert oz["gun_arti"] == round(float(100 * P.ah[ilk].sum() / P.a[ilk].sum()), 2)
    tum, _ = F.ozet(P, k, "2019-01-01", None)
    assert tum["hisse_gun"] > oz["hisse_gun"]
