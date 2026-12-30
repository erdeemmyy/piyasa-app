"""saglam_tarama: kurulmuş dar bant bulunur, bulunmayan durumlar elenir, çıktı AL alanı taşımaz."""
import numpy as np, pandas as pd
import saglam_tarama as SG, trade_engine as TE

N = 400; IDX = pd.bdate_range('2025-01-02', periods=N)


def _seri(getiri, son5_dar=False, hacim_azal=False, seed=0):
    r = np.random.default_rng(seed); c = 20 * np.cumprod(1 + np.full(N, getiri) + r.normal(0, 0.02, N))
    o = c * (1 + r.normal(0, 0.005, N)); h = np.maximum(o, c) * 1.03; l = np.minimum(o, c) * 0.97; v = np.full(N, 3e6)
    if son5_dar:
        c[-5:] = c[-6] * 0.99; o[-5:] = c[-5:]; h[-5:] = c[-6] * 1.0; l[-5:] = c[-6] * 0.975   # zirvede 5 gün dar bant, kırılmadı
    if hacim_azal: v[-5:] = 1e6
    return pd.DataFrame(dict(Open=o, High=h, Low=l, Close=c, Volume=v), index=IDX)


def _D():
    D = {'SPY': _seri(0.0003, seed=1)}
    for i in range(10): D[f'Z{i}'] = _seri(-0.001, seed=10 + i)
    D['GUC'] = _seri(0.004, son5_dar=True, hacim_azal=True, seed=3)
    D['HACIMLI'] = _seri(0.004, son5_dar=True, hacim_azal=False, seed=3)
    return D


def test_dar_bant_bulunur_ve_hacim_sarti():
    D = _D(); R = SG.tara(D, [t for t in D if t != 'SPY'], pd.Timestamp('2100-01-01'), TE.ind, aylik={})
    h = {r['t']: r for r in R['haftalik']}
    assert 'GUC' in h and h['GUC']['durum'] == 'kırılmadı' and h['GUC']['etiket'] == 'sınanmadı'
    assert 'HACIMLI' not in h                       # bantta hacim azalmıyor
    assert not any(t.startswith('Z') for t in h)    # zayıf hisseler göreli güçte üst dilimde değil
    assert h['GUC']['bant_alti'] < h['GUC']['fiyat'] <= h['GUC']['direnc']


def test_al_alani_yok_ve_spysiz():
    D = _D(); R = SG.tara(D, [t for t in D if t != 'SPY'], pd.Timestamp('2100-01-01'), TE.ind, aylik={})
    for v in ('haftalik', 'aylik'):
        for r in R[v]: assert not {'entry', 'stop', 't1', 't2', 'side', 'odak', 'izleme'} & set(r)
    D.pop('SPY'); assert SG.tara(D, list(D), pd.Timestamp('2100-01-01'), TE.ind, aylik={})['hata'] == 'SPY verisi yok'


def test_cut_sonrasi_veri_kullanilmaz():
    D = _D(); cut = IDX[-3]; R = SG.tara(D, [t for t in D if t != 'SPY'], cut, TE.ind, aylik={})
    assert R['gun'] == str(IDX[-4].date())


def test_aylik_mum():
    D = _D(); ay = {'GUC': _seri(0.004, son5_dar=True, hacim_azal=True, seed=3)}   # 400 mumu aylık gibi kullan (biçim denetimi)
    R = SG.tara(D, [t for t in D if t != 'SPY'], pd.Timestamp('2100-01-01'), TE.ind, aylik=ay)
    a = [r for r in R['aylik'] if r['aralik'] == 'aylık']
    assert a and a[0]['t'] == 'GUC' and a[0]['vade'] == 'aylik' and a[0]['durum'] == 'kırılmadı'
