"""Iki model:
A) PriorScore  : sabit, on-yargi agirlikli seffaf bilesik skor (-100..+100). Veriden agirlik OGRENMEZ.
B) walk_forward_logit : ayni gostergelerle genisleyen pencerede yuruyen (walk-forward) lojistik regresyon.
Haber bozucu terimi her ikisine de eklenebilir (A'da toplamsal, B'de ek degisken).
"""
from __future__ import annotations
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

# --- A) On-yargi agirliklari (toplam 1.00). Isaret: + yukselis yonlu katkı --------------------
MARKET_WEIGHTS = {
    "trend_50": +0.12, "trend_200": +0.18,          # trend                      0.30
    "vix_chg": -0.07, "vix_term": -0.08,            # oynaklik                   0.15
    "credit": +0.12,                                # kredi risk istahi          0.12
    "breadth_rs": +0.05, "breadth_sec": +0.05,      # genislik                   0.10
    "fg_contra": +0.10,                             # Fear&Greed (uclarda ters)  0.10
    "dollar": -0.06,                                # guclu dolar olumsuz        0.06
    "rate_chg": -0.06,                              # hizli faiz artisi olumsuz  0.06
    "cu_au": +0.05,                                 # bakir/altin                0.05
    "curve": +0.03,                                 # ters egri olumsuz          0.03
    "oil": -0.03,                                   # petrol soku olumsuz        0.03
}
# Sektor egilimleri (makro duyarlilik on-yargilari). Degerler -1..+1.
SECTOR_TILTS = {
    "XLE": {"oil": +1.0, "dollar": -0.3},
    "XLF": {"rate_chg": +0.5, "curve": +0.5, "credit": +0.5},
    "XLK": {"rate_chg": -0.5, "credit": +0.3},
    "XLC": {"rate_chg": -0.4, "credit": +0.3},
    "XLY": {"oil": -0.4, "rate_chg": -0.3, "credit": +0.4},
    "XLI": {"cu_au": +0.5, "dollar": -0.3, "credit": +0.3},
    "XLB": {"cu_au": +0.6, "dollar": -0.5, "oil": +0.2},
    "XLV": {"vix_chg": +0.3, "rate_chg": -0.2},
    "XLP": {"vix_chg": +0.4, "rate_chg": -0.4},
    "XLU": {"vix_chg": +0.3, "rate_chg": -0.7},
    "XLRE": {"rate_chg": -0.8, "credit": +0.3},
}
NEWS_LAMBDA = 0.15  # haber bozucusunun skor uzerindeki azami etkisi: +-15 puan (ayarlanmadi, sabit)


def prior_market_score(mf: pd.DataFrame, news_d: pd.Series | None = None) -> pd.Series:
    s = sum(w * mf[k] for k, w in MARKET_WEIGHTS.items())
    if news_d is not None:
        s = s + NEWS_LAMBDA * news_d.fillna(0.0)
    return (100 * s).clip(-100, 100).rename("score")


def prior_sector_score(mf, sf, sector, market_score, news_d=None) -> pd.Series:
    tilt = SECTOR_TILTS.get(sector, {})
    norm = sum(abs(v) for v in tilt.values()) or 1.0
    tilt_s = sum(v * mf[k] for k, v in tilt.items()) / norm
    own = 0.4 * sf["own_trend_50"] + 0.6 * sf["own_trend_200"]
    s = 0.50 * market_score / 100 + 0.25 * own + 0.10 * sf["rel_str"] + 0.15 * tilt_s
    if news_d is not None:
        s = s + NEWS_LAMBDA * news_d.fillna(0.0)
    return (100 * s).clip(-100, 100).rename("score")


