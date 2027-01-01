"""yakin_donem.olc plasebo sayımı: NaN sayılmaz, 10 sonlu yoksa 'eksik'; plasebosuz türler eskisi gibi (denetim #28 yorum 8285402170)."""
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yakin_donem as YD


def _cv(yil):
    g = pd.bdate_range('1996-01-01', '2026-12-31'); return pd.Series(np.exp(np.log1p(yil) * np.arange(len(g)) / 252), index=g)


def _r(yil): return dict(cv=_cv(yil), islem=[])


def test_nan_sayilmaz():
    pl = [_r(0.01)] * 9 + [dict(cv=_cv(0.01) * np.nan, islem=[])]
    o = YD.olc(_r(0.20), _r(0.10), pl)
    assert o['ANA_2010_2026']['plasebo']['n'] == 9 and o['karar'] == 'eksik'


def test_on_sonlu():
    o = YD.olc(_r(0.20), _r(0.10), [_r(0.01)] * 10)
    assert o['ANA_2010_2026']['plasebo']['n'] == 10 and o['karar'] != 'eksik'


def test_plasebosuz_tur():
    o = YD.olc(_r(0.20), _r(0.10), [])
    assert o['ANA_2010_2026']['plasebo']['n'] == 0 and o['karar'] != 'eksik'


if __name__ == '__main__':
    for f in (test_nan_sayilmaz, test_on_sonlu, test_plasebosuz_tur): f(); print('geçti', f.__name__)
