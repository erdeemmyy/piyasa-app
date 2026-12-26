"""Backtest ve metrikler. Tum sinyaller t gunu kapanisinda uretilir, islem t+1 kapanisinda yapilir (lag=1)."""
from __future__ import annotations
import numpy as np
import pandas as pd
from scipy import stats


def _rank_corr(a, b):
    ra, rb = stats.rankdata(a), stats.rankdata(b)
    return float(np.corrcoef(ra, rb)[0, 1])


def block_bootstrap_ci(a, b, block, n_boot=400, seed=0):
    """IC (Spearman) icin dairesel blok bootstrap %95 guven araligi (ortusen ufuklardaki otokorelasyon icin)."""
    rng = np.random.default_rng(seed)
    n = len(a)
    nb = int(np.ceil(n / block))
    ics = np.empty(n_boot)
    for k in range(n_boot):
        st = rng.integers(0, n, nb)
        ix = ((st[:, None] + np.arange(block)[None, :]) % n).ravel()[:n]
        ics[k] = _rank_corr(a[ix], b[ix])
    return float(np.percentile(ics, 2.5)), float(np.percentile(ics, 97.5))


def direction_metrics(signal: pd.Series, fwd: pd.Series, h: int, threshold: float = 0.0,
                      strong: float | None = None, boot=True) -> dict:
    """signal > threshold -> 'yukselis' tahmini. fwd: ileri getiri (hedef)."""
    df = pd.concat([signal.rename("s"), fwd.rename("r")], axis=1).dropna()
    if len(df) < 100:
        return {}
    pred = df.s > threshold
    up = df.r > 0
    n = len(df)
    base = up.mean()
    hit = (pred == up).mean()
    tp, tn = (pred & up).sum(), (~pred & ~up).sum()
    out = {
        "n": n, "baslangic": df.index[0].date(), "bitis": df.index[-1].date(),
        "yukselis_orani": base, "isabet": hit,
        "hep_yukselis_bazi": max(base, 1 - base), "baza_gore_fark": hit - max(base, 1 - base),
        "dengeli_isabet": 0.5 * (tp / max(up.sum(), 1) + tn / max((~up).sum(), 1)),
        "yukselis_tahmin_orani": pred.mean(),
        "yukselis_kesinligi": tp / max(pred.sum(), 1),
        "dusus_kesinligi": tn / max((~pred).sum(), 1) if (~pred).sum() else np.nan,
        "ort_getiri_yukselis_sinyali": df.r[pred].mean(),
        "ort_getiri_dusus_sinyali": df.r[~pred].mean() if (~pred).sum() else np.nan,
        "IC": _rank_corr(df.s.values, df.r.values),
    }
    # Ortusmeyen orneklemle binom testi (H0: isabet = %50 ; ve H0: isabet = hep-yukselis bazi)
    sub = df.iloc[::h]
    k = int(((sub.s > threshold) == (sub.r > 0)).sum())
    out["n_ortusmeyen"] = len(sub)
    out["p_deger_vs_50"] = stats.binomtest(k, len(sub), 0.5, alternative="greater").pvalue
    b0 = max((sub.r > 0).mean(), 1 - (sub.r > 0).mean())
    out["p_deger_vs_baz"] = stats.binomtest(k, len(sub), min(b0, 0.999), alternative="greater").pvalue
    if boot:
        lo, hi = block_bootstrap_ci(df.s.values, df.r.values, block=max(2 * h, 10))
        out["IC_alt"], out["IC_ust"] = lo, hi
    if strong is not None:
        st = df[(df.s - threshold).abs() >= strong]
        out["guclu_sinyal_orani"] = len(st) / n
        out["guclu_sinyal_isabet"] = ((st.s > threshold) == (st.r > 0)).mean() if len(st) else np.nan
    return out


def strategy(signal: pd.Series, price: pd.Series, cash_rate: pd.Series, threshold=0.0, cost_bps=5.0,
             lag=1) -> pd.DataFrame:
    """Sinyal > esik ise varlikta, degilse nakitte (3 aylik Hazine getirisi).
    t sinyali -> t+lag kapanisinda islem -> t+lag+1 gununden itibaren getiri. Maliyet: her yon degisiminde cost_bps."""
    ret = price.pct_change()
    pos = (signal > threshold).astype(float).where(signal.notna())
    held = pos.shift(lag + 1)                      # ret[t] = kapanis(t-1)->kapanis(t)
    cash = (cash_rate.reindex(ret.index).ffill() / 100 / 252).shift(1).fillna(0)
    cost = held.diff().abs().fillna(0) * cost_bps / 1e4
    strat = held * ret + (1 - held) * cash - cost
    df = pd.DataFrame({"strateji": strat, "al_tut": ret, "poz": held}).dropna()
    return df


def perf(r: pd.Series) -> dict:
    eq = (1 + r).cumprod()
    yrs = len(r) / 252
    dd = (eq / eq.cummax() - 1).min()
    return {"CAGR": eq.iloc[-1] ** (1 / yrs) - 1, "oynaklik": r.std() * np.sqrt(252),
            "Sharpe": r.mean() / r.std() * np.sqrt(252) if r.std() > 0 else np.nan, "maks_dusus": dd}


def quantile_table(signal: pd.Series, fwd: pd.Series, q=5) -> pd.DataFrame:
    df = pd.concat([signal.rename("s"), fwd.rename("r")], axis=1).dropna()
    df["dilim"] = pd.qcut(df.s, q, labels=False, duplicates="drop") + 1
    g = df.groupby("dilim").r
    return pd.DataFrame({"ort_getiri": g.mean(), "yukselis_orani": g.apply(lambda x: (x > 0).mean()), "n": g.size()})
