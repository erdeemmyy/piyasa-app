"""DD eşitlik toleransı: float yuvarlaması daha derin sayılmaz (eslenik_takvim_kontrol.dd_derin_degil ile aynı kural)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def dd_derin_degil(a, b, tol=1e-9):
    return a >= b - tol


def test_tolerans():
    a = -26.808200000000003; b = a + 1.11e-16 * 100
    assert not (a >= b) and dd_derin_degil(a, b)
    assert not dd_derin_degil(-27.0, -26.8)
    assert dd_derin_degil(-26.0, -26.8)


def test_kaynakla_ayni():
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "eslenik_takvim_kontrol.py")).read()
    assert "return a >= b - tol" in src and "TOL = 1e-9" in src
