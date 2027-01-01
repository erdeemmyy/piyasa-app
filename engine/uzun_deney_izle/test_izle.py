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

    def test_erken_kapanis_26_kasim_2027(self):
        # ChatGPT #16 yorum 8278784487: 26 Kas 2027 kapanış 13:00 ET = 18:00 UTC
        gun = ['2027-11-24', '2027-11-26', '2027-11-29']
        def g(saat):
            return dict(close='2027-11-24', built=f'2027-11-26T{saat}Z')
        self.assertEqual(izle.izle_giris_veri(g('17:59'), gun), '2027-11-26')
        self.assertEqual(izle.izle_giris_veri(g('18:00'), gun), '2027-11-29')
        self.assertEqual(izle.izle_giris_veri(g('18:30'), gun), '2027-11-29')

    def test_kis_kapanisi_21_utc(self):
        gun = ['2027-01-05', '2027-01-06', '2027-01-07']
        g = dict(close='2027-01-05', built='2027-01-06T20:30Z')
        self.assertEqual(izle.izle_giris_veri(g, gun), '2027-01-06')

    def test_yaz_kapanisi_20_utc(self):
        gun = ['2027-06-14', '2027-06-15', '2027-06-16']
        self.assertEqual(izle.izle_giris_veri(dict(close='2027-06-14', built='2027-06-15T19:59Z'), gun), '2027-06-15')
        self.assertEqual(izle.izle_giris_veri(dict(close='2027-06-14', built='2027-06-15T20:00Z'), gun), '2027-06-16')

    def test_erken_kapanis_2029(self):
        for onceki, gun, sonraki in (('2029-07-02', '2029-07-03', '2029-07-05'), ('2029-11-21', '2029-11-23', '2029-11-26'),
                                     ('2029-12-21', '2029-12-24', '2029-12-26')):
            gl = [onceki, gun, sonraki]
            self.assertTrue(gun in izle.ERKEN_KAPANIS)
            for saat, bek in (('17:59', gun), ('18:00', sonraki), ('18:30', sonraki)):   # 13:00 ET = 18:00 UTC (kış)
                if gun == '2029-07-03':
                    saat, bek = {'17:59': ('16:59', gun), '18:00': ('17:00', sonraki), '18:30': ('17:30', sonraki)}[saat]  # yaz: 17:00 UTC
                self.assertEqual(izle.izle_giris_veri(dict(close=onceki, built=f'{gun}T{saat}Z'), gl), bek, (gun, saat))

    def test_tablo_disi_yil_ihtiyatli(self):
        self.assertTrue(izle.tablo_disi('2030-03-05'))
        self.assertFalse(izle.tablo_disi('2029-03-05'))
        gl = ['2030-03-04', '2030-03-05', '2030-03-06']
        # tablo dışı yılda sınır 13:00 ET (18:00 UTC kış): 18:30Z'de alınan görüntü o gün giremez
        self.assertEqual(izle.izle_giris_veri(dict(close='2030-03-04', built='2030-03-05T18:30Z'), gl), '2030-03-06')
        self.assertEqual(izle.izle_giris_veri(dict(close='2030-03-04', built='2030-03-05T17:00Z'), gl), '2030-03-05')


if __name__ == '__main__':
    unittest.main()
