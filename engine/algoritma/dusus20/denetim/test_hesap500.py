"""#21 denetimi · hesap500 takvim/sinyal hizası regresyon testi.  python3 -I test_hesap500.py"""
import unittest
import numpy as np, pandas as pd
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hesap500 import hesap, takvim_denetle, alim_sinirla, kr, SAB, ORAN, PAY
from decimal import Decimal as D, ROUND_DOWN


def veri(n=90, tohum=21):
    g = pd.bdate_range("2013-01-02", periods=n)
    r = np.random.default_rng(tohum)
    s = pd.Series(100 * np.cumprod(1 + r.normal(0, .01, n)), index=g).round(6)
    p = pd.DataFrame({"base": r.uniform(0, .4, n), "split": r.uniform(0, .4, n)}, index=g)
    return p, s


class TestKurus(unittest.TestCase):
    def test_16_51_ornegi(self):
        nakit, f, w = D("16.51"), D("1"), D("1")
        u = ((w * (nakit - SAB)) / (f * (1 + ORAN * w))).quantize(PAY, rounding=ROUND_DOWN)   # 'sonra' kipi, q = 0
        br = kr(u * f, True); self.assertEqual((u, br, kr(SAB + ORAN * br, True)), (D("14.995004"), D("15.00"), D("1.52")))
        self.assertGreater(br + kr(SAB + ORAN * br, True), nakit)                               # düzeltmesiz 1 kuruş açık
        u2 = alim_sinirla(nakit, u, f); b2 = kr(u2 * f, True); c2 = kr(SAB + ORAN * b2, True)
        self.assertLessEqual(b2 + c2, nakit)
        self.assertEqual((u2, b2, c2), (D("14.994999"), D("14.99"), D("1.51")))
        b3 = kr((u2 + PAY) * f, True); self.assertGreater(b3 + kr(SAB + ORAN * b3, True), nakit)  # en büyük uygun adet

    def test_acik_yoksa_degismez(self):
        for nakit, u, f in ((D("500"), D("3.1"), D("100")), (D("10"), D("-2"), D("7")), (D("16.52"), D("14.995004"), D("1"))):
            self.assertEqual(alim_sinirla(nakit, u, f), u)

    def test_rastgele_sinir(self):
        import random
        r = random.Random(16)
        for _ in range(3000):
            f = D(str(round(r.uniform(0.5, 600), 6))); nakit = D(str(round(r.uniform(2, 3000), 2)))
            u = ((nakit - SAB) / (f * (1 + ORAN))).quantize(PAY, rounding=ROUND_DOWN)
            if u <= 0:
                continue
            u2 = alim_sinirla(nakit, u, f); b = kr(u2 * f, True)
            self.assertLessEqual(b + kr(SAB + ORAN * b, True), nakit); self.assertLessEqual(u2, u)
            self.assertGreaterEqual(u2, u - (D("0.011") / f).quantize(PAY) - PAY)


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
