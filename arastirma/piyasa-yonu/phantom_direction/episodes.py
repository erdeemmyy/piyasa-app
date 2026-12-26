"""Gecmise donuk (ex-post) dusus donemleri ve sinyal degerlendirme araclari."""
from __future__ import annotations
import numpy as np
import pandas as pd


def drawdown_episodes(p: pd.Series, min_decline=0.10) -> pd.DataFrame:
    """Zirveden dibe en az min_decline dusen donemler. Dip: zirveden sonra yeni zirve yapilana kadarki en dusuk kapanis."""
    p = p.dropna()
    eps, peak_i, i, n = [], 0, 0, len(p)
    v = p.values
    while i < n:
        if v[i] >= v[peak_i]:
            peak_i = i; i += 1; continue
        # zirve altinda: yeni zirveye kadar git
        j = i
        while j < n and v[j] < v[peak_i]:
            j += 1
        seg = v[peak_i:j]
        tr = peak_i + int(np.argmin(seg))
        dec = v[tr] / v[peak_i] - 1
        if dec <= -min_decline:
            eps.append({"zirve": p.index[peak_i], "dip": p.index[tr], "dusus": dec,
                        "toparlanma": p.index[j] if j < n else pd.NaT, "gun": tr - peak_i})
        peak_i = j if j < n else peak_i
        i = j + 1 if j < n else n
    return pd.DataFrame(eps)


def expanding_threshold(score: pd.Series, q: float, min_hist=250) -> pd.Series:
    """Esik = skorun O GUNE KADARKI (o gun haric) gecmis dagilimindaki q yuzdeligi. Gelecek dagilimi kullanilmaz."""
    return score.expanding(min_periods=min_hist).quantile(q).shift(1)


def signal_stats(sig: pd.Series, lab: pd.DataFrame, horizons=(20, 60, 120), price: pd.Series | None = None) -> dict:
    """sig: bool seri. Sinyal gunlerinden sonraki getiriler / dususler ile tum gunlerin karsilastirmasi."""
    from .features2 import fwd_return, fwd_max_drawdown
    s = sig.dropna().astype(bool)
    out = {"sinyal_gun_orani": s.mean(), "sinyal_gun": int(s.sum())}
    for h in horizons:
        r = fwd_return(price, h).reindex(s.index)
        d = fwd_max_drawdown(price, h).reindex(s.index)
        out[f"getiri_{h}g_sinyal"] = r[s].mean(); out[f"getiri_{h}g_tum"] = r.mean()
        out[f"kazanma_{h}g_sinyal"] = (r[s] > 0).mean(); out[f"kazanma_{h}g_tum"] = (r.dropna() > 0).mean()
        out[f"maxdusus_{h}g_sinyal"] = d[s].mean(); out[f"maxdusus_{h}g_tum"] = d.mean()
    return out


def cluster_events(sig: pd.Series, gap=20) -> list:
    """Ardisik sinyal gunlerini olaylara ayirir (aradaki bosluk > gap islem gunu ise yeni olay). Ilk gunleri dondurur."""
    idx = np.flatnonzero(sig.fillna(False).values)
    if len(idx) == 0:
        return []
    starts = [idx[0]]
    for a, b in zip(idx[:-1], idx[1:]):
        if b - a > gap:
            starts.append(b)
    return [sig.index[i] for i in starts]
