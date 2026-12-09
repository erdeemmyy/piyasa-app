"""Nihai algoritma: her gun icin uc durumdan biri -> AYI (riskten kac) / FIRSAT (dip alim) / NOTR.

1) Ayi riski  : P(onumuzdeki 60 islem gununde >= %10 dusus). Yuruyen (walk-forward) IC-agirlikli model.
                Sinyal: olasilik, kendi GECMIS dagiliminin %90'lik diliminin ustunde ve son 10 gunun cogunda oyle.
2) Firsat     : kapitulasyon + donus kurali (ogrenilmez, sabit):
                (a) son 30 gunde 1 yillik zirveden >= %10 dusus VE VIX >= 30 gorulmus  (teslimiyet)
                (b) VIX, 30 gunluk zirvesinin %75'ine veya altina gerilemis            (panik sonuyor)
                (c) fiyat 20 gunluk ortalamasinin ustunde                              (donus teyidi)
                (d) ayi sinyali kapali                                                 (dusen bicak filtresi)
Tum parametreler 2002-2017 gelistirme doneminde secildi ve 2018 sonrasi icin donduruldu.
"""
from __future__ import annotations
import numpy as np
import pandas as pd
from . import features2 as F2, model as M, episodes as E
from .data import MARKET

BEAR_FEATS = ["trend_break", "trend_200", "stress_up", "credit_chg", "credit_lvl", "curve_inv", "late_cycle",
              "top_div", "rvol", "vix_abs", "breadth_200", "news_lvl", "news_d", "mom_252", "dd_252", "vix_term"]
NEWS_FEATS = ["news_lvl", "news_d"]
SECTOR_FEATS = ["own_trend_50", "own_trend_200", "own_mom_252", "own_dd_252", "own_rvol", "rel_str"]
P = dict(horizon=60, dd_thr=-0.10, q=0.90, smooth=10, min_train=1250, refit=63,
         opp_dd=-0.10, opp_vix=30.0, opp_win=30, opp_vix_rev=0.75, opp_ma=20)


def build_market_X(y, fred, fg, news_sffed):
    mf = F2.market_features(y, fred, fg, news_sffed)
    return pd.concat([mf, F2.interaction_features(mf, y)], axis=1)


def bear_probability(X, price, feats, lag=1, start="2002-01-01", end=None):
    lab = F2.labels(price, P["horizon"], lag, P["dd_thr"])
    Xf = X[feats] if end is None else X[feats].loc[:end]
    o = M.walk_forward_ic(Xf, lab["bear"], P["horizon"], lag, min_train=P["min_train"], refit=P["refit"], start=start)
    return o


def bear_signal(p_bear: pd.Series, index) -> pd.Series:
    pb = p_bear.dropna()
    thr = E.expanding_threshold(pb, P["q"])
    raw = (pb > thr).where(thr.notna())
    sm = (raw.rolling(P["smooth"], min_periods=P["smooth"]).mean() >= 0.5)
    return sm.reindex(index).fillna(False).astype(bool)


def opportunity_signal(price: pd.Series, vix: pd.Series, bear_on: pd.Series) -> pd.Series:
    dd = price / price.rolling(252, min_periods=120).max() - 1
    w = P["opp_win"]
    setup = (dd.rolling(w).min() <= P["opp_dd"]) & (vix.rolling(w).max() >= P["opp_vix"])
    trig = (vix <= P["opp_vix_rev"] * vix.rolling(w).max()) & (price > price.rolling(P["opp_ma"]).mean())
    return (setup & trig & ~bear_on.reindex(price.index).fillna(False)).astype(bool)


def run_asset(y, Xm, asset, use_news=True, end=None, start="2002-01-01"):
    """Bir varlik (SPY veya sektor ETF'i) icin p_bear, ayi ve firsat sinyallerini uretir."""
    yy = y if end is None else y.loc[:end]
    price = yy[asset].dropna()
    feats = [f for f in BEAR_FEATS if use_news or f not in NEWS_FEATS]
    X = Xm[feats]
    if asset != MARKET:
        X = pd.concat([X, F2.sector_features(y, asset)[SECTOR_FEATS]], axis=1)
        feats = feats + SECTOR_FEATS
    X = X.reindex(price.index)
    o = bear_probability(X, price, feats, start=start, end=end)
    bear_on = bear_signal(o.p_up, price.index)
    opp_on = opportunity_signal(price, yy["^VIX"].reindex(price.index).ffill(), bear_on)
    out = pd.DataFrame({"fiyat": price, "p_ayi": o.p_up.reindex(price.index), "ayi": bear_on, "firsat": opp_on})
    out["durum"] = np.where(out.ayi, "AYI", np.where(out.firsat, "FIRSAT", "NOTR"))
    out.attrs["weights"] = o.attrs["weights"]
    return out
