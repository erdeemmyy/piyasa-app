"""Agirliklari veriden ogrenen dip/tepe modeli + walk-forward (yil yil ileri) sinama."""
import numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.metrics import roc_auc_score

def model(kind, leaf=40):
    if kind == "gbm": return HistGradientBoostingClassifier(max_depth=3, max_iter=200, learning_rate=0.04, min_samples_leaf=leaf, l2_regularization=1.0, class_weight="balanced", random_state=0)
    return make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), LogisticRegression(C=0.05, max_iter=500, class_weight="balanced"))

def temiz(X): return X.replace([np.inf, -np.inf], np.nan).clip(-1e6, 1e6)

def walk(D, F, hedef, years, kind="gbm", leaf=40, tcol="tarih"):
    """D: satirlar; 'bilinme_tarihi' sutunu etiketin kesinlestigi gun. Her test yili icin yalnizca o yil basindan once
    kesinlesmis etiketlerle egitilir (etiket gelecege baktigi icin bu sart)."""
    out = []
    for yr in years:
        t0 = pd.Timestamp(f"{yr}-01-01"); t1 = pd.Timestamp(f"{yr+1}-01-01")
        tr = D[(D.bilinme_tarihi < t0) & D[hedef].notna()]; te = D[(D[tcol] >= t0) & (D[tcol] < t1)]
        if len(te) == 0 or tr[hedef].sum() < 20: continue
        Fk = [f for f in F if tr[f].notna().sum() >= 250]                       # o tarihte gecmisi olmayan seriler modele girmez
        m = model(kind, leaf).fit(temiz(tr[Fk]), tr[hedef].astype(int)); o = te[[tcol] + ([c for c in ("ticker",) if c in te])].copy(); o["p"] = m.predict_proba(temiz(te[Fk]))[:, 1]; out.append(o)
    return pd.concat(out)

def esik_genisleyen(o, q=0.95, min_n=500, tcol="tarih"):
    """Nedensel esik: o gune kadarki ornek-disi olasiliklarin q yuzdeligi (gunluk bazda genisleyen)."""
    daily = o.groupby(tcol).p.apply(list); th = {}; pool = []
    for t, v in daily.items():
        th[t] = np.quantile(pool, q) if len(pool) >= min_n else np.nan; pool.extend(v)
    return o[tcol].map(th)

def agirliklar(D, F, hedef, kind="logit"):
    tr = D[D[hedef].notna()]; F = [f for f in F if tr[f].notna().sum() >= 250]; m = model(kind).fit(temiz(tr[F]), tr[hedef].astype(int))
    if kind == "logit": return pd.Series(m[-1].coef_[0], F).sort_values(key=abs, ascending=False), m
    from sklearn.inspection import permutation_importance
    s = tr.sample(min(len(tr), 20000), random_state=0); pi = permutation_importance(m, temiz(s[F]), s[hedef].astype(int), scoring="roc_auc", n_repeats=3, random_state=0)
    return pd.Series(pi.importances_mean, F).sort_values(ascending=False), m
