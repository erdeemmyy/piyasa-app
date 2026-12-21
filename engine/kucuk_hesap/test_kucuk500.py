"""kucuk500 testleri: python -m pytest engine/kucuk_hesap/test_kucuk500.py  (ya da doğrudan python ile)."""
import os, sys
from decimal import Decimal as D
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kucuk500 as K


def test_ucret_ve_nakit():
    h = K.Hesap(D('500.00'))
    assert h.al('SPY', D('1000'), D('100'))            # nakitten büyük istek küçültülür
    assert h.nakit >= 0 and h.emir == 1
    # 500 - 1,50 = 498,50 / 1,001 = 498,0019... → 4,980019 adet → brüt 498,00; ücret 1,998 → 2,00; nakit 0,00
    assert h.adet['SPY'] == D('4.980019') and h.nakit == D('0.00')
    assert h.sat('SPY', h.adet['SPY'], D('110'))
    # brüt 547,80 (547,80209 → 547,80); ücret 1,50+0,5478=2,0478 → 2,05; nakit 0,00+547,80-2,05
    assert h.nakit == D('545.75') and not h.adet


def test_banker_yuvarlama():
    assert K.para(D('0.125')) == D('0.12') and K.para(D('0.135')) == D('0.14')


def test_ucretten_kucuk_al_yok():
    h = K.Hesap(D('2.00'))
    assert not h.al('SPY', D('1'), D('100')) and h.nakit == D('2.00')


def test_tam_adet():
    h = K.Hesap(D('500.00'), 'tam')
    assert not h.al('SPY', D('498'), D('680'))        # 500 $ ile 680 $'lık tam adet alınamaz
    assert h.al('SPY', D('498'), D('80')) and h.adet['SPY'] == 6


def test_chatgpt_rakamlari():
    """ChatGPT'nin 82b6772 sonucu: al-tut medyan 575,10 / −%33,7; 10 aylık trend 567,12 / −%23,2 (float; Decimal ile ±0,05 $)."""
    V = K.veri_oku(); S = K.stratejiler(V)
    a = K.yillik_olcu(V, S['SPY al-tut'], range(2010, 2026))
    b = K.yillik_olcu(V, S['ChatGPT 10 ay trend (%50)'], range(2010, 2026))
    assert abs(a['medyan'] - 575.10) < 0.05 and a['en_kotu_dd'] == -33.7 and a['zarar_yili'] == 2
    assert abs(b['medyan'] - 567.12) < 0.05 and b['en_kotu_dd'] == -23.2 and b['zarar_yili'] == 4


def test_sinyal_gecikmeli():
    """Piyasa kuralı t gününde yalnız t-1'e kadarki veriyi kullanır: son günün fiyatı değişse de son günün ağırlığı değişmez."""
    V = K.veri_oku(); spy = V['spy'].copy()
    w1 = K.sinyal_piyasa(spy, V['u'], False).iloc[-1]
    spy.iloc[-1] = spy.iloc[-1] * 0.5
    w2 = K.sinyal_piyasa(spy, V['u'], False).iloc[-1]
    assert w1 == w2


def test_yol_stop():
    idx = pd.bdate_range('2020-01-01', periods=5)
    dd = pd.DataFrame(dict(Open=[10, 10, 10, 9, 9], High=[10.5] * 5, Low=[9.8, 9.8, 8.9, 8.5, 8.5], Close=[10, 10, 9, 9, 9]), index=idx)
    dd = K.gostergeler(dd)
    r = K.yol(dict(ref=10.0, stop=9.0, t1=12.0, t2=14.0, gun=idx[0]), dd)
    assert r[2] == idx[2] and r[3] == 9.0


def _yatay_veri(gun_sayisi=253, fiyat=100.0):
    idx = pd.bdate_range('2021-01-04', periods=gun_sayisi)
    return dict(spy=pd.Series(fiyat, index=idx), ief=pd.Series(float('nan'), index=idx), dtb3=pd.Series(0.0, index=idx), u=pd.Series(4.0, index=idx))


def test_yatay_yil_maliyet_oncesi_500():
    """Denetim #17 regresyonu: fiyat 1 yıl yatay → yıllık getiri 0 değil, ilk alım ücreti kadar eksi.
    Ücret 1,50 + 0,10% × 498,00 = 1,998 → 2,00 $; özsermaye 498,00 $ → 498/500 − 1 = −%0,40 (süre ~1 yıl)."""
    V = _yatay_veri()
    h = pd.DataFrame({'SPY': pd.Series(1.0, index=V['spy'].index)})
    o = K.calistir(V, h, '2021-01-01', '2022-12-31')
    m = K.surekli_olcu(o)
    assert m['basla'] == 500.0 and m['son'] == 498.0
    assert m['en_buyuk_dusus'] == -0.4
    yil = (V['spy'].index[-1] - V['spy'].index[0] + pd.Timedelta(days=1)).days / 365.25
    beklenen = round(100 * ((498 / 500) ** (1 / yil) - 1), 2)
    assert m['yillik'] == beklenen and m['yillik'] < 0


def test_alt_donem_onceki_kapanistan():
    """Alt dönem başlangıcı dönemden önceki son özsermaye: yatay fiyatta ikinci yarı %0, ilk yarı ücret kadar eksi."""
    V = _yatay_veri(504)
    h = pd.DataFrame({'SPY': pd.Series(1.0, index=V['spy'].index)})
    o = K.calistir(V, h, '2021-01-01', '2022-12-31')
    a = K.surekli_olcu(o, '2021-01-01', '2021-12-31'); b = K.surekli_olcu(o, '2022-01-01', '2022-12-31')
    assert a['basla'] == 500.0 and a['yillik'] < 0
    assert b['basla'] == 498.0 and b['yillik'] == 0.0 and b['en_buyuk_dusus'] == 0.0


if __name__ == '__main__':
    for n, f in list(globals().items()):
        if n.startswith('test_'):
            f(); print('ok', n)
