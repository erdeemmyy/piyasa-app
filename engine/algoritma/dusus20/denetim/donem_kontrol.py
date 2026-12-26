"""#21 denetimi · üçüncü taraf risk21k (toparlanmamış kayıp dönemi bayrağı) bağımsız tekrarı.
python3 -I donem_kontrol.py yahoo.csv
Bayrak yalnız o güne kadarki kapanışlarla (döngü): zirve = o güne kadarki en yüksek kapanış (2006-);
kapanış ≤ 0,95·zirve olunca açılır, kapanış zirveye dönünce (yeni zirve) kapanır. t günü kapanışı t tahmini ile aynı anda bilinir.
Modeller (lojistik C=1, elle ölçekleme, yıllık yeniden kurma, eğitim t+20 < sınama yılı): VIX, RV20, VIX+vade, VIX+bayrak.
Koşullu Brier farkı = model − taban, bayrak 0 / 1 günlerinde; aralık: tam takvim üzerinde dairesel 60 seans blok, 20.000 tekrar,
oran tahmincisi (blok içindeki bayrak günleri), Bonferroni 16 (0,025/16).
"""
import sys
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression

d = pd.read_csv(sys.argv[1], index_col=0, parse_dates=True).sort_index().loc["2006":].dropna(subset=["SPY"]).round(6)
c = d.SPY.to_numpy(); n = len(c); g = d.index
bayrak = np.zeros(n, int); zirve = -np.inf; acik = False
for t in range(n):
    if c[t] >= zirve:
        zirve = c[t]; acik = False
    elif c[t] <= 0.95 * zirve:
        acik = True
    bayrak[t] = int(acik)
y = np.full(n, np.nan); bit = np.full(n, np.datetime64("NaT", "ns"))
for t in range(n - 20):
    y[t] = float(c[t + 1:t + 21].min() <= 0.95 * c[t]); bit[t] = g[t + 20]
SEK = "XLK XLF XLE XLV XLI XLY XLP XLU XLB".split()
sek = d[SEK]; ort50 = sek / sek.rolling(50).mean()
F = pd.DataFrame({"vix": np.log(d["^VIX"]), "rv": np.log(d.SPY.pct_change().rolling(20).std()),
                  "term": np.log(d["^VIX"] / d["^VIX3M"]), "credit": np.log(d.HYG / d.IEF).diff(20),
                  "breadth": (ort50 > 1).mean(axis=1).where(ort50.notna().all(axis=1)),
                  "bayrak": bayrak, "y": y, "bit": bit}, index=g)
F = F[F.drop(columns=["bit"]).notna().all(axis=1)]
MOD = {"vix": ["vix"], "rv": ["rv"], "term": ["vix", "term"], "m_bayrak": ["vix", "bayrak"]}
P = []
for yil in range(2013, 2026):
    te = F[F.index.year == yil]; tr = F[F.bit < te.index.min()]
    if tr.bit.max() >= te.index.min() or len(tr) < 800:
        raise RuntimeError("ayrım")
    o = pd.DataFrame(index=te.index)
    for ad, kol in MOD.items():
        a = tr[kol].to_numpy(float); b = te[kol].to_numpy(float); m, s = a.mean(0), a.std(0)
        o[ad] = LogisticRegression().fit((a - m) / s, tr.y).predict_proba((b - m) / s)[:, 1]
    P.append(o)
Z = pd.concat(P).join(F[["y", "bayrak"]]).loc["2016":]
if len(Z) != 2514:
    raise RuntimeError("gün")
print("2016-25:", len(Z), "gün; bayrak açık", int(Z.bayrak.sum()), "gün; olay payı kapalı/açık",
      round(Z.y[Z.bayrak == 0].mean(), 4), round(Z.y[Z.bayrak == 1].mean(), 4))
for ad in MOD:
    e = (Z[ad] - Z.y) ** 2
    print(f"  {ad:6s} Brier tümü {e.mean():.6f} kapalı {e[Z.bayrak == 0].mean():.6f} açık {e[Z.bayrak == 1].mean():.6f}")
N = len(Z); B = (N + 59) // 60
bas = np.random.default_rng(20261226).integers(N, size=(20000, B))
idx = (bas[:, :, None] + np.arange(60)) % N                    # dairesel bloklar
idx = idx.reshape(20000, -1)[:, :N]                            # tam uzunluğa kırp
for durum in (0, 1):
    m = (Z.bayrak == durum).to_numpy()
    for ad in ("term", "m_bayrak"):
        for taban in ("vix", "rv"):
            fark = (((Z[ad] - Z.y) ** 2) - ((Z[taban] - Z.y) ** 2)).to_numpy()
            tah = (fark * m)[idx].sum(1) / m[idx].sum(1)
            lo, hi = np.quantile(tah, [0.025 / 16, 1 - 0.025 / 16])
            print(f"bayrak={durum} {ad} − {taban}: {fark[m].mean():+.6f}  [{lo:+.6f}, {hi:+.6f}]")
