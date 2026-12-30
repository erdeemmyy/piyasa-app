"""abd_hissedip60 işaret testi: NaN içeri alınmaz, ortalama ve p aynı sonlu yarıyıllarla."""
import os, sys
import numpy as np, pytest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import abd_hissedip60 as H


def test_isaret_nan_hata():
    with pytest.raises(ValueError):
        H.isaret([1.0, np.nan, 2.0])


def test_sina_nan_disla():
    t = H.sina([1.0, np.nan, 2.0, 3.0])
    assert "dışlanan 1" in t and "n 3" in t and t.startswith("+2.00")
    assert "p yok" in H.sina([np.nan, 1.0])


def test_isaret_aynı_sonlu():
    v = np.array([1.0, 2.0, 3.0]); assert H.isaret(v) == H.isaret(list(v))


def test_yfark_hizali():
    import pandas as pd
    S = pd.DataFrame(dict(yy=["2001-1"] * 40, g60=1.0))                    # 2001-2'de sinyal kalmamış
    B = pd.DataFrame(dict(yy=["2001-1"] * 40 + ["2001-2"] * 40, g60=[0.5] * 40 + [9.0] * 40))
    g, yok = H.yfark(S, B, "g60", "g60")
    assert yok == 1 and list(g.index) == ["2001-1"] and g.iloc[0] == 0.5
    B2 = pd.DataFrame(dict(yy=["2001-3"] * 40, g60=0.0))                     # kıyası olmayan sinyal yarıyılı → NaN, sina dışlar
    g2, _ = H.yfark(S, B2, "g60", "g60")
    assert g2.isna().all() and "p yok" in H.sina(g2)
