"""Surum 4 - surum 3 durum makinesi + (1) makro kapili AYI girisi, (2) kaliteli FIRSAT ile AYI'dan erken cikis,
(3) opsiyon piyasasindan ERKEN FIRSAT bayragi.

ERKEN FIRSAT (opsiyon panigi sonuyor) = teslimiyet kosulu (son 30 gunde zirveden >= %10 dusus ve VIX >= 30) VE
   [ VVIX son 20 gunde >= 120 gormus ve zirvesinin %85'ine gerilemis
     VEYA VIX9D/VIX son 10 gunde >= 1.10 gormus ve 1.00'in altina inmis ]
Makro kapi (AYI girisi icin): 3 aylik Hazine faizi son 250 gunde >= 0.25 puan dusmus (Fed indiriyor) VEYA yillik enflasyon > %3.
AYI'dan erken cikis: FIRSAT (veya ERKEN FIRSAT) bayragi geldiginde kalite puani >= min_puan ise.
Tum esikler sabittir; hicbiri optimize edilmedi (ilk secilen yuvarlak degerler)."""
from __future__ import annotations
import numpy as np
import pandas as pd
from . import regime3 as R3

P4 = dict(vvix_min=120.0, vvix_rev=0.85, vvix_win=20, v9_ratio=1.10, v9_win=10, tbill_cut=-0.25, infl_gate=3.0, min_puan=2, cooldown=60)


def _cool(arr, n):
    f, last = np.zeros(len(arr), bool), -10**9
    for i in np.flatnonzero(arr):
        if i - last >= n:
            f[i] = True; last = i
    return f


def early_opportunity(price, vix, vvix, vix9d) -> pd.Series:
    idx = price.index
    vix, vvix, vix9d = (s.reindex(idx, method="ffill") for s in (vix, vvix, vix9d))
    dd = price / price.rolling(252, min_periods=120).max() - 1
    setup = (dd.rolling(30).min() <= R3.P["opp_dd"]) & (vix.rolling(30).max() >= R3.P["opp_vix"])
    a = (vvix.rolling(P4["vvix_win"]).max() >= P4["vvix_min"]) & (vvix <= P4["vvix_rev"] * vvix.rolling(P4["vvix_win"]).max())
    r = vix9d / vix
    b = (r.rolling(P4["v9_win"]).max() >= P4["v9_ratio"]) & (r < 1.0)
    return (setup & (a | b)).fillna(False)


def run(price, vix, baa, curve3m, ctx, puan, vvix=None, vix9d=None, gate=True, quality_exit=True, early_exit=False,
        min_puan=None) -> pd.DataFrame:
    """ctx: context.context() ciktisi (tbill_degisim_250g, enflasyon_yillik); puan: context.firsat_puani()."""
    price = price.dropna(); idx = price.index
    mp = P4["min_puan"] if min_puan is None else min_puan
    c = R3.conditions(price, vix, baa, curve3m)
    cx = ctx.reindex(idx, method="ffill"); pu = puan.reindex(idx, method="ffill").values
    g = ((cx.tbill_degisim_250g <= P4["tbill_cut"]) | (cx.enflasyon_yillik > P4["infl_gate"])).values if gate else np.ones(len(idx), bool)
    early = early_opportunity(price, vix, vvix, vix9d).values if vvix is not None else np.zeros(len(idx), bool)
    slow, opp, rec, rl, pv = c.slow.values, c.opp.values, c.above_persist.values, c.ref_low.values, price.values
    state, ref, last_opp = "NORMAL", np.nan, -10**9
    states, why_ = [], []
    for i in range(len(idx)):
        why = ""
        if state == "NORMAL":
            if opp[i] and i - last_opp >= P4["cooldown"]:
                state, ref, why, last_opp = "FIRSAT", rl[i], "teslimiyet+donus", i
            elif slow[i] and g[i]:
                state, why = "AYI", "yavas+makro"
        elif state == "AYI":
            if quality_exit and opp[i] and pu[i] >= mp:
                state, ref, why, last_opp = "FIRSAT", rl[i], "kaliteli firsat", i
            elif early_exit and early[i] and pu[i] >= mp:
                state, ref, why, last_opp = "FIRSAT", rl[i], "erken firsat", i
            elif rec[i]:
                state, why = "NORMAL", "200g ustu"
        else:
            if pv[i] < ref:
                state, why = "AYI", "basarisiz dip"
            elif rec[i]:
                state, why = "NORMAL", "200g ustu"
        states.append(state); why_.append(why)
    out = pd.DataFrame({"fiyat": price, "durum": states, "neden": why_}, index=idx)
    out["ayi"] = out.durum == "AYI"
    out["firsat_bayrak"] = _cool(opp, P4["cooldown"]); out["erken_firsat_bayrak"] = _cool(early, P4["cooldown"])
    out["sok_bayrak"] = _cool(c.fast.values, P4["cooldown"])
    out["puan"] = pu; out["makro_kapi"] = g
    return out
