"""radar_v1_sinama sentetik testleri (ChatGPT #31 8109661269 ve 8110687586)."""
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from radar_v1_sinama import portfoy, blok45, f4_ayir


def test_tek_pozisyon():
    # tek pozisyon, düz fiyat, 252 seans, sonra nakit → toplam −%0,2, düşüş −%0,2
    gun = pd.bdate_range('2020-01-01', periods=300)
    rd = pd.DataFrame({'X': np.zeros(300)}, index=gun)
    E = pd.DataFrame({'t': ['X'], 'tarih': [gun[0]]})
    ybg, dd, r = portfoy(E, rd, {gun[0]: 0}, 0.002, gun[0], h=252)
    v = (1 + r).prod() - 1
    assert abs(v + 0.002) < 1e-5, v
    assert abs(dd + 0.2) < 0.01, dd


def test_kayan_agirlik():
    # %50/%50; 1. gün X +%100 → %66,67/%33,33; ertesi gün eşit ağırlığa dönüş devri %33,33 → 3,33 bp
    gun = pd.bdate_range('2020-01-01', periods=5)
    rd = pd.DataFrame({'X': [0, 0, 1.0, 0, 0], 'Y': [0.0] * 5}, index=gun)
    E = pd.DataFrame({'t': ['X', 'Y'], 'tarih': [gun[0], gun[0]]})
    ybg, dd, r = portfoy(E, rd, {gun[0]: 0}, 0.002, gun[0], h=10)
    # gün 1: giriş devri 1,0 → 10 bp; gün 2: getiri +%50, devir 0; gün 3: yeniden dengeleme 3,33 bp
    assert abs(r.iloc[0] + 0.001) < 1e-12, r.iloc[0]
    assert abs(r.iloc[1] - 0.5) < 1e-12, r.iloc[1]
    assert abs(r.iloc[2] + 0.001 / 3) < 1e-9, r.iloc[2]


def test_blok_tam():
    # 45 kazançlı gün + 1 kayıplı gün: yalnız tam blok sayılır → %100
    gun = pd.date_range('2020-01-01', periods=46)
    a = pd.Series([0.01] * 45 + [-0.05], index=gun); b = pd.Series(0.0, index=gun)
    oran, nb = blok45(a, b, gun[0], gun[-1])
    assert (oran, nb) == (100, 1), (oran, nb)


def test_blok_ham_oran():
    # 46/66 = %69,697 → eşik %70'i GEÇMEMELİ (yuvarlanmış 70 ile karşılaştırılmaz)
    gun = pd.date_range('2020-01-01', periods=66 * 45)
    k = np.arange(len(gun)) // 45
    a = pd.Series(np.where(k < 46, 0.001, -0.001), index=gun); b = pd.Series(0.0, index=gun)
    oran, nb = blok45(a, b, gun[0], gun[-1])
    assert nb == 66 and abs(oran - 46 / 66 * 100) < 1e-9 and not oran >= 70, (oran, nb)


def test_f4_sinir():
    # Seanslar: 27 Mar (Cu), 30 Mar, 31 Mar, 1 Nis. j0 = 1 Nis (Form 4 sonrası ilk seans).
    pxi = pd.DatetimeIndex(['2026-03-27', '2026-03-30', '2026-03-31', '2026-04-01', '2026-04-02'])
    j0 = pxi.searchsorted(np.datetime64('2026-03-31'), 'right')
    jx = lambda d: pxi.searchsorted(np.datetime64(d), 'right')    # idx[sinyal] = giriş kapanışı
    a, s = f4_ayir([jx('2026-03-30')], j0)      # 31 Mart kapanışında girildi → açık, sonra giriş değil
    assert (a.sum(), s.sum()) == (1, 0), (a, s)
    a, s = f4_ayir([jx('2026-03-31')], j0)      # 1 Nisan kapanışında girer → sonra giriş
    assert (a.sum(), s.sum()) == (0, 1), (a, s)
    a, s = f4_ayir([jx('2026-03-27')], j0, h=1)  # 30 Mar giriş, tek getiri günü 31 Mar → 1 Nis'te açık değil
    assert (a.sum(), s.sum()) == (0, 0), (a, s)


if __name__ == '__main__':
    test_tek_pozisyon(); test_kayan_agirlik(); test_blok_tam(); test_blok_ham_oran(); test_f4_sinir(); print('testler geçti')
