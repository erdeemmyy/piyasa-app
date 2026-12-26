"""#21 denetimi · üçüncü taraf risk21g (sektör getiri dağılımı) bağımsız tekrarı ve kalibrasyon.
python3 -I dagilim_kontrol.py yahoo.csv     (yahoo.csv = 87303024:engine/piyasa_yonu/data/yahoo.csv)
Kendi kodumuz: etiketler döngüyle, ölçekleme elle, lojistik sklearn (C=1, risk21g ile aynı ceza), doğrusal model numpy lstsq.
Örneklem risk21d ile aynı tanım: 2006-, VIX/VIX3M/HYG/IEF/9 sektör özelliklerinin hepsi dolu satırlar.
Etiketler: y = min(kapanış t+1…t+20) ≤ 0,95·kapanış t; ileri = log std(günlük getiri t+1…t+20, ddof=1).
Yıllık yeniden kurma 2013-2025; eğitim yalnız t+20 < sınama yılının ilk günü.
"""
import sys
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score

d = pd.read_csv(sys.argv[1], index_col=0, parse_dates=True).sort_index().loc["2006":].dropna(subset=["SPY"]).round(6)
if not (d.index.is_unique and d.index.is_monotonic_increasing):
    raise ValueError("takvim")
c = d.SPY.to_numpy(); n = len(c); g = d.index
SEK = "XLK XLF XLE XLV XLI XLY XLP XLU XLB".split()
y = np.full(n, np.nan); ileri = np.full(n, np.nan); bit = np.full(n, np.datetime64("NaT", "ns"))
for t in range(n - 20):
    w = c[t:t + 21]
    y[t] = float(w[1:].min() <= 0.95 * w[0])
    r = w[1:] / w[:-1] - 1
    ileri[t] = np.log(r.std(ddof=1))
    bit[t] = g[t + 20]
sek = d[SEK]
r21 = sek / sek.shift(21) - 1
F = pd.DataFrame(index=g)
F["vix"] = np.log(d["^VIX"])
F["rv"] = np.log(d.SPY.pct_change().rolling(20).std())
F["disp"] = np.log(r21.std(axis=1, ddof=1, skipna=False))
ort50 = sek / sek.rolling(50).mean()
yardimci = pd.DataFrame({"term": np.log(d["^VIX"] / d["^VIX3M"]), "credit": np.log(d.HYG / d.IEF).diff(20),
                         "breadth": (ort50 > 1).mean(axis=1).where(ort50.notna().all(axis=1))}, index=g)
F["y"], F["ileri"], F["bit"] = y, ileri, bit
F = F[pd.concat([F[["vix", "rv", "disp", "y", "ileri"]], yardimci], axis=1).notna().all(axis=1)]


def olcekle(a, b):
    m, s = a.mean(0), a.std(0)
    return (a - m) / s, (b - m) / s


P = []
for yil in range(2013, 2026):
    te = F[F.index.year == yil]; tr = F[F.bit < te.index.min()]
    if len(tr) < 800 or tr.bit.max() >= te.index.min():
        raise RuntimeError("eğitim/sınama ayrımı")
    o = pd.DataFrame(index=te.index)
    for ad, kol in (("vix", ["vix"]), ("rv", ["rv"]), ("disp", ["vix", "disp"])):
        a, b = olcekle(tr[kol].to_numpy(), te[kol].to_numpy())
        o["p_" + ad] = LogisticRegression().fit(a, tr.y).predict_proba(b)[:, 1]
        A = np.c_[np.ones(len(a)), a]; beta = np.linalg.lstsq(A, tr.ileri.to_numpy(), rcond=None)[0]
        o["f_" + ad] = np.c_[np.ones(len(b)), b] @ beta
    P.append(o)
P = pd.concat(P).join(F[["y", "ileri"]])
print("gün", len(P), P.index[0].date(), P.index[-1].date(), "olay payı", round(P.y.mean(), 4))
for ad in ("vix", "rv", "disp"):
    p = P["p_" + ad]; f = P["f_" + ad]
    mz = np.polyfit(f, P.ileri, 1)            # Mincer–Zarnowitz: gerçekleşen = a + b·tahmin (b=1, a=0 ideal)
    print(f"{ad:5s} Brier {((p - P.y) ** 2).mean():.6f} sapma {(p - P.y).mean():+.4f} AUC {roc_auc_score(P.y, p):.4f} | "
          f"log-RV MSE {((f - P.ileri) ** 2).mean():.6f} sapma {(f - P.ileri).mean():+.4f} MZ eğim {mz[0]:.3f} kesişim {mz[1]:+.3f}")
print("\nKalibrasyon (10 dilim, tahmin / gözlenen olay sıklığı):")
for ad in ("vix", "disp"):
    q = pd.qcut(P["p_" + ad], 10, labels=False)
    k = P.groupby(q).agg(tahmin=("p_" + ad, "mean"), gozlenen=("y", "mean"))
    print(ad, " ".join(f"{a:.3f}/{b:.3f}" for a, b in k.to_numpy()))
print("\nYıllara göre ortalama tahmin − gözlenen (olasılık):")
yb = P.groupby(P.index.year).apply(lambda x: pd.Series({a: (x["p_" + a] - x.y).mean() for a in ("vix", "disp")}))
print(yb.round(3).T.to_string())
print("\nlog oynaklık, yıllara göre ortalama sapma (tahmin − gerçekleşen):")
yf = P.groupby(P.index.year).apply(lambda x: pd.Series({a: (x["f_" + a] - x.ileri).mean() for a in ("vix", "disp")}))
print(yf.round(3).T.to_string())
