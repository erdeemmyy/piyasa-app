"""Sınama 57 regresyon testi (ChatGPT issue #28 yorum 8150009604 örneği): 2. hedefe dokunulan gün devam kararı o günün kapanışına bakıyor.
Gün: açılış 100, yüksek 111, düşük 98; stop 95, hedefler 105 / 110; EMA20 100, ATR 1; ertesi gün açılış 103.
Mevcut kod: kapanış 99 (EMA20 altı) → 110'dan gün içinde satış; kapanış 101 → tutulur, stop 1. hedefe (105) çekilir, ertesi açılış 103'te satış.
Yani aynı gün içi fiyat yolunda sonuç, T2'ye dokunulduğu anda bilinmeyen kapanışa göre 110 ya da 103 oluyor."""
import os, sys
import pandas as pd
import pytest
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, 'sinama_abd'))
import portfoy_mtm as PM
import t2_karar as T2K


def _veri(kapanis):
    ix = pd.bdate_range('2024-01-01', periods=4)
    return pd.DataFrame({'Open': [100.0, 100.0, 103.0, 103.0], 'High': [100.5, 111.0, 104.0, 104.0], 'Low': [99.5, 98.0, 102.0, 102.0],
                         'Close': [100.0, kapanis, 103.5, 103.5], 'EMA20': [100.0] * 4, 'ATR': [1.0] * 4}, index=ix)


K = dict(ref=100.0, stop=95.0, t1=105.0, t2=110.0, gun=pd.bdate_range('2024-01-01', periods=1)[0])


def _cikis(sec, kapanis):
    r = T2K.yol_v(sec)(K, _veri(kapanis), 10, 1.0, False)
    return r[5], r[6], r[4]


@pytest.mark.parametrize('kapanis,beklenen', [(99.0, (110.0, 'gun')), (101.0, (103.0, 'acilis'))])
def test_mevcut_kapanisa_bagli(kapanis, beklenen):
    r = PM.yol(K, _veri(kapanis), 10, 1.0, False)
    assert (r[5], r[6]) == beklenen
    assert T2K.yol_v('mevcut') is PM.yol or T2K.yol_v('mevcut') is T2K._YOL0


@pytest.mark.parametrize('kapanis', [99.0, 101.0])
def test_A1_her_zaman_T2(kapanis):
    assert _cikis('A1', kapanis)[:2] == (110.0, 'gun')


def test_A2_onceki_kapanis():
    # dokunulan günden önceki kapanış 100 = EMA20 100 → üstünde değil → T2'de sat (kapanış ne olursa olsun)
    assert _cikis('A2', 101.0)[:2] == (110.0, 'gun')
    assert _cikis('A2', 99.0)[:2] == (110.0, 'gun')


def test_B1_kapanista_sat():
    assert _cikis('B1', 99.0)[:2] == (99.0, 'kapanis')
    assert _cikis('B1', 101.0)[:2] == (103.0, 'acilis')


def test_B2_ertesi_acilis():
    c, an, t = _cikis('B2', 99.0)
    assert (c, an) == (103.0, 'acilis') and t == pd.bdate_range('2024-01-01', periods=4)[2]
    assert _cikis('B2', 101.0)[:2] == (103.0, 'acilis')
