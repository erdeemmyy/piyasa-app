"""Surum 3 - kural tabanli durum makinesi: NORMAL / AYI / FIRSAT.

Hicbir agirlik veriden ogrenilmez; tum esikler sabittir (asagidaki P sozlugu). Her gunun durumu yalnizca
o gunun kapanisina kadar bilinen verilerle hesaplanir (kayan ortalamalar, gecikmeli FRED serileri).

AYI'ya giris (ikisinden biri):
  YAVAS : fiyat son 10 gunun >= 8'inde 200 gunluk ortalamanin altinda  VE
          (kredi farki son 60 gunde >= 0.20 puan acilmis  VEYA  getiri egrisi (10y-3a) son 18 ayda terslesmis)
  HIZLI : VIX > 1.3 x kendi 60 gunluk ortalamasi VE VIX > 22  VE fiyat < 50 gunluk ortalama VE zirveden dusus <= -%7
FIRSAT (dip alim) tetigi:
  son 30 gunde zirveden >= %10 dusus VE VIX >= 30 gorulmus (teslimiyet)
  VE VIX 30 gunluk zirvesinin %75'ine gerilemis (panik sonuyor) VE fiyat > 20 gunluk ortalama (donus teyidi)
FIRSAT'tan AYI'ya donus (basarisiz dip): fiyat, tetik anindaki son 60 gunun en dusuk kapanisinin altina inerse.
NORMAL'e donus: fiyat son 10 gunun >= 8'inde 200 gunluk ortalamanin ustunde VE 50 gunluk ortalamanin ustunde.
NORMAL durumdayken yeni FIRSAT tetigi icin onceki FIRSAT girisinden en az 60 islem gunu gecmis olmali.
Istege bagli haber bozucusu: D_t <= news_thr ise HIZLI kosuldaki VIX sarti yerine gecer (haber soku).
"""
from __future__ import annotations
import numpy as np
import pandas as pd

P = dict(ma_slow=200, persist=10, persist_min=8, credit_win=60, credit_widen=0.20, curve_win=378,
         vix_ratio=1.3, vix_ma=60, vix_min=22.0, ma_fast=50, fast_dd=-0.07,
         opp_win=30, opp_dd=-0.10, opp_vix=30.0, opp_vix_rev=0.75, opp_ma=20, ref_low_win=60,
         news_thr=-0.76, cooldown=60)


def conditions(price: pd.Series, vix: pd.Series, baa: pd.Series, curve3m: pd.Series,
               news_d: pd.Series | None = None) -> pd.DataFrame:
    idx = price.index
    vix = vix.reindex(idx).ffill()
    baa = baa.reindex(idx, method="ffill").shift(2)          # FRED yayin gecikmesi
    c3 = curve3m.reindex(idx, method="ffill").shift(1)
    ma200, ma50, ma20 = (price.rolling(n).mean() for n in (P["ma_slow"], P["ma_fast"], P["opp_ma"]))
    dd = price / price.rolling(252, min_periods=120).max() - 1
    below = (price < ma200).where(ma200.notna())
    c = pd.DataFrame(index=idx)
    c["below_persist"] = below.rolling(P["persist"]).sum() >= P["persist_min"]
    c["above_persist"] = ((1 - below).rolling(P["persist"]).sum() >= P["persist_min"]) & (price > ma50)
    c["credit_widening"] = (baa - baa.shift(P["credit_win"])) >= P["credit_widen"]
    c["curve_inverted"] = c3.rolling(P["curve_win"], min_periods=60).min() < 0
    c["slow"] = c.below_persist & (c.credit_widening | c.curve_inverted)
    vol_shock = (vix > P["vix_ratio"] * vix.rolling(P["vix_ma"]).mean()) & (vix > P["vix_min"])
    weak = (price < ma50) & (dd <= P["fast_dd"])
    c["fast"] = vol_shock & weak
    if news_d is not None:
        c["fast_news"] = (news_d.reindex(idx) <= P["news_thr"]) & weak
    w = P["opp_win"]
    c["opp"] = ((dd.rolling(w).min() <= P["opp_dd"]) & (vix.rolling(w).max() >= P["opp_vix"])
                & (vix <= P["opp_vix_rev"] * vix.rolling(w).max()) & (price > ma20))
    c["ref_low"] = price.rolling(P["ref_low_win"]).min()
    c["dd"] = dd
    return c


