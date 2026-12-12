"""pytest tests/  - gosterge dogrulugu ve look-ahead testi (veri/evren1.pkl gerekir)."""
import os, numpy as np, pandas as pd, pytest
from swing import gostergeler as g, stratejiler as st, backtest as bt

VERI = os.path.join(os.path.dirname(__file__), "..", "data", "evren1.pkl")


def test_rsi_sinirlar():
    c = pd.DataFrame({"a": np.cumsum(np.random.default_rng(0).normal(0, 1, 500)) + 100})
    r = g.rsi(c, 14).dropna()
    assert ((r >= 0) & (r <= 100)).all().all()
    yukselen = pd.DataFrame({"a": np.arange(1, 50, dtype=float)})
    assert g.rsi(yukselen, 14).iloc[-1, 0] == 100


def test_atr_pozitif():
    rng = np.random.default_rng(1); c = pd.DataFrame({"a": 100 + rng.normal(0, 1, 300).cumsum()})
    h, l = c + 1, c - 1
    assert (g.atr(h, l, c, 14).dropna() > 0).all().all()


@pytest.mark.skipif(not os.path.exists(VERI), reason="veri yok")
def test_look_ahead_yok():
    """Veriyi gecmis bir tarihte kesince o gunun skorlari tam veriyle ayni cikmali."""
    from swing import veri
    px = veri.panel_yukle(VERI)
    spy = px["Close"]["SPY"]
    px = {k: v.iloc[:, 5:45] for k, v in px.items()}
    kes = px["Close"].index[-300]
    tam = st.hazirla(px, pd.DataFrame({t: spy for t in px["Close"].columns}), spy)
    kp = {k: v.loc[:kes] for k, v in px.items()}
    kisa = st.hazirla(kp, pd.DataFrame({t: spy.loc[:kes] for t in kp["Close"].columns}), spy.loc[:kes])
    for ad, fn in st.STRATEJILER.items():
        a = fn(tam)[0].loc[kes]; b = fn(kisa)[0].loc[kes]
        pd.testing.assert_series_equal(a, b, check_names=False, rtol=1e-8)


def test_short_islem_yonu():
    """Short: fiyat duserse kar, stop yukarida tetiklenir."""
    O = np.array([[100.0], [100.0], [95.0], [90.0]]); H = O + 1; L = O - 1; C = O.copy()
    d, px, neden = bt._islem(O, H, L, C, 0, 1, 2, stop=104.0, hedef=None, acilista=True, yon=-1)
    assert neden == "sure" and px == 95.0
    O2 = np.array([[100.0], [100.0], [106.0]]); d, px, neden = bt._islem(O2, O2 + 1, O2 - 1, O2.copy(), 0, 1, 2, stop=104.0, hedef=None, yon=-1)
    assert neden == "stop" and px == 106.0      # gap: acilistan stop


@pytest.mark.skipif(not os.path.exists(VERI), reason="veri yok")
def test_kurallar_look_ahead_yok():
    from swing import veri
    px = veri.panel_yukle(VERI); spy = px["Close"]["SPY"]
    px = {k: v.iloc[:, 5:45] for k, v in px.items()}
    kes = px["Close"].index[-300]
    f = lambda P, s: pd.DataFrame({t: s for t in P["Close"].columns})
    tam = st.hazirla(px, f(px, spy), spy)
    kp = {k: v.loc[:kes] for k, v in px.items()}
    kisa = st.hazirla(kp, f(kp, spy.loc[:kes]), spy.loc[:kes])
    for ad in ["aylik_momentum_kurallar", "short_tepki"]:
        pd.testing.assert_series_equal(st.STRATEJILER[ad](tam)[0].loc[kes], st.STRATEJILER[ad](kisa)[0].loc[kes], check_names=False)


def test_oynaklik_carpani():
    r = pd.Series(np.r_[np.full(100, 0.002) * np.tile([1, -1], 50), np.full(100, 0.03) * np.tile([1, -1], 50)])
    c = bt.oynaklik_carpani(r, 0.12)
    assert c.iloc[90] == 1.0                     # dusuk oynaklik: tavan (kaldiracsiz)
    assert c.iloc[-1] < 0.5                      # yuksek oynaklik: kucult
    assert (c <= 1.0).all() and (c > 0).all()
