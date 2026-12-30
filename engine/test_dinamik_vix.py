"""engine/dinamik_vix.py testleri (pytest; doğrudan da çalışır: python engine/test_dinamik_vix.py).
Veri: depodaki piyasa_yonu/data/yahoo.csv (87303024 ile aynı dosya). Beklenen olasılıklar araştırma kodundan
(algoritma/dusus20/denetim/dagilim_kontrol.py, p_vix) donduruldu; dosya değişirse bu sabitler de değişir.
"""
import pathlib, sys
import numpy as np, pandas as pd
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import dinamik_vix as DV

BEKLENEN = {'2016-01-04': 0.19446479274350226, '2018-02-06': 0.3276021451595715, '2020-03-16': 0.7549041803638264,
            '2022-06-13': 0.3323786353444584, '2025-04-08': 0.5228585694034568, '2025-12-31': 0.11912628174651765}
_V = {}


def _veri():
    if not _V:
        d = DV.oku(DV.VERI); F = DV.ozellikler(d); p = DV.olasiliklar(F)
        _V.update(d=d, F=F, p=p)
    return _V


def test_arastirma_ile_ayni():
    p = _veri()['p']
    for t, v in BEKLENEN.items():
        assert abs(p[pd.Timestamp(t)] - v) < 1e-9, (t, p[pd.Timestamp(t)], v)
    w = p.loc['2013':'2025']
    assert len(w) == 3270
    bay, _ = DV.sira_bayragi(p)
    assert int(bay.loc['2013':'2025'].sum()) == 571


def test_olasilik_gecerli():
    p = _veri()['p']
    assert np.isfinite(p).all() and ((p >= 0) & (p <= 1)).all()
    assert p.index.is_monotonic_increasing and p.index.is_unique


def test_sira_bayragi_onceki_252():
    p = _veri()['p']
    bay, esik = DV.sira_bayragi(p)
    assert bay.iloc[:252].isna().all() and esik.iloc[:252].isna().all()
    v = p.to_numpy()
    for i in (252, 1000, len(v) - 1):
        assert esik.iloc[i] == np.quantile(v[i - 252:i], 0.8)
        assert bay.iloc[i] == float(v[i] >= esik.iloc[i])


def test_gelecege_bakmiyor():
    V = _veri(); d2 = V['d'].copy(); d2.iloc[-100:, :] *= 1.9
    p2 = DV.olasiliklar(DV.ozellikler(d2)); kes = V['d'].index[-100]
    a, b = V['p'][V['p'].index < kes], p2[p2.index < kes]
    assert a.index.equals(b.index) and (a.to_numpy() == b.to_numpy()).all()


def test_cikti_bicimi():
    o = DV.hesapla()
    assert o['bagli'] is False and 0 <= o['p'] <= 1 and 0 <= o['esik'] <= 1 and 0 < o['baz'] < 1
    assert isinstance(o['yuksek'], bool) and len(o['son60']) == 60 and o['sinama']['baslangic'] == 20


if __name__ == '__main__':
    for ad, f in list(globals().items()):
        if ad.startswith('test_'):
            f(); print('geçti', ad)
