"""v2 modeller: ayi-riski ve firsat olasiliklari icin yuruyen (walk-forward) siniflandiricilar."""
from __future__ import annotations
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier


def walk_forward_proba(X: pd.DataFrame, yb: pd.Series, horizon: int, lag: int = 1, start="2002-01-01",
                       refit=63, kind="logit", min_train=1250, end=None, C=0.05) -> pd.Series:
    """i gunu tahmini icin egitim: yalnizca etiketi (i-1) kapanisinda kesinlesmis satirlar (j + lag + horizon <= i - 1).
    Olcekleme egitim kumesinden. Eksik gosterge = 0 (notr). Hiperparametreler sabit.
    `end` verilirse o tarihten sonrasi hic hesaplanmaz (dokunulmamis test donemi icin)."""
    Xc = X.loc[X.notna().sum(axis=1) >= 5]
    if end is not None:
        Xc = Xc.loc[:end]
    yv = yb.reindex(Xc.index).values
    Xv = Xc.fillna(0.0).values if kind == "logit" else Xc.values
    n = len(Xc)
    out = pd.Series(np.nan, index=Xc.index, name="p")
    first = max(min_train + lag + horizon + 1, int(Xc.index.searchsorted(pd.Timestamp(start))))
    for i in range(first, n, refit):
        e = i - (lag + horizon)
        ytr = yv[:e]; ok = ~np.isnan(ytr)
        if ok.sum() < min_train or len(np.unique(ytr[ok])) < 2:
            continue
        j = min(i + refit, n)
        if kind == "logit":
            mu, sd = Xv[:e][ok].mean(0), Xv[:e][ok].std(0) + 1e-9
            m = LogisticRegression(C=C, max_iter=1000).fit((Xv[:e][ok] - mu) / sd, ytr[ok])
            out.iloc[i:j] = m.predict_proba((Xv[i:j] - mu) / sd)[:, 1]
        else:
            m = HistGradientBoostingClassifier(max_depth=3, max_iter=150, learning_rate=0.05,
                                               min_samples_leaf=100, l2_regularization=1.0, random_state=0)
            cols = (~np.isnan(Xv[:e][ok])).sum(0) > 250      # egitimde henuz verisi olmayan gostergeleri at
            m.fit(Xv[:e][ok][:, cols], ytr[ok])
            out.iloc[i:j] = m.predict_proba(Xv[i:j][:, cols])[:, 1]
    return out
