"""#21 risk21bp bağımsız tekrarı: 2026 (2 Oca – 11 Ara) eğitim dışı, araştırmada kısmen kullanılmış yıl. Modeller yalnız etiketi 2026'dan önce biten günlerle eğitilir (ilk_alarm.fit, L),
kural #65 kurgusu (temiz gün & p ≥ 0,20 → 20 seans yarım; kural_agirlik), 500 $, 1,50 $ + %0,1, Decimal defter2. Statik eş: 2019-25 RV kuralının
gerçekleşen ortalama payı (#73) (20 başlangıç medyanı) ile ilk gün alım, son gün satış = defter2 sabit ağırlık. Puan yalnız olgun etiketlerle (217 gün).
Ölçüt (üçüncü taraf): RV, statik eşe göre hem daha sığ düşüş hem daha yüksek Sharpe0 ≥ 15/20 başlangıç.
Çalıştır: python3 -I yil2026_kontrol.py yahoo.csv > ../sonuc/yil2026.txt"""
import os, io, sys, runpy, contextlib
import numpy as np, pandas as pd

BURA = os.path.dirname(os.path.abspath(__file__))
sys.argv = sys.argv[:2]
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    A = runpy.run_path(os.path.join(BURA, "ilk_alarm.py"), run_name="ilk")
    C = runpy.run_path(os.path.join(BURA, "corp_kontrol.py"), run_name="corp")
    DP = runpy.run_path(os.path.join(BURA, "agirlik_esleme_kontrol.py"), run_name="esle")["defter_pay"]
X, spy, fit, defter2, kural_agirlik, OZ, Pt = A["X"], A["spy"], A["fit"], A["defter2"], A["kural_agirlik"], A["OZ"], A["Pt"]
corp = C["corp"]; sig = lambda z: 1 / (1 + np.exp(-z))
c = spy.to_numpy(); g = spy.index; pos = {t: i for i, t in enumerate(g)}
ihlal = np.zeros(len(c), bool)
for i in range(20, len(c)): ihlal[i] = c[i] <= 0.95 * c[i - 20:i].max()
temiz = lambda ix: np.array([not ihlal[pos[t] - 19:pos[t] + 1].any() for t in ix])


def ece(p, y): e = p - y; return sum(abs(e[np.floor(10 * p) == j].sum()) for j in range(10)) / len(y)


def istat(nav, ix):
    r = np.diff(nav) / nav[:-1]
    return [nav[-1], 100 * (nav / np.maximum.accumulate(nav) - 1).min(), np.sqrt(252) * r.mean() / r.std(ddof=1), 100 * ((nav[-1] / 500) ** (365.25 / (ix[-1] - ix[1]).days) - 1)]


# 2019-25 RV ortalama hedef payı (statik eşin ağırlığı)
H = X.loc["2019":"2025"]; Th = temiz(H.index); ph = Pt[("L", "rv")].loc[H.index].to_numpy(); n = len(H)
fh = spy.loc[H.index].to_numpy()   # #73 ile aynı: gerçekleşen pay q·f/nav'ın ortalaması (agirlik_esleme_kontrol.defter_pay)
hedef = float(np.median([DP(fh[j:][1:], kural_agirlik((Th & (ph >= 0.2))[j:][:n - j - 2])[0])[1].mean() for j in range(20)]))
plan = float(np.median([kural_agirlik((Th & (ph >= 0.2))[j:][:n - j - 2])[0].mean() for j in range(20)]))
# 2026 tahminleri: X etiketi olmayan günleri atar (F, y boş satırları düşürür) → özellikler aynı tanımla tüm seanslar için yeniden kurulur
d = A["d"]; o50 = A["o50"]
Xa = pd.DataFrame({"vix": np.log(d["^VIX"]), "rv": np.log(spy.pct_change().rolling(20).std()), "term": np.log(d["^VIX"] / d["^VIX3M"]),
                   "credit": np.log(d.HYG / d.IEF).diff(20), "breadth": (o50 > 1).mean(axis=1).where(o50.notna().all(axis=1))})
ort = X.index.intersection(Xa.index); assert np.allclose(Xa.loc[ort, OZ].to_numpy(), X.loc[ort, OZ].to_numpy(), atol=0, rtol=1e-12)
te = Xa.loc["2026"]; assert te.notna().all().all(); tr = X[X.bit < te.index[0]]; assert tr.y.notna().all() and tr.bit.max() < te.index[0]
Z = pd.DataFrame(index=te.index); Z["y"] = X.y.reindex(te.index); Z["fiyat"] = spy.loc[te.index]; Z["temiz"] = temiz(te.index)
for k in OZ: Z["p" + k] = sig(fit(tr, k)(te))
q = Z.dropna(subset=["y"]); Y = q.y.to_numpy()
print(f"2026: {Z.index[0].date()} – {Z.index[-1].date()}, gün {len(Z)}, olgun {len(q)} (son {q.index[-1].date()}), pozitif {int(Y.sum())}, temiz {int(Z.temiz.sum())}; "
      f"eğitim n {len(tr)} (son etiket bitişi {pd.Timestamp(tr.bit.max()).date()}); statik hedef pay (gerçekleşen) {hedef:.7f}, plan ağırlığı ortalaması {plan:.7f}")
print("BS / MCB / ECE10 / ortalama p (olgun günler)")
for k in OZ:
    b = corp(q["p" + k].to_numpy(), Y); print(f"   {k:8s} {b[0]:.7f} / {b[1]:.7f} / {ece(q['p' + k].to_numpy(), Y):.7f} / {q['p' + k].mean():.7f}")
F = Z.fiyat.to_numpy(); T = Z.temiz.to_numpy(); N = len(Z); R = {}
for k in OZ + ["al-tut", "statik"]:
    rows = []
    for j in range(20):
        m = N - j - 2; ix = Z.index[j:]
        if k == "statik": w = np.full(m, round(hedef, 7))
        elif k == "al-tut": w = kural_agirlik(np.zeros(m, bool))[0]
        else: w = kural_agirlik((T & (Z["p" + k].to_numpy() >= 0.2))[j:][:m])[0]
        nav, emir, ucret = defter2(F[j:][1:], w); rows.append(istat(nav, ix) + [emir, float(ucret)])
    R[k] = np.array(rows); md = np.median(R[k], 0)
    print(f"{k:8s} medyan son {md[0]:.3f} $, DD {md[1]:.3f}%, Sharpe0 {md[2]:.3f}, yıllık {md[3]:.3f}%, emir {md[4]:.0f}, ücret {md[5]:.2f} $; zarar eden başlangıç {int((R[k][:, 0] < 500).sum())}")
for e in ("statik", "al-tut"):
    d = R["rv"] - R[e]
    print(f"RV − {e}: kazanılan başlangıç son {int((d[:, 0] > 0).sum())}, DD {int((d[:, 1] > 0).sum())}, Sharpe0 {int((d[:, 2] > 0).sum())}, "
          f"DD ve Sharpe birlikte {int(((d[:, 1] > 0) & (d[:, 2] > 0)).sum())}/20")
print(f"ölçüt (≥15/20 birlikte): {int(((R['rv'][:, 1] > R['statik'][:, 1]) & (R['rv'][:, 2] > R['statik'][:, 2])).sum()) >= 15}")
