"""ileri_sinama.py sınaması (20 Ara 2026). Çalıştırma: python -m unittest test_ileri_sinama (engine/ içinde)."""
import os
import tempfile
import unittest
from decimal import Decimal

import numpy as np
import pandas as pd

import ileri_sinama as I


def seri(kapanis, acilis=None, yuksek=None, dusuk=None, bas='2026-12-17'):
    ix = pd.bdate_range(bas, periods=len(kapanis))
    c = np.array(kapanis, float)
    o = np.array(acilis if acilis is not None else c, float)
    h = np.array(yuksek if yuksek is not None else np.maximum(o, c), float)
    l = np.array(dusuk if dusuk is not None else np.minimum(o, c), float)
    return I.gostergeler(pd.DataFrame(dict(Open=o, High=h, Low=l, Close=c, Volume=1e6), index=ix))


SINYAL = dict(id='haftalik|XYZ|2026-12-17', t='XYZ', gun='2026-12-17', ref='100', stop='90', t1='110', t2='120')


class Yol(unittest.TestCase):
    def test_stop(self):
        dd = seri([100, 100, 95, 85], acilis=[100, 100, 96, 92], dusuk=[100, 99, 94, 85])
        y = I.yol(SINYAL, dd, 10, 1.0)
        self.assertEqual((y['x'], y['an']), (90.0, 'gun'))
        self.assertAlmostEqual(I.r_olcu(y, 90.0), (90 - 100 - 0.001 * (100 + 90)) / 10)

    def test_acilis_boslugu(self):
        dd = seri([100, 100, 88], acilis=[100, 100, 85], dusuk=[100, 99, 84])
        y = I.yol(SINYAL, dd, 10, 1.0)
        self.assertEqual((y['x'], y['an']), (85.0, 'acilis'))
        self.assertLess(I.r_olcu(y, 90.0), -1.0)

    def test_aday_hedef_iki_kat(self):
        # canlı t1=110'da yarı satar; aday t1'=120 görmeden süre dolar
        kap = [100, 100, 111, 112] + [112] * 30
        dd = seri(kap, yuksek=[100, 100, 112, 113] + [113] * 30)
        yc = I.yol(SINYAL, dd, 10, 1.0); ya = I.yol(SINYAL, dd, 20, 2.0)
        self.assertEqual(yc['h1_f'], 110.0)
        self.assertIsNone(ya['h1_f'])

    def test_t2_kapanis_ileriye_bakissiz(self):
        # 2. hedefe gün içinde dokunur (yüksek 121), kapanış EMA20 altında (zirveden sert düşüş):
        # karar kapanışta verildiği için satış 120'den değil kapanıştan sayılmalı (ChatGPT #28).
        kap = [100] * 30 + [100, 101, 85]
        yuk = [100] * 30 + [100, 101, 121]
        dd = seri(kap, yuksek=yuk, dusuk=[min(k, 99.5) for k in kap], bas='2026-11-05')
        s = dict(SINYAL, gun=str(dd.index[29].date()), stop='80')
        self.assertLess(dd.Close.iloc[-1], dd.EMA20.iloc[-1])
        y = I.yol(s, dd, 10, 1.0)
        self.assertEqual(y['x'], 85.0)
        self.assertNotEqual(y['x'], 120.0)
        self.assertEqual(y['h1_f'], 110.0)

    def test_t2_kapanis_ustunde_izler(self):
        # 2. hedef günü kapanış EMA20 üstündeyse satılmaz, izleyen stopa geçer (kural aynı)
        kap = [100] * 30 + [100, 121, 122]
        dd = seri(kap, yuksek=[100] * 30 + [100, 121, 123], bas='2026-11-05')
        s = dict(SINYAL, gun=str(dd.index[29].date()))
        y = I.yol(s, dd, 10, 1.0)
        self.assertTrue(y['acik'])

    def test_giris_yok_birinci_hedef_ustunde(self):
        dd = seri([100, 111], acilis=[100, 111])
        self.assertTrue(I.yol(SINYAL, dd, 10, 1.0).get('giris_yok'))
        self.assertFalse(I.yol(SINYAL, dd, 20, 2.0).get('giris_yok'))   # aday t1'=120

    def test_giris_gunu_gelmedi(self):
        self.assertIsNone(I.yol(SINYAL, seri([100]), 10, 1.0))

    def test_veri_bitti_acik(self):
        y = I.yol(SINYAL, seri([100, 101, 102]), 10, 1.0)
        self.assertTrue(y['acik'])


