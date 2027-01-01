"""abd_hissetepeon20: tepe etiketi, basit listelerin sırası (eşitlik, eksik değer, gün sınırı) ve olcum() eşleşmesi elle."""
import os, sys
import numpy as np, pandas as pd
B = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [B, os.path.join(os.path.dirname(B), "piyasa_yonu", "dip_tepe")]
import abd_hissetepeon20 as P
from onceden import onceden_etiket


def test_tepe_etiketi():
    c = np.r_[np.linspace(60, 100, 40), np.linspace(99, 60, 30), np.linspace(61, 120, 60)]; s = pd.Series(c, pd.bdate_range("2020-01-01", periods=len(c))); E, piv = onceden_etiket(s, 0.20, 20)
    assert 39 in [p[0] for p in piv if p[1] == 1]; k = E.bilinme20.notna().values; t = np.arange(len(c)); t2 = k & (t >= 19)
    assert np.array_equal(E.tepe20.values[t2] == 1, ((39 - t > 0) & (39 - t <= 20))[t2])


def test_sirala():
    D = pd.DataFrame(dict(gun=[0, 0, 0, 0, 1, 1], dd60=[0, 0, -.1, np.nan, -.3, -.2], r60=[.1, .3, .9, .5, .2, .1], vol60=[1, 2, 3, 4, 9, 8.]))
    C = P.sirala(D); ilk = lambda k, g: int(D.assign(k=C[k])[D.gun == g].k.idxmin())
    assert (ilk("yakin", 0), ilk("yakin", 1)) == (1, 5) and np.isnan(C["yakin"][3])
    assert (ilk("yukselen", 0), ilk("yukselen", 1)) == (2, 4) and (ilk("oynak", 0), ilk("oynak", 1)) == (3, 4)


def test_olcum(monkeypatch):
    monkeypatch.setattr(P.S, "MIN", 1); r = np.random.default_rng(1); n, m = 6, 260; g = np.repeat(np.arange(m), n); ta = pd.bdate_range("2001-01-01", periods=m)
    D = pd.DataFrame(dict(gun=g, tarih=ta[g], s=np.tile([True] + [False] * 5, m), vol60=np.tile([2.0, 1.98, 2.02, 5, 6, 7], m), dd60=np.tile([-.1, 0, 0, -.5, -.2, -.2], m), r60=np.tile([.1, .1, .2, .9, .3, .3], m), isabet=100. * (r.random(n * m) < .3)))
    D["yy"] = D.tarih.dt.year.astype(str) + "-" + np.where(D.tarih.dt.month <= 6, "1", "2"); sat, TB = [], {}; P.olcum("x", D, D.s.values, sat, TB, ["isabet"]); y = D.isabet.values.reshape(m, n); h = ta < "2001-07-01"
    for kn, j in (("zirveye en yakın", 2), ("en çok yükselen", 3), ("en oynak", 5)): assert np.isclose(TB["x", "isabet", kn, "2001-26"].fark["2001-1"], (y[h, 0] - y[h, j]).mean()), kn
    R = pd.DataFrame(sat); assert not R.duplicated(["durum", "olcu", "kiyas", "donem"]).any()
