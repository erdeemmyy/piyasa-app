"""#21 risk21bi bağımsız tekrarı: log RV'ye son 20 günde getiri karelerinin negatif günlere düşen payı (Patton-Sheppard'ın günlük vekili) eklenir.
neg(t) = Σ_{i=t−19..t, r_i<0} r_i² / Σ_{i=t−19..t} r_i²,  r_i = c_i / c_{i−1} − 1 (SPY kapanış, konumdan döngüyle).
Model: [rv, neg] standartlaştırılır (eğitim ortalaması/std, ddof=0) + lojistik (C=1); eğitim = bit < yıl başı olan 2008-05-08+ tüm günler (ilk_alarm X).
Puan: 2019-21, 2022-25, 2019-25 tüm günlerde Brier/ECE10; ölçüt: iki kesitte Brier ve ECE10 hem RV hem VIX'ten kesin düşük.
Hesap (#65 kurgusu): p = temizse olasılık değilse 0; p ≥ 0,20 → 20 seans yarım (kural_agirlik), defter2, 20 başlangıç medyanı.
Bayrağı değişen temiz günler tarih, iki olasılık ve hangi yönde değiştiğiyle listelenir.
Çalıştır: python3 -I negatif_pay_kontrol.py yahoo.csv > ../sonuc/negatif_pay.txt"""
import os, io, sys, runpy, contextlib
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression

BURA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURA)
from ilk_alarm_kural import kural_agirlik

with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    M = runpy.run_path(os.path.join(BURA, "ilk_alarm.py"), run_name="ilk_alarm")
Pt, X, OZ, spy, defter2 = M["Pt"], M["X"], M["OZ"], M["spy"], M["defter2"]
c = spy.to_numpy(); pos = {t: i for i, t in enumerate(spy.index)}
neg = {}
for t in X.index:
    i = pos[t]; r = c[i - 19:i + 1] / c[i - 20:i] - 1; neg[t] = (r[r < 0] ** 2).sum() / (r ** 2).sum()
X = X.assign(neg=pd.Series(neg))
assert X.neg.between(0, 1).all()
ihlal = np.zeros(len(c), bool)
for i in range(20, len(c)): ihlal[i] = c[i] <= 0.95 * c[i - 20:i].max()
Z = pd.DataFrame(index=X.loc["2019":"2025"].index); Z["y"] = X.y; Z["fiyat"] = spy.loc[Z.index]
Z["temiz"] = [not ihlal[pos[t] - 19:pos[t] + 1].any() for t in Z.index]
for k in OZ: Z["p" + k] = Pt[("L", k)].loc[Z.index]
for yil in range(2019, 2026):
    te = Z.index[Z.index.year == yil]; tr = X[X.bit < te[0]]; assert tr.bit.max() < te[0] and tr.y.notna().all()
    a = tr[["rv", "neg"]].to_numpy(); m, sd = a.mean(0), a.std(0)
    L = LogisticRegression().fit((a - m) / sd, tr.y.to_numpy())
    Z.loc[te, "pneg"] = L.predict_proba((X.loc[te, ["rv", "neg"]].to_numpy() - m) / sd)[:, 1]
    if yil == 2025: print(f"2025 eğitimi: n {len(tr)}, katsayı (rv, neg, standart) {np.round(L.coef_[0], 4).tolist()}, sabit {L.intercept_[0]:.4f}")


def puan(p, y):
    e = p - y; return np.mean(e ** 2), sum(abs(e[np.floor(10 * p) == j].sum()) for j in range(10)) / len(y)


K = [Z.loc[:"2021"], Z.loc["2022":], Z]
print(f"n/pozitif {[(len(a), int(a.y.sum())) for a in K]}")
S = {k: [puan(a["p" + k].to_numpy(), a.y.to_numpy()) for a in K] for k in OZ + ["neg"]}
for k in S: print(f"   {k:8s} Brier/ECE10 19-21 {S[k][0][0]:.6f}/{S[k][0][1]:.6f}  22-25 {S[k][1][0]:.6f}/{S[k][1][1]:.6f}  19-25 {S[k][2][0]:.6f}/{S[k][2][1]:.6f}")
for k in ("term", "credit", "breadth", "neg"):
    print(f"   ölçüt {k}: {all(S[k][s][i] < S[r][s][i] for s in (0, 1) for i in (0, 1) for r in ('rv', 'vix'))}; "
          f"Brier < RV iki kesitte {all(S[k][s][0] < S['rv'][s][0] for s in (0, 1))}, 2019-21 Brier/ECE < VIX {S[k][0][0] < S['vix'][0][0]}/{S[k][0][1] < S['vix'][0][1]}")
yk = [int(puan(Z.loc[str(y), "pneg"].to_numpy(), Z.loc[str(y), "y"].to_numpy())[0] < puan(Z.loc[str(y), "prv"].to_numpy(), Z.loc[str(y), "y"].to_numpy())[0]) for y in range(2019, 2026)]
print(f"   yıllık Brier neg < RV: {sum(yk)}/7 {dict(zip(range(2019, 2026), yk))}")


def hesap(p):
    R = []
    for j in range(20):
        b = Z.iloc[j:]; n = len(b) - 2; w = kural_agirlik(p[j:][:n] >= 0.2)[0]
        nav, emir, uc = defter2(b.fiyat.to_numpy()[1:], w); r = nav[1:] / nav[:-1] - 1
        R.append([nav[-1], 100 * (nav / np.maximum.accumulate(nav) - 1).min(), np.sqrt(252) * r.mean() / r.std(ddof=1), emir, uc])
    return np.median(np.array(R), 0)


print("hesap (son $, DD, Sharpe0, emir, ücret; 20 başlangıç medyanı):")
for k in OZ + ["neg"]:
    h = hesap(np.where(Z.temiz, Z["p" + k], 0.0)); print(f"   {k:8s} {h[0]:.3f} / {h[1]:.4f} / {h[2]:.4f} / {h[3]:.0f} / {h[4]:.3f}")
h = hesap(np.zeros(len(Z))); print(f"   al-tut   {h[0]:.3f} / {h[1]:.4f}")
fa = Z.temiz & (Z.pneg >= 0.2); fb = Z.temiz & (Z.prv >= 0.2); fark = Z.index[fa != fb]
print(f"bayrağı değişen temiz gün: {len(fark)} (yalnız RV'de {int((fb & ~fa).sum())}, yalnız neg'de {int((fa & ~fb).sum())})")
for t in fark:
    print(f"   {t.date()}: RV {Z.prv[t]:.4f} → neg {Z.pneg[t]:.4f} ({'açıldı' if fa[t] else 'kapandı'}); neg payı {X.neg[t]:.3f}")
for ad, f in (("neg", fa), ("RV", fb)):
    w = kural_agirlik(f.to_numpy()[:len(Z) - 2])[0]; nav = defter2(Z.fiyat.to_numpy()[1:], w)[0]
    print(f"başlangıç 0 en derin dip ({ad}): {Z.index[1:][int(np.argmin(nav / np.maximum.accumulate(nav))) - 1].date()}; 2020 Şub-Mar yarım gün {int((w[Z.index[:len(w)].slice_indexer('2020-02-01', '2020-03-31')] == 0.5).sum())}")
