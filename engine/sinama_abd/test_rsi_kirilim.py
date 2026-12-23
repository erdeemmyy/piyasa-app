"""Sınama 37 sürüm 2 regresyon testleri (ChatGPT denetimi issue #2, yorum 7903594060). Çalıştır: python3 engine/sinama_abd/test_rsi_kirilim.py"""
import os, sys, json, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import rsi_kirilim_sinama as RK
import rsi_uyum_sinama as RU
from test_rsi_uyum import veri


def sahte(gorulen):
    """gorulen: {(q, ad): (ilk, son)} → det(q, ad)."""
    return lambda q, ad: gorulen.get((q, ad))


def t1_kirilimdan_sonra_gorulen_oncesi_sayilmaz():
    """Denetimin kontrollü örneği: kırılım j−2, uyumsuzluk ilk kez j'de görülüyor → 'öncesi' False, '_sonra' True."""
    j, kj, bas = 100, 98, 60
    o = RK.pencere(sahte({(j, 'yeni'): (70, 95)}), bas, kj, j)
    assert o['uy_ic'] is False and o['uy_ic_sonra'] is True and o['uy_ic_gun'] is False, o
    o = RK.pencere(sahte({(kj, 'yeni'): (70, 95), (j, 'yeni'): (70, 95)}), bas, kj, j)
    assert o['uy_ic'] is False and o['uy_ic_gun'] is True and o['uy_ic_sonra'] is False, o


def t2_kirilimdan_once_gorulen():
    j, kj, bas = 100, 98, 60
    o = RK.pencere(sahte({(kj - 1, 'yeni'): (70, 90), (j, 'yeni'): (70, 90)}), bas, kj, j)
    assert o['uy_ic'] is True and not o['uy_ic_gun'] and not o['uy_ic_sonra'] and o['uy_ic2'] is True, o
    o = RK.pencere(sahte({(kj - 1, 'yeni'): (50, 90)}), bas, kj, j)            # ilk dip pencere dışında: uy_ic var, uy_ic2 yok
    assert o['uy_ic'] is True and o['uy_ic2'] is False, o
    o = RK.pencere(sahte({(kj - 1, 'yeni'): (40, 55)}), bas, kj, j)            # son dip pencere dışında: sayılmaz
    assert o['uy_ic'] is False, o


def t3_tanimlar_ayri():
    """Eski (2 mum) ve yeni (1 mum, 238) tanım ayrı bayraklanır; MACD ayrı."""
    j, kj, bas = 100, 100, 60
    o = RK.pencere(sahte({(80, 'eski'): (65, 77), (85, 'macd'): (66, 80)}), bas, kj, j)
    assert (o['uy_ic'], o['uy_ic_eski'], o['mc_ic']) == (False, True, True), o


def t4_kirilim_gununden_sonraki_veri_bayragi_degistirmez():
    """20g/tepe kırılım satırında (kırılım günü = tarama günü j) j ve sonrasındaki fiyatlar değişince 'öncesi' bayrakları aynı kalır."""
    ana = ('uy_ic', 'uy_ic2', 'uy_ic_eski', 'mc_ic', 'rsi30')
    top = say = 0
    for sd in range(3):
        d = veri(sd); r_ = np.random.default_rng(100 + sd)
        for j in range(450, 1450, 20):
            row = dict(rid=0, gun=d.index[j], kaynak='canlı:Kırılım')
            a = RK.bayrak(('X', d, [row]))[0]
            e = d.copy(); m = len(e) - j
            k = np.exp(np.cumsum(r_.normal(0, 0.06, m)))                     # j'den itibaren tamamen farklı fiyat yolu
            for c in ('Open', 'High', 'Low', 'Close'): e.iloc[j:, e.columns.get_loc(c)] = d[c].iloc[j - 1] * k * (1 + (c == 'High') * 0.02 - (c == 'Low') * 0.02)
            b = RK.bayrak(('X', e, [row]))[0]
            assert {x: a[x] for x in ana} == {x: b[x] for x in ana}, (sd, j, a, b)
            top += sum(a[x] for x in ana); say += 1
    assert top > 0, 'hiç bayrak yok: test boş'


def t5_bulunamayan_formasyon_bayraksiz():
    """Formasyonu yeniden bulunamayan satır bayraksız ve ayrı türde (tum karşılaştırmasına girmez)."""
    d = veri(7); j = 900
    o = RK.bayrak(('X', d, [dict(rid=5, gun=d.index[j], kaynak='canlı:formasyon')]))[0]
    if o['tur'] == RK.BULUNAMADI:
        assert not any(o[b] for b in RK.BAYRAK), o
    else:
        assert 0 <= o['kj_fark'] <= 2, o


def t6_kati_json():
    def red(x): raise ValueError(x)
    yol = os.path.join(tempfile.mkdtemp(), 'x.json')
    RU.yaz_json(dict(R10=float('nan'), n=np.int64(2), ok=np.bool_(True)), yol)
    assert json.loads(open(yol).read(), parse_constant=red) == dict(R10=None, n=2, ok=True)
    f = os.path.join(HERE, 'sonuc_rsi_kirilim.json')
    if os.path.exists(f) and json.load(open(f)).get('surum') == 2: json.loads(open(f).read(), parse_constant=red)


if __name__ == '__main__':
    for f in (t1_kirilimdan_sonra_gorulen_oncesi_sayilmaz, t2_kirilimdan_once_gorulen, t3_tanimlar_ayri,
              t4_kirilim_gununden_sonraki_veri_bayragi_degistirmez, t5_bulunamayan_formasyon_bayraksiz, t6_kati_json):
        f(); print('geçti', f.__name__)
