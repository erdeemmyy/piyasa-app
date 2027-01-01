"""#21 risk21bw (#81) bağımsız tekrarı: RV modeline 9 sektör ETF'sinden son 252 seansta yükselenlerin payı (trend) eklenir. Model: [log RV20, trend]
standart + lojistik, yıllık, yalnız etiketi yıl başından önce biten günlerle. Birincil (üçüncü taraf): temiz olgun günlerde Brier ve MCB RV'den düşük,
2019-22 ve 2023-25. Ekonomik: her kesitte sıfırdan 500 $, son ve Sharpe0 daha yüksek, DD daha derin değil; hem RV'ye hem al-tuta, ≥ 15/20. 2026 tanı.
Çalıştır: python3 -I sektor_trend_kontrol.py yahoo.csv > ../sonuc/sektor_trend.txt"""
import os, io, sys, runpy, contextlib
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression

BURA = os.path.dirname(os.path.abspath(__file__))
sys.argv = sys.argv[:2]
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    Y = runpy.run_path(os.path.join(BURA, "yil2026_kontrol.py"), run_name="y26")
X, Xa, Z, H, Th, spy, istat, defter2, kural_agirlik, OZ, Pt, corp = (Y[a] for a in "X Xa Z H Th spy istat defter2 kural_agirlik OZ Pt corp".split())
d = Y["A"]["d"]
sek = d["XLK XLF XLE XLV XLI XLY XLP XLU XLB".split()]; once = sek.shift(252)
trend = pd.Series((sek.to_numpy() > once.to_numpy()).mean(1), sek.index).where(sek.notna().all(1) & once.notna().all(1))
A = Xa[["rv"]].assign(trend=trend); assert A.loc["2008-05-08":].notna().all().all()
T = pd.concat([pd.DataFrame({"fiyat": spy.loc[H.index], "temiz": Th, **{"p" + k: Pt[("L", k)].loc[H.index] for k in OZ}}, index=H.index),
               Z[["fiyat", "temiz"] + ["p" + k for k in OZ]]])
T["y"] = X.y.reindex(T.index)
for yil in range(2019, 2027):
    ix = T.index[T.index.year == yil]; tr = X.index[(X.bit < ix[0]).to_numpy()]; assert X.bit.loc[tr].max() < ix[0] and X.y.loc[tr].notna().all()
    a = A.loc[tr].to_numpy(); m, s = a.mean(0), a.std(0)
    T.loc[ix, "ptrend"] = LogisticRegression().fit((a - m) / s, X.y.loc[tr].to_numpy()).predict_proba((A.loc[ix].to_numpy() - m) / s)[:, 1]
MOD = OZ + ["trend"]; tol = 1e-9
for a_, b_ in (("2019", "2022"), ("2023", "2025"), ("2026", "2026")):
    t = T.loc[a_:b_]; q = t[t.temiz & t.y.notna()]; yy = q.y.to_numpy()
    print(f"{a_}-{b_}: uygun gün {len(q)}, pozitif {int(yy.sum())}; Brier / MCB / yanlış alarm günü / doğru alarm günü (p ≥ 0,20)")
    S = {}
    for k in MOD:
        S[k] = corp(q["p" + k].to_numpy(), yy)[:2]; f = q["p" + k].to_numpy() >= 0.2
        print(f"   {k:8s} {S[k][0]:.6f} / {S[k][1]:.6f} / {int((f & (yy == 0)).sum())} / {int((f & (yy == 1)).sum())}")
    R = {}
    for j in range(20):
        b = t.iloc[j:]; mm = len(b) - 2
        for k in ["al-tut"] + MOD:
            s = np.zeros(mm, bool) if k == "al-tut" else kural_agirlik((b.temiz.to_numpy() & (b["p" + k].to_numpy() >= 0.2))[:mm])[0] == 0.5
            nav = defter2(b.fiyat.to_numpy()[1:], 1 - 0.5 * s)[0]; R.setdefault(k, []).append(istat(nav, b.index))
            if j == 0 and k in ("rv", "trend"):
                for bs, bt in np.flatnonzero(np.diff(np.r_[False, s, False])).reshape(-1, 2):
                    al = s.copy(); al[bs:bt] = False
                    print(f"   {k} dönem {b.index[bs + 1].date()} → {b.index[bt + 1].date()}: sonda etki {nav[-1] - defter2(b.fiyat.to_numpy()[1:], 1 - 0.5 * al)[0][-1]:+.2f} $")
    R = {k: np.array(v) for k, v in R.items()}
    for k, v in R.items():
        md = np.median(v, 0); print(f"   {k:8s} son {md[0]:.3f}, DD {md[1]:.4f}, Sharpe0 {md[2]:.5f}")
    ok = np.ones(20, bool)
    for ref in ("rv", "al-tut"):
        dl = R["trend"] - R[ref]; g = (dl[:, 0] > tol) & (dl[:, 1] >= -tol) & (dl[:, 2] > tol); ok &= g
        print(f"   trend − {ref}: kazanılan {int(g.sum())}/20")
    print(f"   birincil (Brier ve MCB < RV): {bool(S['trend'][0] < S['rv'][0] and S['trend'][1] < S['rv'][1])}; ekonomik birlikte {int(ok.sum())}/20")
