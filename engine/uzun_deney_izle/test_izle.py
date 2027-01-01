"""izle.py sınaması. Çalıştırma: engine/uzun_deney_izle içinde python -m unittest test_izle"""
import unittest
from decimal import Decimal as D

import izle


class Oyna(unittest.TestCase):
    def test_gecis_gunu_fiyatsiz_pozisyon_tutulur(self):
        # ChatGPT #16 (yorum 8276842260): A %5 payla 100'den alınır, geçiş günü A'nın fiyatı yok, ertesi gün 50; B yatay.
        gunler = ['2027-01-04', '2027-01-05', '2027-01-06']
        F = {'A': {'2027-01-04': D('100'), '2027-01-06': D('50')},
             'B': {g: D('10') for g in gunler}}
        kur = [('2027-01-04', {'A': D('0.05'), 'B': D('0.05')}), ('2027-01-05', {'B': D('0.05')})]
        seri, kesik = izle.oyna(gunler, F, kur)
        self.assertEqual(seri[-1][1], D('9750.00'))
        self.assertIn('A', kesik)
        self.assertEqual(seri[1][1], D('10000.00'))   # geçiş günü A son fiyatında (100) değerlenir

    def test_fiyatsiz_pozisyon_yeni_butceye_katilmaz(self):
        gunler = ['2027-01-04', '2027-01-05']
        F = {'A': {'2027-01-04': D('100')}, 'B': {g: D('10') for g in gunler}}
        kur = [('2027-01-04', {'A': D('0.5')}), ('2027-01-05', {'B': D('1')})]
        seri, _ = izle.oyna(gunler, F, kur)
        # A'nın 5.000 $'ı bekliyor; B yalnız serbest 5.000 $ ile alınır
        self.assertEqual(seri[-1][1], D('10000.00'))

    def test_sade_al_tut(self):
        gunler = ['2027-01-04', '2027-01-05']
        F = {'SPY': {'2027-01-04': D('500'), '2027-01-05': D('550')}}
        seri, kesik = izle.oyna(gunler, F, [('2027-01-04', {'SPY': D(1)})])
        self.assertEqual(seri[-1][1], D('11000.00'))
        self.assertEqual(kesik, [])


class Giris(unittest.TestCase):
    GUN = ['2026-12-31', '2027-01-04', '2027-01-05', '2027-01-06', '2027-01-07', '2027-01-08']

    def test_gec_alinan_goruntu_once_girmez(self):
        # ChatGPT #16 yorum 8277842066: 31 Ara kapanışlı görüntü 6 Ocak'ta alınmış; 4 Ocak girişi geçersiz
        g = dict(close='2026-12-31', built='2027-01-06T05:49Z')
        self.assertEqual(izle.izle_giris_veri(g, self.GUN), '2027-01-06')
        g2 = dict(close='2026-12-31', built='2027-01-06T22:10Z')      # kapanıştan sonra alınmış
        self.assertEqual(izle.izle_giris_veri(g2, self.GUN), '2027-01-07')

    def test_zamaninda_alinan_goruntu(self):
        g = dict(close='2026-12-31', built='2027-01-01T05:49Z')
        self.assertEqual(izle.izle_giris_veri(g, self.GUN), '2027-01-04')
        self.assertEqual(izle.izle_giris_gozlem(g, self.GUN), '2027-01-05')


if __name__ == '__main__':
    unittest.main()