class NW(unittest.TestCase):
    def test_bagimsiz_seri_t_iid_yakin(self):
        x = np.random.default_rng(1).normal(0.1, 1, 2000)
        t_iid = x.mean() / (x.std(ddof=1) / np.sqrt(len(x)))
        self.assertLess(abs(I.nw_t(x) - t_iid), 0.5)

    def test_kisa_seri(self):
        self.assertIsNone(I.nw_t([0.1, 0.2]))


class Portfoy(unittest.TestCase):
    def test_boyut_ve_komisyon(self):
        dd = seri([100, 100, 95, 85], acilis=[100, 100, 96, 92], dusuk=[100, 99, 94, 85])
        y = I.yol(SINYAL, dd, 10, 1.0)
        P = I.portfoy({SINYAL['id']: (SINYAL, y)}, {'XYZ': dd}, [str(d.date()) for d in dd.index], 'deneme')
        # adet = min(1000/10, 25000/100) = 100; alış 10.000 + 10 komisyon; satış 9.000 − 9 → net −1.019
        self.assertEqual(P['kapanan'], 1)
        self.assertEqual(Decimal(P['son_kapanan'][0]['net']), Decimal('-1019.00'))
        self.assertEqual(Decimal(P['deger']), Decimal('98981.00'))

    def test_nakit_yetmezse_atlanir(self):
        dd = seri([100] * 10)
        Y = {}
        for i in range(6):   # her biri %25 tavanla 250 adet = 25.000 $ + 25 $ komisyon → 3'ü sığar (4.'sü 100.100 $ eder)
            s = dict(SINYAL, id=f'h|X{i}|2026-12-17', t='XYZ', stop='99.9')
            Y[s['id']] = (s, I.yol(s, dd, 10, 1.0))
        P = I.portfoy(Y, {'XYZ': dd}, [str(d.date()) for d in dd.index], 'deneme')
        self.assertEqual(P['nakitten_atlanan'], 3)


class Sinyal(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        I.DOSYA = os.path.join(self.tmp, 'ileri.json')

    def kayit(self, t, **kw):
        k = dict(w='haftalik', t=t, sinyal='2026-12-21', side='LONG', yeni_tetik=True, giris_t='2026-12-21', son_t='2026-12-21',
                 acildi='2026-12-22', R=None, giris=100.0, stop=90.0, t1=110.0, t2=120.0)
        k.update(kw)
        return k

    def test_gunde_ilk3_liste_sirasi(self):
        S = I.oku()
        kay = [self.kayit(t) for t in 'ABCDE']
        TR = {'haftalik': {'long': [{'t': t} for t in 'EDCBA']}}
        self.assertEqual(I.sinyal_topla(S, kay, TR, '2026-12-22'), 3)
        self.assertEqual([s['t'] for s in S['sinyaller']], ['E', 'D', 'C'])
        self.assertEqual(I.sinyal_topla(S, kay, TR, '2026-12-22'), 0)   # aynı gece ikinci çalışma

    def test_baslangic_oncesi_ve_odak_alinmaz(self):
        S = I.oku()
        kay = [self.kayit('A', acildi='2026-12-18'), self.kayit('B', odak=True)]
        self.assertEqual(I.sinyal_topla(S, kay, {'haftalik': {'long': [{'t': 'A'}, {'t': 'B'}]}}, '2026-12-22'), 0)

    def test_geri_doldurma_bir_kez(self):
        S = I.oku()
        kay = [self.kayit('A', acildi='2026-12-19', giris_t='2026-12-18', son_t='2026-12-19', sinyal='2026-12-18')]
        self.assertEqual(I.geri_doldur(S, kay, ['haftalik|A|2026-12-18']), 1)
        self.assertEqual(I.geri_doldur(S, kay, ['haftalik|A|2026-12-18']), 0)


if __name__ == '__main__':
    unittest.main()
