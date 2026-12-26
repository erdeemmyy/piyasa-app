"""pytest tests/   (data/ klasorunde onbellek veri olmali; ag gerektirmez)"""
import json, pandas as pd, pytest
from phantom_direction.engine import Engine
from phantom_direction import data, regime4 as R4, context as C

@pytest.fixture(scope="module")
def eng():
    e = Engine("data"); e.load(); return e

def test_predict_shape(eng):
    r = eng.predict("spy")
    assert r["sembol"] == "SPY" and r["durum"] in {"NORMAL", "AYI", "FIRSAT"}
    for k in ("sinyal", "bayraklar", "firsat_kalite_puani", "makro", "opsiyon", "teknik", "tahmin", "uyari"):
        assert k in r
    assert set(r["tahmin"]["ufuklar"]) == {"6ay", "1yil", "5yil"} or r["tahmin"]["ufuklar"] != {}
    json.dumps(r)                                     # JSON'a cevrilebilir (NaN/numpy tipi yok)

def test_all_and_history(eng):
    a = eng.predict_all(); assert len(a["varliklar"]) == 12; json.dumps(a)
    h = eng.history("XLK", 30); assert h["gun_sayisi"] == 30; json.dumps(h)

def test_no_lookahead(eng):
    """Veriyi 2020-03-23'te kesince o gunun durumu, tam veriyle hesaplanan o gunun durumuyla ayni olmali."""
    cut = pd.Timestamp("2020-03-23"); y, fred, op = eng.y, eng.fred, eng.op
    p = y["SPY"].dropna(); full = eng._run("SPY")
    yc = y.loc[:cut]; ctx = C.context(yc, fred.loc[:cut], pd.read_csv("data/news_sffed.csv", index_col=0, parse_dates=True)["sffed_news"].loc[:cut])
    o = R4.run(p.loc[:cut], op["^VIX"].loc[:cut].reindex(p.loc[:cut].index, method="ffill"), fred.BAA10Y.loc[:cut], fred.T10Y3M.loc[:cut], ctx, C.firsat_puani(ctx),
               op["^VVIX"].loc[:cut], op["^VIX9D"].loc[:cut], gate=True, quality_exit=True, early_exit=False, min_puan=3)
    for col in ("durum", "erken_firsat_bayrak", "firsat_bayrak"):
        assert o[col].iloc[-1] == full[col].loc[cut], col
    assert (o.durum.tail(250).values == full.durum.loc[:cut].tail(250).values).all()

def test_known_history(eng):
    full = eng._run("SPY")
    assert full.durum.loc["2008-10-10"] == "AYI"              # 2008 cokusu
    assert full.erken_firsat_bayrak.loc["2020-03-23"]         # 2020 dibi, ayni gun
