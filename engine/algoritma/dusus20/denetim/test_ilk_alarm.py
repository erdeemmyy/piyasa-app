"""ilk_alarm_kural testleri: python3 -I test_ilk_alarm.py (pytest ile de çalışır)."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ilk_alarm_kural import kural_agirlik, takvim_agirlik, kapsama, gecer


def test_sure_uzamaz_ve_yenileme():
    b = np.zeros(60, bool); b[3] = True; b[10] = True      # blok içindeki yeni bayrak süreyi uzatmaz
    w, bas = kural_agirlik(b)
    assert bas == [3] and (w[3:23] == .5).all() and w[23] == 1 and w[2] == 1
    b[23] = True                                           # t+20 günü bayrak → yenileme, kesintisiz yarım
    w, bas = kural_agirlik(b)
    assert bas == [3, 23] and (w[3:43] == .5).all() and w[43] == 1


def test_takvim():
    b = np.zeros(45, bool); b[5] = True; b[20] = True
    w, bas = takvim_agirlik(b)
    assert bas == [20] and (w[20:40] == .5).all() and w[5] == 1


def test_kapsama_sinirlari():
    # blok t=10: kapsar 12…31
    kap, tam, bos, eksik = kapsama([10], {"a": 11, "b": 12, "c": 31, "d": 32}, son=100)
    assert kap == {"b", "c"} and tam == [10] and bos == [] and eksik == []
    # yenilemede aynı olay bir kez; ihlalsiz blok; eksik blok
    kap, tam, bos, eksik = kapsama([10, 30, 70, 90], {"a": 25}, son=100)
    assert kap == {"a"} and tam == [10, 30, 70] and bos == [30, 70] and eksik == [90]
    # eksik blok: son günden sonraki ihlal kapsanmaz (t=90, son=100 → yalnız 100)
    kap, tam, bos, eksik = kapsama([90], {"x": 100, "y": 101}, son=100)
    assert kap == {"x"} and eksik == [90] and tam == []


def test_gecer_kesisim():
    son = np.full(20, 10.0); dd = np.full(20, -1.0)
    s1 = np.r_[np.full(15, 5.0), np.full(5, 20.0)]; d1 = np.full(20, -2.0)      # 1. kıyas: ilk 15'te geçiyor
    s2 = np.r_[np.full(5, 20.0), np.full(15, 5.0)]; d2 = np.full(20, -2.0)      # 2. kıyas: son 15'te geçiyor
    assert gecer(son, dd, [(s1, d1)]) == (15, True)
    assert gecer(son, dd, [(s1, d1), (s2, d2)]) == (10, False)                # ayrı 15/20, ortak 10/20 → geçmez
    assert gecer(son, dd, [(son, dd)]) == (0, False)                          # eşitlik geçmek değil


if __name__ == "__main__":
    for ad, f in list(globals().items()):
        if ad.startswith("test_"):
            f(); print("geçti", ad)
