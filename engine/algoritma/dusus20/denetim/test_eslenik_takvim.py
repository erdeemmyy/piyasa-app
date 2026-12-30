"""eslenik_takvim_kontrol'deki GERÇEK DD işlevlerini sınar (yerel kopya yok).
Modül içe aktarılınca ağır kısım (__main__) çalışmaz."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eslenik_takvim_kontrol as E

YUV = -1.07e-14     # 2016-19'da gözlenen yuvarlama farkı (puan)


def test_varsayilan_tolerans():
    assert E.TOL == 1e-9
    b = -26.8082
    assert not (b + YUV >= b)                       # toleranssız float: "derin"
    assert E.dd_derin_degil(b + YUV, b)             # varsayılan tolerans: eşit sayılır
    assert not E.dd_derin_degil(b - 0.01, b)        # gerçek fark: derin
    assert not E.dd_derin_degil(b - 1e-6, b)        # toleransın üstü: derin
    assert E.dd_derin_degil(b + 0.5, b)             # daha sığ: derin değil


def test_dd_satiri_l85():
    b = -26.8082
    dt, df, fk = E.dd_satiri(b + YUV, b)
    assert dt and not df and abs(fk - YUV) < 1e-15
    dt, df, fk = E.dd_satiri(b - 0.2, b)
    assert not dt and not df
    dt, df, fk = E.dd_satiri(b, b)
    assert dt and df and fk == 0


def test_tolerans_sifirlanirsa_yakalanir():
    """Varsayılan tolerans 0'a çekilirse test düşmeli (üçüncü tarafın denemesi)."""
    eski = E.dd_derin_degil.__defaults__
    try:
        E.dd_derin_degil.__defaults__ = (0.0,)
        assert not E.dd_derin_degil(-26.8082 + YUV, -26.8082)
        assert not E.dd_satiri(-26.8082 + YUV, -26.8082)[0]
    finally:
        E.dd_derin_degil.__defaults__ = eski
