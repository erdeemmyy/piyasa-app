"""ulcer_ust_katman regresyon testleri (denetim #17, ChatGPT yorum 7904976495). python engine/kucuk_hesap/test_ulcer.py"""
import os, sys
from decimal import Decimal as D
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kucuk500 as K
import ulcer_ust_katman as UK


def _gs(n=300):
    idx = pd.bdate_range('2019-01-01', periods=n)
    return pd.Series(np.linspace(100, 200, n), index=idx)   # hep yükselen: SPY>200 ve >50


def test_lider_eksikse_yerine_ikinci_gecmez():
    gs = _gs(); g = gs.index[250]
    G = pd.DataFrame(dict(t=['AAA', 'BBB'], gun=[g, g], typ=['Kırılım', 'Kırılım'], hacimli=[True, True], hacim=[3.0, 2.0],
                          R60=[np.nan, 1.0], rp60=[0.05, 0.05], c60=[g + pd.Timedelta(days=60)] * 2))
    S1, say = UK.secim_2a(G, gs)
    assert len(S1) == 0 and say['secilen'] == 1 and say['secilen_eksik'] == 1 and say['eksik_liste'] == [f'AAA {g.date()}']


def test_pencere_2020():
    T = pd.DataFrame(dict(gun=pd.to_datetime(['2019-12-15', '2019-06-01', '2020-11-20', '2021-01-05']),
                          c60=pd.to_datetime(['2020-01-20', '2019-08-30', '2021-02-10', '2021-03-01'])))
    assert UK.pencere_2020(T).tolist() == [True, False, True, False]


def test_olc_maliyet_oncesi_ve_onceki_kapanis():
    idx = pd.bdate_range('2021-01-04', periods=504)
    V = dict(spy=pd.Series(100.0, index=idx), ief=pd.Series(np.nan, index=idx), dtb3=pd.Series(0.0, index=idx), u=pd.Series(4.0, index=idx))
    o = K.calistir(V, pd.DataFrame({'SPY': pd.Series(1.0, index=idx)}), '2021-01-01', '2022-12-31')
    y, dd = UK.olc(o, sermaye=D('500.00'))
    assert y < 0 and dd == -0.4                         # ilk alım ücreti (2,00 $) hesapta
    y2, dd2 = UK.olc(o, '2022-01-01', '2022-12-31', sermaye=D('500.00'))
    assert y2 == 0.0 and dd2 == 0.0                     # alt dönem önceki kapanıştan (498 $), yatay fiyat → %0


if __name__ == '__main__':
    for n, f in list(globals().items()):
        if n.startswith('test_'):
            f(); print('ok', n)
