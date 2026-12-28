"""#21 risk21af bağımsız tekrarı: zirveden geçen süre (son 20 kapanışın en son zirvesinden bu yana seans) modele eklenince ne oluyor?
Modeller: süre = log VIX + dd + süre; süre+pay = log VIX + dd + süre + pay (pay ve süre pay_esleme_kontrol'den, döngüyle).
Eğitim / R eşik / ilk alarm / 500 $ dusus_ekli_kontrol ile aynı. Ölçüt (üçüncü taraf ön tanımı): günlük Brier ve ECE10 tüm kıyaslardan düşük
(VIX, RV, baz; süre+pay için ayrıca süre), ızgara ≥15/20, 500 $ son bakiye ve düşüşte tüm kıyaslara karşı ortak ≥15/20.
Ek (istenen): süre modelinin baz modele göre bakiye farkının ne kadarı daha az emirden (ücretten) geliyor? Aynı ağırlık yolları ücretsiz
defterde (1,50 $ ve %0,1 = 0) yeniden işlenir: brüt fark = ücretsiz bakiye farkı; ücret payı = net fark − brüt fark.
Çalıştır: python3 -I sure_model_kontrol.py yahoo.csv > ../sonuc/sure_model.txt"""
import os, io, sys, runpy, contextlib
import numpy as np, pandas as pd
from decimal import Decimal as D_
from sklearn.linear_model import LogisticRegression

BURA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURA)
from ilk_alarm_kural import kural_agirlik

with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    M = runpy.run_path(os.path.join(BURA, "pay_esleme_kontrol.py"), run_name="pay_esleme")
X, spy, P, F, puan, yol, D = M["X"], M["spy"], M["P"], M["F"], M["puan"], M["yol"], M["D"]
Zg, defter2 = yol.__globals__["Zg"], yol.__globals__["defter2"]

for ad, kol in (("süre", ["vix", "dd", "sure"]), ("süre+pay", ["vix", "dd", "sure", "pay"])):
    pr, fl = [], []
    for y_ in range(2013, 2026):
        te = X[X.index.year == y_]; tr = X[X.bit < te.index.min()]; gec = X[X.index < te.index.min()].iloc[-252:]
        a = tr[kol].to_numpy(); m, s = a.mean(0), a.std(0); mod = LogisticRegression().fit((a - m) / s, tr.y.to_numpy())
        pt = mod.predict_proba((te[kol].to_numpy() - m) / s)[:, 1]; tum = np.r_[mod.predict_proba((gec[kol].to_numpy() - m) / s)[:, 1], pt]
        pr.append(pd.Series(pt, te.index)); fl.append(pd.Series([pt[k] >= np.quantile(tum[k:k + 252], 0.8) for k in range(len(pt))], te.index))
    P[ad] = pd.concat(pr); F[ad] = pd.concat(fl); D[ad] = np.array([yol(ad, j) for j in range(20)])
D["baz+pay"] = np.array([yol("baz+pay", j) for j in range(20)])
y = X.y.loc["2016":"2025"]
iz = lambda k, j: puan(P[k], y.iloc[j::20])[0]
print("olasılık 2016-25: Brier / ECE10")
for k in ("vix", "rv", "baz", "baz+pay", "süre", "süre+pay"):
    b, e = puan(P[k], y); print(f"   {k:9s} {b:.7f} / {e:.7f}")
yy = sorted(set(y.index.year))
iyi = [puan(P["süre+pay"], y[y.index.year == t])[0] < puan(P["süre"], y[y.index.year == t])[0] for t in yy]
print(f"   süre+pay, süreden düşük Brier: {sum(iyi)}/10 yıl ({', '.join(str(t) for t, v in zip(yy, iyi) if not v)} hariç)")

print("\n500 $ (20 başlangıç medyanı): son $ / düşüş % / emir / ücret $ / yarım gün %")
for k in ("vix", "rv", "baz", "baz+pay", "süre", "süre+pay"):
    m = np.median(D[k], axis=0); print(f"   {k:9s} {m[0]:9.3f} / {m[1]:8.3f} / {m[2]:3g} / {m[3]:8.3f} / {m[4]:6.3f}")

print("\nölçütler")
for k, ref in (("süre", ("vix", "rv", "baz")), ("süre+pay", ("vix", "rv", "baz", "süre"))):
    b, e = puan(P[k], y); gun = all(b < puan(P[r], y)[0] and e < puan(P[r], y)[1] for r in ref)
    izg = sum(all(iz(k, j) < iz(r, j) for r in ref) for j in range(20)); ort = np.ones(20, bool); parca = []
    for r in ref:
        a_ = D[k][:, 0] - D[r][:, 0] > .005; b_ = D[k][:, 1] - D[r][:, 1] > 1e-6; ort &= a_ & b_; parca.append(f"{r} {a_.sum()}/{b_.sum()}")
    print(f"   {k:9s} günlük {'evet' if gun else 'hayır'} | ızgara {izg}/20 | 500 $ son/düşüş: {', '.join(parca)} | ortak {int(ort.sum())}/20 → "
          f"{'GEÇTİ' if gun and izg >= 15 and ort.sum() >= 15 else 'geçmedi'}")


def ucretsiz(k, j):
    Zj = Zg.iloc[j:]; fiyat = spy.loc[Zj.index].to_numpy()[1:]; n = len(fiyat) - 1
    w = kural_agirlik(F[k].loc[Zj.index].to_numpy()[:n])[0]
    return defter2(fiyat, w, sabit=D_(0), oran=D_(0))[0][-1]


print("\nbakiye farkı ayrıştırması (aynı ağırlık yolları; brüt = ücretsiz defter; ücret payı = net − brüt), 20 başlangıç")
for a, b in (("süre", "baz"), ("süre+pay", "baz"), ("süre+pay", "süre")):
    net = D[a][:, 0] - D[b][:, 0]; brut = np.array([ucretsiz(a, j) - ucretsiz(b, j) for j in range(20)]); uc = net - brut
    dem = D[a][:, 2] - D[b][:, 2]; dfee = D[a][:, 3] - D[b][:, 3]
    print(f"   {a} − {b}: net medyan {np.median(net):+8.3f} $ (artı {int((net > 0).sum())}/20) | brüt (ücretsiz) {np.median(brut):+8.3f} $ (artı {int((brut > 0).sum())}/20)"
          f" | ücret payı {np.median(uc):+8.3f} $ (aralık {uc.min():+.2f} … {uc.max():+.2f}) | emir farkı {np.median(dem):+g}, ödenen ücret farkı {np.median(dfee):+.3f} $")
