import izle_sektor as z, numpy as np, pandas as pd


def test_fark():
    X = pd.DataFrame([dict(gun='a', ust=True, r10=.05), dict(gun='a', ust=True, r10=.03), dict(gun='a', ust=False, r10=.01), dict(gun='b', ust=True, r10=.0), dict(gun='b', ust=False, r10=.02), dict(gun='c', ust=True, r10=.9), dict(gun='d', ust=False, r10=np.nan)])
    r = z.gunluk_fark(X, 10); w = (2 / 3, .5); assert r['gun'] == 2 and r['fark_yuzde'] == round(100 * (.03 * w[0] - .02 * w[1]) / sum(w), 2) and r['t'] is None   # c gününde kıyas yok


def test_karar():
    d = lambda g, f, t: dict(gun=g, fark_yuzde=f, t=t)
    assert z.karar('2027-06-27', d(500, 5, 9)) == 'sürüyor' and z.karar('2027-07-01', d(59, 5, 9)) == 'sürüyor' and z.karar('2027-07-01', d(60, 1, 1.0)) == 'sürüyor'
    assert 'sorulur' in z.karar('2027-07-01', d(60, 1, 1.64)) and 'yaramıyor' in z.karar('2027-07-01', d(60, -1, -1)) and z.karar('2027-12-28', d(60, 1, 1.0)) == 'bitti: kanıt yok' and z.karar('2027-12-28', d(0, None, None)) == 'bitti: kanıt yok' and z.karar('2027-12-28', d(20, 5, 3.0)) == 'bitti: kanıt yok'
