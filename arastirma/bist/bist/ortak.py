"""Ortak yardimcilar: performans ozeti, USD nakit getirisi, ABD piyasa durumu."""
import os
import numpy as np
import pandas as pd

PY_DIR = os.environ.get("PF_PIYASA_DIR", "/mnt/project-files/piyasa-yonu")
DONEMLER = [("2006-01-01", "2015-12-31"), ("2016-01-01", "2026-12-31")]


def nakit_getiri(idx):
    """USD nakit: 3 aylik ABD hazine bonosu (FRED DTB3), gunluk."""
    f = pd.read_csv(os.path.join(PY_DIR, "data", "fred.csv"), index_col=0, parse_dates=True)["DTB3"]
    return (f.reindex(idx, method="ffill").fillna(0) / 100 / 252)


def abd_durum(idx):
    d = pd.read_csv(os.path.join(PY_DIR, "results", "v4_sinyaller_SP500.csv"), index_col=0, parse_dates=True)["durum"]
    return d.reindex(idx, method="ffill")


def ozet(r, ad="", maruz=None):
    r = r.fillna(0)
    if len(r) < 20:
        return dict(ad=ad)
    y = len(r) / 252
    eq = (1 + r).cumprod()
    cagr = eq.iloc[-1] ** (1 / y) - 1
    vol = r.std() * np.sqrt(252)
    out = dict(ad=ad, bas=str(r.index[0].date()), bit=str(r.index[-1].date()), yillik=100 * cagr, oynaklik=100 * vol,
               sharpe=(r.mean() * 252) / vol if vol > 0 else np.nan, azami_dusus=100 * (eq / eq.cummax() - 1).min())
    if maruz is not None:
        out["piyasada"] = 100 * maruz.reindex(r.index).fillna(0).mean()
    return out


def tablo(satirlar):
    return pd.DataFrame(satirlar).round(2)
