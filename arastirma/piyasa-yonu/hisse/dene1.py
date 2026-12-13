import sys; sys.path.insert(0,"hisse"); from wf import *
from sklearn.metrics import roc_auc_score
P = load(); P["t120"] = np.where(P.y120.notna(), (P.y120 > 0).astype(float), np.nan); P["x120"] = np.where(P.y120.notna(), (P.y120 > P.ys120).astype(float), np.nan)
DEV_END = "2018-06-30"; years = range(2006, 2019)
res = {}
for kind in ("gbm","logit"):
    for g in ("all","piyasa","hisse"):
        for tg in ("t120","x120"):
            if tg == "x120" and g == "piyasa": continue
            o = walk(P[P.tarih <= DEV_END], feats(P, g), tg, years, kind).join(P[["y120","ys120",tg]])
            o = o.dropna(subset=[tg]); res[(kind,g,tg)] = o
            line = f"{kind:6s}{g:7s}{tg:5s} AUC {roc_auc_score(o[tg], o.p):.3f} baz {100*o[tg].mean():.1f} |"
            for q in (0.5, 0.8, 0.9, 0.95):
                th = o.p.quantile(q); s = o[o.p >= th]; line += f" ust%{int(100*(1-q)+.5):2d}: {100*s[tg].mean():5.1f} (ay {s.tarih.dt.to_period('M').nunique()})"
            print(line, flush=True)
pd.to_pickle(res, "data/dene1.pkl")