# --- B) Walk-forward lojistik regresyon ---------------------------------------------------------
def walk_forward_logit(X: pd.DataFrame, fwd: pd.Series, h: int, lag: int = 1, min_train=756,
                       refit=21, C=0.1, start=None) -> pd.Series:
    """Her `refit` gunde bir, yalnizca etiketi o gun itibariyla KESINLESMIS satirlarla egitir.

    i gunu icin tahmin yapilirken egitim kumesi: satir j, j + lag + h <= i - 1 (purge/embargo).
    Olcekleme (ortalama/std) yalnizca egitim kumesinden hesaplanir. C sabittir, ayarlanmaz.
    Donus: P(yukselis) serisi (yalnizca orneklem-disi gunler).
    """
    Xc = X.dropna()
    yb = (fwd.reindex(Xc.index) > 0).astype(float).where(fwd.reindex(Xc.index).notna())
    n = len(Xc)
    out = pd.Series(np.nan, index=Xc.index)
    first = min_train + lag + h + 1
    if start is not None:
        first = max(first, int(Xc.index.searchsorted(pd.Timestamp(start))))
    Xv = Xc.values
    for i in range(first, n, refit):
        end = i - (lag + h)            # bu satirin etiketi i-1 kapanisinda biliniyor
        tr = slice(0, end)
        ytr = yb.values[tr]
        ok = ~np.isnan(ytr)
        if ok.sum() < min_train or len(np.unique(ytr[ok])) < 2:
            continue
        mu, sd = Xv[tr][ok].mean(0), Xv[tr][ok].std(0) + 1e-9
        m = LogisticRegression(C=C, max_iter=500).fit((Xv[tr][ok] - mu) / sd, ytr[ok])
        j = min(i + refit, n)
        out.iloc[i:j] = m.predict_proba((Xv[i:j] - mu) / sd)[:, 1]
    return out.rename("p_up")


# --- C) Uyarlamali IC-agirlikli skor (onerilen model) ------------------------------------------
def _ic(a, b):
    ok = ~(np.isnan(a) | np.isnan(b))
    if ok.sum() < 250:
        return 0.0
    from scipy.stats import rankdata
    return float(np.corrcoef(rankdata(a[ok]), rankdata(b[ok]))[0, 1])


def walk_forward_ic(X: pd.DataFrame, fwd: pd.Series, h: int, lag: int = 1, min_train=756, refit=21,
                    start=None) -> pd.DataFrame:
    """Her gostergenin agirligi = o gune kadarki (etiketi kesinlesmis) verideki sira korelasyonu (IC).

    Kararlilik filtresi: egitim penceresinin iki yarisinda IC isareti ayni degilse agirlik 0.
    skor = 100 * sum(w_k * f_k) / sum(|w_k|)   (-100..+100, + = yukselis yonlu)
    p_up = egitim penceresinde skora tek degiskenli lojistik kalibrasyon.
    Hicbir agirlik/esik elle ayarlanmaz; hepsi yalnizca gecmis veriden turetilir.
    Donus: DataFrame[score, p_up] + .attrs['weights'] (son agirliklar) + agirlik gecmisi.
    """
    Xc = X.loc[X.notna().any(axis=1)]
    r = fwd.reindex(Xc.index).values
    Xv = Xc.values
    n, k = Xv.shape
    score = np.full(n, np.nan); pup = np.full(n, np.nan)
    first = min_train + lag + h + 1
    if start is not None:
        first = max(first, int(Xc.index.searchsorted(pd.Timestamp(start))))
    hist = {}
    for i in range(first, n, refit):
        end = i - (lag + h)
        if end < min_train:
            continue
        half = end // 2
        w = np.zeros(k)
        for c in range(k):
            full = _ic(Xv[:end, c], r[:end])
            a, b = _ic(Xv[:half, c], r[:half]), _ic(Xv[half:end, c], r[half:end])
            w[c] = full if (a * b > 0) else 0.0
        if np.abs(w).sum() == 0:
            continue
        wn = w / np.abs(w).sum()
        s_all = 100 * np.nansum(Xv * wn, axis=1)
        s_tr, y_tr = s_all[:end], (r[:end] > 0).astype(float)
        ok = ~np.isnan(r[:end])
        m = LogisticRegression(C=1.0, max_iter=300).fit(s_tr[ok].reshape(-1, 1) / 50.0, y_tr[ok])
        j = min(i + refit, n)
        score[i:j] = s_all[i:j]
        pup[i:j] = m.predict_proba(s_all[i:j].reshape(-1, 1) / 50.0)[:, 1]
        hist[Xc.index[i]] = wn
    out = pd.DataFrame({"score": score, "p_up": pup}, index=Xc.index)
    out.attrs["weights"] = pd.DataFrame(hist, index=Xc.columns).T
    return out
