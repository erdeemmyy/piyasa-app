"""#21 risk21bm bağımsız tekrarı: VIX + genişlik modeline 9 sektör ETF'sinin son 20 seanstaki 36 ikili Pearson korelasyonunun ortalaması (ρ̄).
ρ̄(t): r = günlük basit getiri (t−19…t), her ETF ortalamadan arındırılıp birim norma bölünür, korelasyon matrisi = Aᵀ A, üst üçgen ortalaması (kendi döngümüz).
Model: [vix, breadth, ρ̄] standartlaştırma + lojistik (C=1), eğitim bit < yıl başı (ilk_alarm X, 2008-05-08+). Ana model (VIX+genişlik) aynı kurulumla
yeniden kurulup Pt breadth ile eşitliği denetlenir. Puan: Brier, CORP (corp_kontrol.corp), ECE10; tüm 1760 gün ve sabit 670 ortak gün (#70).
Hesap: temiz günlerde p ≥ 0,20 → 20 seans yarım, defter2, 20 başlangıç medyanı.
Çalıştır: python3 -I sektor_korelasyon_kontrol.py yahoo.csv > ../sonuc/sektor_korelasyon.txt"""
import os, io, sys, runpy, contextlib
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression

BURA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURA)
from ilk_alarm_kural import kural_agirlik

sys.argv = sys.argv[:2]
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    C = runpy.run_path(os.path.join(BURA, "corp_kontrol.py"), run_name="corp")
    M = runpy.run_path(os.path.join(BURA, "ilk_alarm.py"), run_name="ilk_alarm")
Z, P, Y, ortak, corp, U = C["Z"], dict(C["P"]), C["Y"], C["ortak"], C["corp"], C["U"]
X, d, spy, defter2 = M["X"], M["d"], M["spy"], M["defter2"]
SEK = "XLK XLF XLE XLV XLI XLY XLP XLU XLB".split()
fy = d[SEK].to_numpy(); gp = {t: i for i, t in enumerate(d.index)}
rho = {}
for t in X.index:
    i = gp[t]; r = fy[i - 19:i + 1] / fy[i - 20:i] - 1; a = r - r.mean(0); a = a / np.sqrt((a * a).sum(0))
    R = a.T @ a; rho[t] = R[np.triu_indices(9, 1)].mean()
X = X.assign(rho=pd.Series(rho)); assert X.rho.notna().all()
yil = Z.index.year.to_numpy()
for y in range(2019, 2026):
    te = Z.index[yil == y]; tr = X[X.bit < te[0]]; assert tr.bit.max() < te[0]
    for ad, kol in (("ana", ["vix", "breadth"]), ("sync", ["vix", "breadth", "rho"])):
        a = tr[kol].to_numpy(); m, sd = a.mean(0), a.std(0); L = LogisticRegression().fit((a - m) / sd, tr.y.to_numpy())
        p = L.predict_proba((X.loc[te, kol].to_numpy() - m) / sd)[:, 1]
        if ad == "ana": assert np.allclose(p, P["breadth"][yil == y], atol=1e-10)
        else:
            P["sync"] = P.get("sync", np.zeros(len(Z))); P["sync"][yil == y] = p
            e = Y[yil == y]; print(f"{y}: ρ̄ standart eğimi {L.coef_[0, -1]:+.5f}; Brier farkı (sync − genişlik) {np.mean((p - e) ** 2 - (P['breadth'][yil == y] - e) ** 2):+.7f}")
T = Z.temiz.to_numpy(); fs, fb = T & (P["sync"] >= 0.2), T & (P["breadth"] >= 0.2)
print(f"temiz günde eşik değişimi: {int((fs != fb).sum())}")


def ece(p, y): e = p - y; return sum(abs(e[np.floor(10 * p) == j].sum()) for j in range(10)) / len(y)


MOD = ["vix", "rv", "breadth", "sync"]; gec = []
for ad, m in (("tümü", np.ones(len(Z), bool)), ("sabit 670", ortak)):
    for kes, mm in (("birlikte", m), ("2019-21", m & (yil <= 2021)), ("2022-25", m & (yil >= 2022))):
        R = {k: corp(P[k][mm], Y[mm]) for k in MOD}
        print(f"{ad} {kes} (n {mm.sum()}): BS / MCB / DSC / ECE10")
        for k in MOD: print(f"   {k:8s} {R[k][0]:.8f} / {R[k][1]:.8f} / {R[k][2]:.8f} / {ece(P[k][mm], Y[mm]):.8f}")
        if kes != "birlikte": gec.append(all(R["sync"][i] < R[r][i] for i in (0, 1) for r in ("vix", "rv", "breadth")))
print(f"ortak ölçüt (Brier ve MCB, iki kesit, iki gün kümesi; genişlik, VIX, RV'ye karşı): {all(gec)} {gec}")


def hesap(p):
    S = []
    for j in range(20):
        b = Z.iloc[j:]; n = len(b) - 2; w = kural_agirlik(p[j:][:n] >= 0.2)[0]
        nav, emir, uc = defter2(spy.loc[b.index].to_numpy()[1:], w); r = nav[1:] / nav[:-1] - 1
        S.append([nav[-1], 100 * (nav / np.maximum.accumulate(nav) - 1).min(), np.sqrt(252) * r.mean() / r.std(ddof=1), emir, uc])
    return np.median(np.array(S), 0)


print("hesap (son $ / DD / Sharpe0 / emir / ücret):")
for k in ("breadth", "sync", "rv"):
    h = hesap(np.where(T, P[k], 0.0)); print(f"   {k:8s} {h[0]:.3f} / {h[1]:.4f} / {h[2]:.4f} / {h[3]:.0f} / {h[4]:.3f}")
h = hesap(np.zeros(len(Z))); print(f"   al-tut   {h[0]:.3f} / {h[1]:.4f} / {h[2]:.4f}")
