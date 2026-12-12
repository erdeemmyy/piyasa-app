import sys, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
LAB = [c for c in ["y60","ys60","mdd60","y120","ys120","mdd120","y250","ys250","mdd250"]]
DROP = set(LAB+["tarih","ticker","sektor","fiyat","yas","t120","x120","t250","x250","t60","hedef"])
def load(weekly=True):
    P = pd.read_pickle("data/hisse_panel.pkl")
    if weekly:
        days = np.sort(P.tarih.unique())[::5]; P = P[P.tarih.isin(days)]
    return P.reset_index(drop=True)
def feats(P, groups="all"):
    f = [c for c in P.columns if c not in DROP]
    if groups == "hisse": f = [c for c in f if not c.startswith(("p_","m_","s_"))]
    if groups == "piyasa": f = [c for c in f if c.startswith(("p_","m_"))]
    return f
def make(kind):
    if kind == "gbm": return HistGradientBoostingClassifier(max_depth=3, max_iter=150, learning_rate=0.05, min_samples_leaf=400, l2_regularization=1.0, random_state=0)
    if kind == "logit": return make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), LogisticRegression(C=0.05, max_iter=300))
def walk(P, F, target, years, kind="gbm", embargo=190, min_train="2001-06-01"):
    out = []
    for yr in years:
        t0 = pd.Timestamp(f"{yr}-01-01"); t1 = pd.Timestamp(f"{yr+1}-01-01")
        tr = P[(P.tarih >= min_train) & (P.tarih < t0 - pd.Timedelta(days=embargo))].dropna(subset=[target])
        te = P[(P.tarih >= t0) & (P.tarih < t1)]
        if len(te) == 0: continue
        X = tr[F].replace([np.inf,-np.inf], np.nan); m = make(kind).fit(X.clip(-1e6,1e6), tr[target])
        o = te[["tarih","ticker"]].copy(); o["p"] = m.predict_proba(te[F].replace([np.inf,-np.inf], np.nan).clip(-1e6,1e6))[:,1]
        out.append(o)
    return pd.concat(out)
