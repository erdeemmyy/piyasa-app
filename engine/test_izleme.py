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


if __name__ == '__main__':
    unittest.main()
