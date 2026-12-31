"""abd_hissetepe60: pencere tanımı, eş seçimi, geleceğe bakmama."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import abd_hissetepe60 as H


def test_yol_olcu_elle():
    c = 100 + np.random.default_rng(0).normal(0, 1, 200).cumsum(); o = H.yol_olcu(c); t = 37; w = c[t + 1:t + 62]
    assert np.allclose(o[t], [100 * np.log(w.max() / w.min()), 100 * (c[t + 61] / c[t + 1] - 1), 100 * (w.max() / c[t + 1] - 1), 100 * (w.min() / c[t + 1] - 1)])
    assert np.isfinite(o[138]).all() and np.isnan(o[139:]).all()
    assert np.isnan(H.yol_olcu(c[:61])).all()


def test_es_sinyalsiz_en_yakin():
    gun = np.array([0] * 5 + [1] * 5); s = np.array([1, 0, 0, 0, 1, 0, 0, 0, 0, 1], bool); vol = np.array([1., 1.1, 5, .9, 1.0, 1, 2, 3, 4, np.nan]); Y = np.arange(10.)[:, None]
    E, vf = H.es_ortalama(gun, s, vol, Y, k=2)
    assert E[0, 0] == 2.0 and E[4, 0] == 2.0            # satır 1 ve 3; sinyalli satırlar birbirine eş olmaz
    assert np.isnan(E[9, 0]) and np.isnan(E[1, 0])       # vol'ü bilinmeyen sinyal ve sinyalsiz satır
    Y2 = Y.copy(); Y2[1] = np.nan; E2, _ = H.es_ortalama(gun, s, vol, Y2, k=2); assert np.isnan(E2[0, 0])   # eksik sonuçlu eş yerine başkası SEÇİLMEZ


def test_iki_yanli_ara_deger():
    gun = np.zeros(4, int); s = np.array([1, 0, 0, 0], bool); vol = np.array([1.0, 0.98, 1.02, 3.0]); Y = np.c_[[9., 2., 4., 50.], vol]
    E = H.iki_yanli(gun, s, vol, Y); assert np.allclose(E[0], [3.0, 1.0]) and np.isnan(E[1:]).all()
    assert np.isnan(H.iki_yanli(gun, s, np.array([1.0, 0.90, 1.02, 3.0]), Y)).all()      # alttaki eş %5'ten uzak → eşlenmez