def run(price, vix, baa, curve3m, news_d=None, use_news=False, use_fast=True, opp_exits_bear=True) -> pd.DataFrame:
    price = price.dropna()
    c = conditions(price, vix, baa, curve3m, news_d)
    state, ref, last_opp = "NORMAL", np.nan, -10**9
    states, reasons = [], []
    pv = price.values
    fast = (c.fast | c.fast_news).values if (use_news and "fast_news" in c) else c.fast.values
    if not use_fast:
        fast = np.zeros(len(price), bool)
    slow, opp, rec, rl = c.slow.values, c.opp.values, c.above_persist.values, c.ref_low.values
    for i in range(len(price)):
        why = ""
        if state == "NORMAL":
            if opp[i] and i - last_opp >= P["cooldown"]:
                state, ref, why, last_opp = "FIRSAT", rl[i], "teslimiyet+donus", i
            elif fast[i]:
                state, why = "AYI", "hizli"
            elif slow[i]:
                state, why = "AYI", "yavas"
        elif state == "AYI":
            if opp[i] and opp_exits_bear:
                state, ref, why, last_opp = "FIRSAT", rl[i], "teslimiyet+donus", i
            elif rec[i]:
                state, why = "NORMAL", "200g ustu"
        else:  # FIRSAT
            if pv[i] < ref:
                state, why = "AYI", "basarisiz dip"
            elif rec[i]:
                state, why = "NORMAL", "200g ustu"
        states.append(state); reasons.append(why)
    out = pd.DataFrame({"fiyat": price, "durum": states, "neden": reasons}, index=price.index)
    out["ayi"] = out.durum == "AYI"
    out["firsat_giris"] = (out.durum == "FIRSAT") & (out.durum.shift(1) != "FIRSAT")
    # Durumdan bagimsiz ham bayraklar (olay calismasi icin): tetigin ilk gunu, 60 gun icinde tekrar sayilmaz
    for name, arr in (("firsat_bayrak", c.opp.values), ("sok_bayrak", c.fast.values)):
        flag, last = np.zeros(len(price), bool), -10**9
        for i in np.flatnonzero(arr):
            if i - last >= P["cooldown"]:
                flag[i] = True; last = i
        out[name] = flag
    return out


def spells(out: pd.DataFrame, state="AYI") -> pd.DataFrame:
    """Her AYI donemi: giris/cikis tarihi ve fiyatlari. fayda = giris fiyati / cikis fiyati - 1 (>0: daha ucuza geri alindi)."""
    s = (out.durum == state).astype(int)
    starts = out.index[(s.diff() == 1) | ((s == 1) & (s.shift(1).isna()))]
    rows = []
    for a in starts:
        after = out.loc[a:]
        ends = after.index[after.durum != state]
        b = ends[0] if len(ends) else out.index[-1]
        seg = out.fiyat[a:b]
        rows.append({"giris": a.date(), "cikis": b.date() if len(ends) else None, "neden": out.neden[a],
                     "cikis_nedeni": out.neden[b] if len(ends) else "", "gun": len(seg) - 1,
                     "giris_fiyat": seg.iloc[0], "cikis_fiyat": seg.iloc[-1],
                     "fayda": seg.iloc[0] / seg.iloc[-1] - 1, "donem_ici_en_dusuk": seg.min() / seg.iloc[0] - 1})
    return pd.DataFrame(rows)
