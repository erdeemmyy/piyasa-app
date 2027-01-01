"""Sınama 62 küme bayrakları için elle hesaplanabilir sınama (python test_s62_kume.py ya da pytest)."""
import os, sys
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s62_endustri as S


def _veri():
    g = pd.bdate_range('2020-01-01', periods=60)
    C = pd.DataFrame(100.0, index=g, columns=['A', 'B', 'C', 'D', 'E'])
    # B ve C 41. seansta 20 g zirvesi yapar (sonra düz); D 44. seansta; E başka endüstri ve 44. seansta
    C.loc[g[40]:, 'B'] = 110.0; C.loc[g[40]:, 'C'] = 110.0; C.loc[g[43]:, 'D'] = 110.0; C.loc[g[43]:, 'E'] = 120.0
    C.loc[g[44]:, 'A'] = 105.0                                 # A'nın kırılımı 45. seansta
    grp = {'A': 357, 'B': 357, 'C': 357, 'D': 357, 'E': 367}
    return g, C, grp


def test_akran_sayisi():
    g, C, grp = _veri(); K = S.kume_bayrak(C, grp)
    # 45. seans (g[44]) penceresi g[40]..g[44]: B, C (g[40]) ve D (g[43]) zirve yaptı; A kendini saymaz
    assert K['ak'].loc[g[44], 'A'] == 3
    assert K['n'].loc[g[44], 'A'] == 3
    # 46. seans (g[45]) penceresi g[41]..g[45]: B, C artık pencerede değil (zirve g[40]'ta) → yalnız D
    assert K['ak'].loc[g[45], 'A'] == 1
    # E'nin endüstrisinde akran yok
    assert K['ak'].loc[g[44], 'E'] == 0 and K['n'].loc[g[44], 'E'] == 0
    # ilk 20 seansta geçmiş eksik: zirve sayılmaz
    assert (K['ak'].iloc[:20].fillna(0) == 0).all().all()


def test_bayrak_ve_gelecek_yok():
    g, C, grp = _veri(); K3 = S.kume_bayrak(C, grp); K4 = S.kume_bayrak(C, {t: v * 10 for t, v in grp.items()})
    H = pd.DataFrame(dict(t=['A', 'A', 'E'], gun=[g[44], g[45], g[44]]))
    X = S.bayrak_al(H, K3, K4)
    assert list(X.k1) == [True, False, False]
    assert list(X.k2) == [True, False, False]                 # 3 akran, pay 3/3
    # gelecek bilgisi yok: g[44]'ten sonraki fiyatları bozmak g[44] bayrağını değiştirmez
    C2 = C.copy(); C2.loc[g[45]:, :] = 1.0
    X2 = S.bayrak_al(H.iloc[:1], S.kume_bayrak(C2, grp), S.kume_bayrak(C2, {t: v * 10 for t, v in grp.items()}))
    assert bool(X2.k1.iloc[0]) and X2.akran3.iloc[0] == 3


def test_uye_maskesi():
    g, C, grp = _veri(); uye = pd.DataFrame(True, index=g, columns=C.columns); uye['B'] = False
    K = S.kume_bayrak(C, grp, uye)
    assert K['ak'].loc[g[44], 'A'] == 2 and K['n'].loc[g[44], 'A'] == 2


def test_taze_kume():
    g, C, grp = _veri(); K = S.kume_bayrak(C, grp)
    # 20 seans önce (g[24]) kimse zirvede değildi → pay 0
    assert K['pay_geri'].loc[g[44], 'A'] == 0
    H = pd.DataFrame(dict(t=['A'], gun=[g[44]])); X = S.bayrak_al(H, K, K)
    assert bool(X.o2.iloc[0])


if __name__ == '__main__':
    for f in (test_akran_sayisi, test_bayrak_ve_gelecek_yok, test_uye_maskesi, test_taze_kume): f(); print('geçti', f.__name__)
