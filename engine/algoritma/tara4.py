"""Tur 4: teknik kurallar + fiyat dışı veri (makro.py) birlikte; aynı yürüyen seçim ve örneklem dışı dönem (tara2.py).
  python algoritma/tara4.py abd|bist     -> sonuclar/<piyasa>_t4_*.csv"""
import os, sys, itertools
BURA = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BURA)
import tara2 as T2, makro as MK


def ek_abd(E):
    import veri
    vix = veri.yukle("abd")["vix"]; mk = MK.abd_makro(E.index, vix)
    out = []
    for a, g in MK.IZGARA_ABD.items():
        for v in itertools.product(*g.values()): out.append((a, dict(zip(g, v)), MK.AILE_ABD[a], mk))
    return out


def ek_bist(E):
    mk = MK.bist_makro(E.index); out = []
    for a, g in MK.IZGARA_BIST.items():
        for v in itertools.product(*g.values()): out.append((a, dict(zip(g, v)), MK.AILE_BIST[a], mk))
    return out


if __name__ == "__main__":
    piy = sys.argv[1]
    T2.main(piy, ek=ek_abd if piy == "abd" else ek_bist, on="t4")
