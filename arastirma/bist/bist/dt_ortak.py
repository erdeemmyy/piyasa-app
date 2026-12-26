"""Dip/tepe modeli icin ABD kodundan (../piyasa-yonu/dip_tepe) yeniden kullanilanlar ve BIST ozellikleri."""
import os, sys
import numpy as np, pandas as pd
PY = os.environ.get("PF_PIYASA_DIR", "/mnt/project-files/piyasa-yonu")
for p in (PY, os.path.join(PY, "dip_tepe"), os.path.join(PY, "hisse")):
    if p not in sys.path:
        sys.path.insert(0, p)
from etiket import etiketle, zigzag            # noqa: E402,F401
from fit import walk, esik_genisleyen, model, temiz   # noqa: E402,F401
from onceden import onceden_etiket, dongu     # noqa: E402,F401
from ozellik import teknik, genislik, rsi     # noqa: E402,F401
from . import ortak

BURA = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def tcmb():
    """TCMB gecelik faiz (FRED IRSTCI01TRM156N) ve TUFE yillik (CPALTT01TRM659N); aylik, 2 ay yayin gecikmesi."""
    f = pd.read_csv(os.path.join(BURA, "data", "fred_IRSTCI01TRM156N.csv"), index_col=0, parse_dates=True).iloc[:, 0]
    c = pd.read_csv(os.path.join(BURA, "data", "fred_CPALTT01TRM659N.csv"), index_col=0, parse_dates=True).iloc[:, 0]
    f.index = f.index + pd.offsets.MonthEnd(2); c.index = c.index + pd.offsets.MonthEnd(2)
    return f, c


def dis_ozellik(idx, ek, kur):
    """Turkiye'ye ozgu ve kuresel ozellikler (hepsi t gununde bilinen)."""
    X = pd.DataFrame(index=idx)
    k = kur.reindex(idx).ffill()
    for n in (5, 20, 60, 250):
        X[f"kur_r{n}"] = k.pct_change(n)
    X["kur_oyn20"] = k.pct_change().rolling(20).std() * np.sqrt(252)
    X["kur_ma200"] = k / k.rolling(200).mean() - 1
    vix = ek["^VIX"].reindex(idx).ffill()
    X["vix"] = vix; X["vix_ort60"] = vix / vix.rolling(60).mean(); X["vix_zirve120_oran"] = vix / vix.rolling(120).max()
    for s in ("SPY", "EEM"):
        p = ek[s].reindex(idx).ffill()
        X[f"{s}_ma200"] = p / p.rolling(200).mean() - 1; X[f"{s}_r20"] = p.pct_change(20); X[f"{s}_dd252"] = p / p.rolling(252).max() - 1
    g = ek["GC=F"].reindex(idx).ffill(); X["altin_r60"] = g.pct_change(60)
    if "BZ=F" in ek:
        b = ek["BZ=F"].reindex(idx).ffill(); X["brent_r60"] = b.pct_change(60)
    xb = (ek["XBANK.IS"] / ek["XU100.IS"]).reindex(idx).ffill(); X["banka_goreli_r20"] = xb.pct_change(20); X["banka_goreli_r60"] = xb.pct_change(60)
    abd = ortak.abd_durum(idx).shift(1)
    X["abd_ayi"] = (abd == "AYI").astype(float); X["abd_firsat"] = (abd == "FIRSAT").astype(float)
    f, c = tcmb()
    fr = f.reindex(idx, method="ffill"); cr = c.reindex(idx, method="ffill")
    X["tcmb_faiz"] = fr; X["tcmb_faiz_deg250"] = fr - fr.shift(250); X["tcmb_faiz_deg60"] = fr - fr.shift(60)
    X["tufe_yillik"] = cr; X["reel_faiz"] = fr - cr
    return X
