import sys; sys.path.insert(0,"hisse"); from wf import *; from kurallar import *
rng = np.random.default_rng(1); rows = []
def rep(ev, per, name, S, base):
    S = S.dropna(subset=["y120"])
    if len(S) < 30: rows.append(dict(evren=ev, donem=per, kural=name, n=len(S))); return
    ok = S.y120 > 0; g = ok.groupby(S.tarih.dt.to_period("M")).agg(["sum","size"]); k = len(g)
    ci = np.percentile([100*(lambda b: b["sum"].sum()/b["size"].sum())(g.iloc[rng.integers(0,k,k)]) for _ in range(2000)], [5,95])
    yr = S.groupby(S.tarih.dt.year).y120.apply(lambda x: 100*(x>0).mean() if len(x) >= 30 else np.nan)
    rows.append(dict(evren=ev, donem=per, kural=name, n=len(S), ay=k, isabet6=100*ok.mean(), ci5=ci[0], ci95=ci[1], isabet12=100*(S.y250.dropna()>0).mean(), baz6=base, spy_gecer=100*(S.y120>S.ys120).mean(), ort6=100*S.y120.mean(), en_kotu_yil=yr.min(), mdd15=100*(S.mdd120<-.15).mean()))
for ev, fn in (("2 (yeni hisseler)", "data/hisse2_panel.pkl"), ("1 (ilk hisseler)", "data/hisse_panel.pkl")):
    P = pd.read_pickle(fn); days = np.sort(P.tarih.unique())[::5]; P = P[P.tarih.isin(days)]
    for per, a, b in (("1994-2000", "1994-01-01", "2000-12-31"), ("2001-2018", "2001-01-01", "2018-06-30"), ("2019-2026", "2019-01-01", "2026-12-31")):
        D = P[(P.tarih >= a) & (P.tarih <= b)]
        if len(D) == 0: continue
        base = 100*(D.y120.dropna() > 0).mean()
        rep(ev, per, "A", D[kural_A(D)], base); rep(ev, per, "A2 (enflasyon filtreli)", D[kural_A2(D)], base); rep(ev, per, "A'dan cikarilanlar (enf>3)", D[kural_A(D) & ~kural_A2(D)], base)
R = pd.DataFrame(rows); R.to_csv("results/hisse_ek_dogrulama.csv", index=False); print(R.round(1).to_string(index=False))
