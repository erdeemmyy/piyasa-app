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


def _faz(t=2.0, n=10, iyi=0, pay=0.65, s13=True):
    A = dict(fark_ham=3.0, t=t, dd=-30.0, plasebo=dict(n=n, adaydan_iyi=iyi if n else None))
    f = dict(karar=S.temel_karar(A, dict(fark_ham=1.0), dict(fark_ham=0.0), -30.0),
             uc_sart=dict(s2_45gun=dict(artida=round(pay, 3), artida_ham=pay), s1_s3_gecti=s13))
    return f


def test_ham_t():
    assert S.temel_karar(dict(fark_ham=3.0, t=1.639, dd=-30.0, plasebo=dict(n=10, adaydan_iyi=0)), dict(fark_ham=1.0), dict(fark_ham=0.0), -30.0) != 'geçti'
    assert S.temel_karar(dict(fark_ham=3.0, t=1.64, dd=-30.0, plasebo=dict(n=10, adaydan_iyi=0)), dict(fark_ham=1.0), dict(fark_ham=0.0), -30.0) == 'geçti'
    x = [0.01, 0.02, -0.005, 0.013, 0.004, 0.0, 0.007]
    assert S.nwt_ham(x) != round(S.nwt_ham(x), 2)          # yuvarlanmamış


def test_sifir_plasebo():
    assert _faz(n=0)['karar'] == 'eksik'
    assert _faz(n=9)['karar'] == 'eksik'
    assert S.birlesik_s62([_faz(), _faz(n=0), _faz()])['karar'] == 'eksik'


def test_s2_ortalama():
    o = S.birlesik_s62([_faz(pay=0.58), _faz(pay=0.62), _faz(pay=0.63)])
    assert abs(o['s2_ortalama'] - 0.61) < 1e-9 and o['s2_gecti'] and o['karar'] == 'geçti'
    assert S.birlesik_s62([_faz(pay=0.58), _faz(pay=0.60), _faz(pay=0.61)])['karar'] == 'geçmedi'
    assert S.birlesik_s62([_faz(), _faz(s13=False), _faz()])['karar'] == 'geçmedi'



def test_ileri_tekil():
    X = pd.DataFrame(dict(t=['A', 'A', 'B'], gun=pd.to_datetime(['2020-01-02'] * 3), kaynak=['x', 'y', 'x'], k1=[True, True, False]))
    F = pd.DataFrame(dict(t=['A', 'A', 'B'], gun=pd.to_datetime(['2020-01-02'] * 3), r60=[0.1, 0.1, 0.2]))
    Y = S.ileri_birlestir(X, F)
    assert len(Y) == 3 and Y.k1.sum() == 2
    d = pd.bdate_range('2020-01-01', periods=70); dd = pd.DataFrame(dict(Open=1.0, Close=1.0), index=d)
    assert len(S.ileri60(('A', dd, sorted({d[0], d[0], d[1]})))) == 2


def test_plasebo_nan():
    o = S.plasebo_ozet([1.0] * 9 + [float('nan')], 5.0)
    assert o['n'] == 9 and o['gecersiz'] == 1
    A = dict(fark_ham=3.0, t=2.0, dd=-30.0, plasebo=o)
    assert S.temel_karar(A, dict(fark_ham=1.0), dict(fark_ham=0.0), -30.0) == 'eksik'


def test_s2_ham_pay():
    # 56/95 dönem artıda, üç günde 56/56/59 → ham ortalama tam %60
    p = [56 / 95, 56 / 95, 59 / 95]
    o = S.birlesik_s62([_faz(pay=x) for x in p])
    assert o['karar'] == 'geçti' and o['s2_ortalama'] >= 0.60
    c = pd.Series([1.0, 1.1, 1.0, 1.2], index=pd.bdate_range('2020-01-01', periods=4)).repeat(45)
    c.index = pd.bdate_range('2020-01-01', periods=len(c))
    assert S.s2_pay_ham(c) == (3, 2 / 3)


if __name__ == '__main__':
    for f in (test_akran_sayisi, test_bayrak_ve_gelecek_yok, test_uye_maskesi, test_taze_kume, test_ham_t, test_sifir_plasebo, test_s2_ortalama,
              test_ileri_tekil, test_plasebo_nan, test_s2_ham_pay): f(); print('geçti', f.__name__)
