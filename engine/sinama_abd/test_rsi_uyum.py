"""Sınama 36 regresyon testleri (ChatGPT denetimi issue #2, yorum 7901426099). Çalıştır: python3 engine/sinama_abd/test_rsi_uyum.py"""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import rsi_uyum_sinama as RU
import ts_formasyon as F0


def veri(seed, n=1500):
    r = np.random.default_rng(seed); ix = pd.bdate_range('2015-01-01', periods=n)
    c = 50 * np.exp(np.cumsum(r.normal(0, 0.025, n))); o = c * (1 + r.normal(0, 0.005, n))
    h = np.maximum(o, c) * (1 + abs(r.normal(0, 0.012, n))); l = np.minimum(o, c) * (1 - abs(r.normal(0, 0.012, n)))
    return pd.DataFrame(dict(Open=o, High=h, Low=l, Close=c, Volume=1e6), index=ix)


def _karsilastir(sag_poz, uygulama):
    """RU.tespit (pozitif sag_poz mum, negatif 2 mum) ile verilen ts_formasyon işlevi her gün aynı (yön, ilk, son) dipleri verir."""
    top = 0
    for sd in range(4):
        A = F0.diziler(veri(sd)); H, L, C, R = A['H'], A['L'], A['C'], A['RSI']; PL, PH = RU.piv(L, 2, sag_poz, False), RU.piv(H, 2, 2, True)
        for j in range(400, len(C)):
            a = j - 299; ref = {(r['yon'], a + r['bas'], a + r['gun']) for r in uygulama(F0.dilim(A, a, j + 1))}
            biz = set()
            x = RU.tespit(j, PL, L, R, C, 70, sag_poz, 'poz')
            if x: biz.add((1,) + x)
            x = RU.tespit(j, PH, H, R, C, 70, 2, 'neg')
            if x: biz.add((-1,) + x)
            assert ref == biz, (sag_poz, sd, j, ref, biz); top += len(ref)
    assert top > 0, 'hiç uyumsuzluk yok: test boş'


def t1_guncel_cizimle_ayni():
    """238'den beri uygulamadaki çizim (ts_formasyon.rsi_uyumsuzluk, pozitifte 1 sağ mum) = TANIM['taze'] (ChatGPT #2 yorum 7903594060)."""
    assert RU.TANIM['taze'] == ('poz', 1)
    _karsilastir(1, F0.rsi_uyumsuzluk)


def t1b_eski_cizimle_ayni():
    """237'ye kadarki çizim (pozitifte 2 sağ mum) = TANIM['canli']."""
    assert RU.TANIM['canli'] == ('poz', 2)
    _karsilastir(2, lambda A: F0._uyumsuzluk(A, A['RSI'], 70, 4, 'RSI', 'rsi', sag_poz=2))


def t2_pay_nan_paydada_yok():
    """Bulgu 2: sonucu belli olmayan (NaN) olay paydaya girmez."""
    assert RU.pay([0.1, -0.2, np.nan, np.nan]) == (0.5, 2)
    assert RU.pay([np.nan]) == (None, 0)


def t3_plasebo_esleme():
    """Bulgu 1: plasebo adayla aynı ay dağılımında ve aynı sayıda; havuz yetmeyen ay eksik sayılır, yerine koyma yok."""
    g = lambda s: pd.to_datetime(pd.Series(s))
    Cn = pd.DataFrame(dict(gun=g(['2000-01-05'] * 3 + ['2000-02-07'] * 2 + ['2000-03-01'])))
    PL = pd.DataFrame(dict(gun=g(['2000-01-10'] * 5 + ['2000-02-15'] * 1 + ['2000-04-01'] * 4), rid=range(10)))
    Y, eks = RU.esle(Cn, PL, 0)
    ay = Y.gun.dt.to_period('M').value_counts().to_dict()
    assert ay == {pd.Period('2000-01', 'M'): 3, pd.Period('2000-02', 'M'): 1}, ay
    assert eks == 2 and Y.rid.is_unique                      # şubat 1 eksik, mart 1 eksik


def t4_bugun_son_mum():
    """Bulgu 3: son mumda geçerli olmayan geçmiş olay 'bugün' sayılmaz; son_mum yalnız son mumdaki tespiti döner."""
    for sd in range(6):
        A = F0.diziler(veri(sd)); H, L, C, R = A['H'], A['L'], A['C'], A['RSI']; ma = pd.Series(C).rolling(50).mean().to_numpy()
        for kes in range(600, 1500, 7):
            h, l, c, r, m = H[:kes], L[:kes], C[:kes], R[:kes], ma[:kes]
            beklenen = [ad for ad, (tur, sag) in RU.TANIM.items()
                        if RU.tespit(kes - 1, RU.piv(h if tur == 'neg' else l, 2, sag, tur == 'neg'), h if tur == 'neg' else l, r, c, 70, sag, tur, ma=m)]
            assert RU.son_mum(h, l, c, r, 70, m) == beklenen
            E = RU.olaylar(h, l, c, r, 70, 320, m)
            for ad, lst in E.items():                         # geçmişte görülüp son mumda geçersiz olan olay listede olmamalı
                if lst and lst[-1][0] < kes - 1 and ad in beklenen:
                    assert RU.tespit(kes - 1, RU.piv(h if RU.TANIM[ad][0] == 'neg' else l, 2, RU.TANIM[ad][1], RU.TANIM[ad][0] == 'neg'),
                                     h if RU.TANIM[ad][0] == 'neg' else l, r, c, 70, RU.TANIM[ad][1], RU.TANIM[ad][0], ma=m)


def t5_katı_json():
    """ChatGPT #2 yorum 7903605054: sonuç dosyası katı JSON (NaN/sonsuz yok); yazıcı NaN'ı null yazar."""
    import json, tempfile
    def red(x): raise ValueError('standart dışı JSON sabiti: ' + x)
    json.loads(open(os.path.join(HERE, 'sonuc_rsi_uyum.json')).read(), parse_constant=red)
    yol = os.path.join(tempfile.mkdtemp(), 'x.json')
    RU.yaz_json(dict(a=float('nan'), b=[np.float64('inf'), np.int64(3), 1.5], c={'d': np.nan}), yol)
    assert json.loads(open(yol).read(), parse_constant=red) == dict(a=None, b=[None, 3, 1.5], c={'d': None})


if __name__ == '__main__':
    for f in (t1_guncel_cizimle_ayni, t1b_eski_cizimle_ayni, t2_pay_nan_paydada_yok, t3_plasebo_esleme, t4_bugun_son_mum, t5_katı_json):
        f(); print('geçti', f.__name__)
