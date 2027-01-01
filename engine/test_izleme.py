"""izleme.py sınaması (denetim A01, 19 Ara 2026). Çalıştırma: python -m unittest test_izleme (engine/ içinde)."""
import unittest

import numpy as np
import pandas as pd

import izleme


class Secim(unittest.TestCase):
    def test_sonucu_belirsiz_aday_yerine_yedek_girmez(self):
        Y = pd.DataFrame(dict(gun=pd.to_datetime(['2026-12-01'] * 3), t=['A', 'B', 'C'], hacim=[3.0, 2.0, 1.0], R60=[np.nan, 0.5, -1.0]))
        S = izleme.secim(Y, 1)
        self.assertEqual(list(S.t), ['A'])                   # en hacimli A seçilir, sonucu boş olsa da
        self.assertEqual(len(S.dropna(subset=['R60'])), 0)   # B yedek olarak girmez

    def test_ilk3_gun_gun(self):
        Y = pd.DataFrame(dict(gun=pd.to_datetime(['2026-12-01'] * 4 + ['2026-12-04'] * 2), t=list('ABCDEF'),
                              hacim=[4.0, 3.0, 2.0, 1.0, 1.0, 2.0], R10=[0.1, np.nan, 0.2, 0.3, 0.4, 0.5]))
        S = izleme.secim(Y, 3)
        self.assertEqual(sorted(S.t), ['A', 'B', 'C', 'E', 'F'])

    def test_bos(self):
        self.assertEqual(len(izleme.secim(pd.DataFrame(columns=['gun', 'hacim']), 3)), 0)


class Maliyet(unittest.TestCase):
    def test_r_net(self):
        self.assertAlmostEqual(izleme.r_net(dict(R=1.0, giris=100.0, stop=90.0)), 0.98)
        self.assertIsNone(izleme.r_net(dict(R=1.0, giris=100.0, stop=100.0)))
        self.assertIsNone(izleme.r_net(dict(R=None, giris=100.0, stop=90.0)))


class Kurulum(unittest.TestCase):
    def test_diger_tur_toplamla_tutar(self):
        # 19 Ara sonrası eski adlı 'Geri çekilme' kayıtları Toplam'a girip satırlarda görünmüyordu (1 Oca 2027 haftalık rapor)
        def k(t, tip, R=None, anlik=None):
            return dict(w='haftalik', t=t, side='LONG', giris_t='2026-12-22', acildi='2026-12-21', durum='acik' if R is None else 'stop',
                        tip=tip, R=R, anlik=anlik, giris=100.0, stop=90.0)
        kay = [k('A', 'Kırılım', R=-1.0), k('B', 'Formasyon kırılımı', anlik=0.2), k('C', 'Geri çekilme', R=-1.0), k('D', 'Geri çekilme', anlik=0.1)]
        K = izleme.kurulum_canli(kay, {})['haftalik']['tip']
        self.assertEqual(K['diger']['n'], 1)
        self.assertEqual(K['diger']['acik'], 1)
        self.assertEqual(K['diger']['turler'], ['Geri çekilme'])
        toplam_n = sum(K[x]['n'] for x in izleme.TIPLER + ('diger',))
        toplam_acik = sum(K[x]['acik'] for x in izleme.TIPLER + ('diger',))
        self.assertEqual((toplam_n, toplam_acik), (K['hepsi']['n'], K['hepsi']['acik']))


if __name__ == '__main__':
    unittest.main()
