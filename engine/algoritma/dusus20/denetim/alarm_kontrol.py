"""#21 denetimi · üçüncü taraf risk21l (alarm takvimi, SKEW) bağımsız tekrarı + ilk uygulanabilir kapanıştan sonraki risk.
python3 -I alarm_kontrol.py yahoo.csv
Tahminler dagilim_kontrol.py'den (VIX, RV20); VIX+SKEW kendi kodumuz (SKEW bir seans gecikmeli, eksikler eğitim medyanı).
Alarm: p_t ≥ önceki 252 tahminin %80 yüzdeliği (np.quantile, doğrusal). Alarmdan sonra 19 seans sessizlik; durum 2013'ten taşınır.
Sinyal kapanışı riski: min(kapanış t+1…t+20) ≤ 0,95·kapanış t (etiket y).
Uygulanabilir risk: işlem en erken t+1 kapanışında → min(kapanış t+2…t+21) ≤ 0,95·kapanış t+1; ayrıca t+1'e kadar gerçekleşen kayıp.
"""
import os, sys, runpy, contextlib, io
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
sys.argv = [sys.argv[0], sys.argv[1]]
with contextlib.redirect_stdout(io.StringIO()):
    G = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "dagilim_kontrol.py"))
P, F = G["P"].copy(), G["F"]
d = pd.read_csv(sys.argv[1], index_col=0, parse_dates=True).sort_index().loc["2006":].dropna(subset=["SPY"]).round(6)
F = F.join(d["^SKEW"].shift(1).rename("skew"))
for yil in range(2013, 2026):
    te = F[F.index.year == yil]; tr = F[F.bit < te.index.min()]
    med = tr["skew"].median()
    a = tr[["vix", "skew"]].fillna(med).to_numpy(); b = te[["vix", "skew"]].fillna(med).to_numpy(); m, s = a.mean(0), a.std(0)
    P.loc[te.index, "p_skew"] = LogisticRegression().fit((a - m) / s, tr.y).predict_proba((b - m) / s)[:, 1]
c = d.SPY; ci = {t: k for k, t in enumerate(c.index)}; cv = c.to_numpy()
Z0 = P.index.get_loc(P.loc["2016"].index[0])
print("SKEW eksik (2016-25, gecikmeli):", int(F.loc[P.index[Z0]:, "skew"].isna().sum()),
      "Brier VIX+SKEW", round(((P.p_skew.iloc[Z0:] - P.y.iloc[Z0:]) ** 2).mean(), 6))
for ad in ("vix", "rv", "skew"):
    p = P["p_" + ad].to_numpy()
    alarm = []; son = -10 ** 9
    for i in range(252, len(p)):
        esik = np.quantile(p[i - 252:i], 0.8)
        if p[i] >= esik and i - son >= 20:
            alarm.append(i); son = i
    A = [i for i in alarm if i >= Z0]
    sinyal = []; uyg = []; t1kayip = []; uyg_kayip = []
    for i in A:
        k = ci[P.index[i]]
        if k + 21 >= len(cv):
            raise RuntimeError("ufuk")
        sinyal.append(cv[k + 1:k + 21].min() <= 0.95 * cv[k])
        uyg.append(cv[k + 2:k + 22].min() <= 0.95 * cv[k + 1])
        t1kayip.append(cv[k + 1] / cv[k] - 1)
        uyg_kayip.append(cv[k + 2:k + 22].min() / cv[k + 1] - 1)
    sinyal, uyg = np.array(sinyal), np.array(uyg)
    # dairesel kaydırma plasebosu (2016-25 içinde, alarm sayısı ve aralıkları korunur): eşit ya da daha çok isabet oranı
    k0 = ci[P.index[Z0]]; n = len(P) - Z0
    Ys = np.array([cv[k + 1:k + 21].min() <= 0.95 * cv[k] for k in range(k0, k0 + n)])
    Yu = np.array([cv[k + 2:k + 22].min() <= 0.95 * cv[k + 1] for k in range(k0, k0 + n)])
    ix = np.array(A) - Z0
    plas_s = np.array([Ys[(ix + h) % n].sum() for h in range(1, n)]); plas_u = np.array([Yu[(ix + h) % n].sum() for h in range(1, n)])
    print(f"       plasebo ≥ gerçek: sinyal {np.mean(plas_s >= sinyal.sum()):.4f}, uygulanabilir {np.mean(plas_u >= uyg.sum()):.4f}")
    print(f"{ad:5s}: alarm {len(A)}, sinyal kapanışından ≥%5 {sinyal.sum()} ({sinyal.mean():.3f}), "
          f"uygulanabilir (t+1'den) {uyg.sum()} ({uyg.mean():.3f}); ikisi birden {int((sinyal & uyg).sum())}, "
          f"yalnız sinyal {int((sinyal & ~uyg).sum())}, yalnız uygulanabilir {int((~sinyal & uyg).sum())}; "
          f"t+1 getiri medyanı {100 * np.median(t1kayip):+.2f}%, t+1'den sonraki en kötü kapanış medyanı {100 * np.median(uyg_kayip):+.2f}%")
# taban oranlar: tüm 2016-25 günlerinde aynı iki tanım
k0 = ci[P.index[Z0]]; k1 = ci[P.index[-1]]
tum_s = np.mean([cv[k + 1:k + 21].min() <= 0.95 * cv[k] for k in range(k0, k1 + 1)])
tum_u = np.mean([cv[k + 2:k + 22].min() <= 0.95 * cv[k + 1] for k in range(k0, k1 + 1)])
print(f"taban (tüm 2016-25 günleri): sinyal tanımı {tum_s:.3f}, uygulanabilir tanım {tum_u:.3f}")
