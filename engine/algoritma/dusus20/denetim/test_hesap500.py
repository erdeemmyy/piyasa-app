"""#21 denetimi · hesap500 takvim/sinyal hizası regresyon testi.  python3 -I test_hesap500.py"""
import unittest
import numpy as np, pandas as pd
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hesap500 import hesap, takvim_denetle


def veri(n=90, tohum=21):
    g = pd.bdate_range("2013-01-02", periods=n)
    r = np.random.default_rng(tohum)
    s = pd.Series(100 * np.cumprod(1 + r.normal(0, .01, n)), index=g).round(6)
    p = pd.DataFrame({"base": r.uniform(0, .4, n), "split": r.uniform(0, .4, n)}, index=g)
    return p, s


class Test(unittest.TestCase):
    def test_tam_takvim_calisir(self):
        p, s = veri()
        n, son = hesap(p, s, "base", "sonra", True)
        self.assertGreater(son, 0)

    def test_eksik_satir_reddedilir(self):
        p, s = veri()
        with self.assertRaises(ValueError):
            hesap(p.drop(p.index[10]), s, "base", "sonra", True)

    def test_fazla_satir_reddedilir(self):
        p, s = veri()
        with self.assertRaises(ValueError):
            hesap(p, s.drop(s.index[10]), "base", "sonra", True)

    def test_sirasiz_ve_tekrar_reddedilir(self):
        p, s = veri()
        with self.assertRaises(ValueError):
            takvim_denetle(p.iloc[::-1], s)
        with self.assertRaises(ValueError):
            takvim_denetle(pd.concat([p, p.iloc[[5]]]).sort_index(), s)

    def test_sinyal_tarihle_okunur(self):
        # 0. ve 20. karar günlerinin sinyali yalnız önceki seansın tarihinden gelir: başka bir günü değiştirmek sonucu değiştirmez
        p, s = veri()
        p["base"] = 0.0                                            # her karar günü tam SPY
        a = hesap(p, s, "base", "sonra", True)
        q = p.copy(); q.iloc[1, 0] = 0.99; q.iloc[21, 0] = 0.99   # karar günlerinin ERTESİ (işlem günleri) → etkisiz olmalı
        self.assertEqual(a, hesap(q, s, "base", "sonra", True))
        q = p.copy(); q.iloc[0, 0] = 0.99; q.iloc[20, 0] = 0.99   # karar günleri → değişmeli
        self.assertNotEqual(a, hesap(q, s, "base", "sonra", True))


    def test_gecersiz_olasilik_reddedilir(self):
        for kotu in (np.nan, np.inf, -np.inf, -0.01, 1.01, "x"):
            p, s = veri()
            p["base"] = p["base"].astype(object)
            p.iloc[0, 0] = kotu
            with self.assertRaises(ValueError, msg=repr(kotu)):
                hesap(p, s, "base", "sonra", True)

    def test_sinir_olasiliklar_kabul(self):
        p, s = veri()
        p.iloc[0, 0] = 0.0; p.iloc[20, 0] = 1.0
        hesap(p, s, "base", "sonra", True)


if __name__ == "__main__":
    unittest.main()
