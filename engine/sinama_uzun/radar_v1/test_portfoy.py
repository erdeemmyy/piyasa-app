"""radar_v1_sinama.portfoy sentetik testi (ChatGPT #31 8109661269): tek pozisyon, düz fiyat, 252 seans tut,
sonra nakit. Beklenen: toplam maliyet %0,2 → yıllık getiri ≈ −%0,2 (seri ~1 yıl), en büyük düşüş ≈ −%0,2."""
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from radar_v1_sinama import portfoy, blok45

def test_tek_pozisyon():
    gun = pd.bdate_range('2020-01-01', periods=300)
    rd = pd.DataFrame({'X': np.zeros(300)}, index=gun)
    E = pd.DataFrame({'t': ['X'], 'tarih': [gun[0]]})
    ybg, dd, r = portfoy(E, rd, {gun[0]: 0}, 0.002, gun[0], h=252)
    assert abs(r.sum() + 0.002) < 1e-12, r.sum()
    assert abs(dd + 0.2) < 0.01, dd
    v = (1 + r).prod() - 1
    assert abs(v + 0.002) < 1e-5, v  # (1-0,001)^2-1
    print('ybg', ybg, 'dd', dd, 'toplam', round(v * 100, 3))

def test_blok():
    gun = pd.date_range('2020-01-01', periods=180)
    a = pd.Series(0.001, index=gun); b = pd.Series(0.0, index=gun)
    assert blok45(a, b) == 100

if __name__ == '__main__':
    test_tek_pozisyon(); test_blok(); print('testler geçti')
