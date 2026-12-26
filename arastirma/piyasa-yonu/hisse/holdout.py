import sys; sys.path.insert(0,"hisse"); from wf import *; from kurallar import *
P = load(); Hd = P[P.tarih >= "2019-01-01"].copy(); rng = np.random.default_rng(0); rows = []
def rep(name, m, H, df=Hd):
    S = df[m].dropna(subset=[f"y{H}"]); 
    if len(S) == 0: return
    ok = (S[f"y{H}"] > 0); mon = S.tarih.dt.to_period("M"); g = ok.groupby(mon).agg(["sum","size"]); k = len(g)
    bs = [g.iloc[rng.integers(0, k, k)].sum() for _ in range(2000)]; ci = np.percentile([100*b["sum"]/b["size"] for b in bs], [5, 95])
    rows.append(dict(kural=name, ufuk=H, n=len(S), ay=k, isabet=100*ok.mean(), ci5=ci[0], ci95=ci[1], spy_gecer=100*(S[f"y{H}"] > S[f"ys{H}"]).mean(), ort_getiri=100*S[f"y{H}"].mean(), medyan=100*S[f"y{H}"].median(), mdd15=100*(S[f"mdd{H}"] < -.15).mean()))
for H in (120, 250):
    rep("tum gunler (baz)", Hd.p_ayi >= 0, H); rep("v4 piyasa NORMAL", (Hd.p_ayi == 0) & (Hd.p_firsat == 0), H); rep("v4 piyasa AYI", Hd.p_ayi == 1, H); rep("v4 piyasa FIRSAT", Hd.p_firsat == 1, H)
    rep("cekirdek A", cekirdek_A(Hd), H); rep("KURAL A", kural_A(Hd), H); rep("cekirdek B", cekirdek_B(Hd), H); rep("KURAL B", kural_B(Hd), H)
R = pd.DataFrame(rows); R.to_csv("results/hisse_holdout.csv", index=False); print(R.round(1).to_string(index=False))
for nm, f, H in (("KURAL A", kural_A, 120), ("KURAL B", kural_B, 250)):
    S = Hd[f(Hd)].dropna(subset=[f"y{H}"]); print(nm, "yil bazinda"); print(S.groupby(S.tarih.dt.year)[f"y{H}"].agg(n="size", isabet=lambda x: 100*(x > 0).mean(), ort=lambda x: 100*x.mean()).round(1).T.to_string())
    print("sektor:", S.groupby("sektor")[f"y{H}"].apply(lambda x: round(100*(x > 0).mean())).to_dict())
    S.assign(ok=S[f"y{H}"] > 0)[["tarih","ticker","sektor","fiyat",f"y{H}",f"ys{H}","ok"]].to_csv(f"results/hisse_holdout_sinyaller_{nm[-1]}.csv", index=False)
last = P[P.tarih == P.tarih.max()]; print("bugun", P.tarih.max().date(), "A:", sorted(last[kural_A(last)].ticker)[:60], "B:", len(last[kural_B(last)]))
