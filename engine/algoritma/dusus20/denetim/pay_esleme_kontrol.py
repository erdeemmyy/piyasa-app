"""#21 risk21ae bağımsız tekrarı: aynı derinlik ve VIX'te kayıp tek günde mi geldi, yayılarak mı? Sonrasında %5 düşüş sıklığı farklı mı?
pay(t): son 20 kapanıştaki EN SON zirveden (eşitlikte sonuncusu) bu yana günlük negatif log hareketlerin en büyüğünün, negatif hareketler
toplamına oranı; bugün zirveyse 0,5. süre(t): zirveden bu yana seans (0 … 19).
Eşleme (üçüncü taraf tanımı, GERİYE DÖNÜK TANI, işlemde kullanılmaz): baskın (pay > 0,5) ile yaygın (pay ≤ 0,5) günler, derinlik > 0;
aynı yıl, derinlik farkı ≤ 25 bp, VIX farkı ≤ 1 puan, aralık ≥ 20 seans; maliyet = derinlik farkı/25 bp + VIX farkı, küçükten büyüğe açgözlü,
gün tekrarı yok. Ek (istenen): (a) süre de eşit, (b) süre farkı ≤ 2; (c) ufku örtüşmeyen alt örnek: seçilen tüm günlerin [t, t+21]
pencereleri birbirinden ve çift içinde ayrık, yani sıralı tüm seçili günler arası ≥ 22 seans (maliyet sırasıyla açgözlü). Sonuç = sonraki %5 ihlali (ilk_alarm hedefi, t+2…t+21 vs t+1).
Model kısmı: baz (log VIX + dd) + pay; eğitim / R eşik / ilk alarm / 500 $ dusus_ekli_kontrol ile aynı.
Çalıştır: python3 -I pay_esleme_kontrol.py yahoo.csv > ../sonuc/pay_esleme.txt"""
import os, io, sys, runpy, contextlib
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression

BURA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURA)
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    M = runpy.run_path(os.path.join(BURA, "dusus_ekli_kontrol.py"), run_name="dusus_ekli")
X, spy, P, F, puan, yol, D = M["X"], M["spy"], M["P"], M["F"], M["puan"], M["yol"], M["D"]

c = spy.to_numpy(); pay = np.full(len(c), np.nan); sure = np.full(len(c), np.nan)
for t in range(19, len(c)):
    p = c[t - 19:t + 1]; z = int(np.flatnonzero(p == p.max())[-1]); sure[t] = 19 - z
    if z == 19:
        pay[t] = 0.5
    else:
        kay = [max(np.log(p[k] / p[k + 1]), 0.0) for k in range(z, 19)]
        pay[t] = max(kay) / sum(kay)
X["pay"] = pd.Series(pay, spy.index).reindex(X.index); X["sure"] = pd.Series(sure, spy.index).reindex(X.index)
Z = X.loc["2016":"2025"]
der = 1 - np.exp(Z.dd.to_numpy()); vix = np.exp(Z.vix.to_numpy()); yil = Z.index.year.to_numpy(); hy = Z.y.to_numpy().astype(int)
sr = Z.sure.to_numpy(); py = Z.pay.to_numpy()
print(f"2016-25: derinlik > 0 gün {int((der > 0).sum())}; baskın {int(((der > 0) & (py > .5)).sum())}, yaygın {int(((der > 0) & (py <= .5)).sum())}; VIX aralığı {vix.min():.2f}…{vix.max():.2f}")


def esle(sure_esik=None):
    A = [i for i in range(len(Z)) if der[i] > 0 and py[i] > .5]; B = [j for j in range(len(Z)) if der[j] > 0 and py[j] <= .5]
    aday = []
    for i in A:
        for j in B:
            dd_, vv = abs(der[i] - der[j]) / .0025, abs(vix[i] - vix[j])
            if yil[i] == yil[j] and abs(i - j) >= 20 and dd_ <= 1 and vv <= 1 and (sure_esik is None or abs(sr[i] - sr[j]) <= sure_esik):
                aday.append((dd_ + vv, i, j))
    aday.sort(); kul = set(); out = []
    for _, i, j in aday:
        if i not in kul and j not in kul:
            kul |= {i, j}; out.append((i, j))
    return out


def ayrik(cift):
    secili, gun = [], []
    for i, j in cift:                                  # cift maliyet sırasında
        if abs(i - j) > 21 and all(abs(i - g) > 21 and abs(j - g) > 21 for g in gun):   # çift içi de ≥ 22 seans
            secili.append((i, j)); gun += [i, j]
    sira = np.sort(gun)
    if len(sira) > 1 and np.diff(sira).min() <= 21:                                     # test: tüm seçili günler sıralı aralıkta ayrık
        raise RuntimeError("örtüşen ufuk")
    return secili


def rapor(ad, cift, ayrinti=True):
    if not cift:
        print(f"   {ad}: çift yok"); return
    i, j = np.array(cift).T; fark = hy[j] - hy[i]
    s = f"   {ad}: çift {len(cift)}, ihlal baskın {hy[i].sum()} / yaygın {hy[j].sum()}, fark {100 * fark.mean():+.2f} puan"
    if ayrinti:
        yy = np.unique(yil[i]); loo = [fark[yil[i] != y].mean() for y in yy]
        s += f" | yıl çıkınca {100 * min(loo):+.2f} … {100 * max(loo):+.2f} | yıl yıl (yaygın − baskın) {pd.Series(fark).groupby(yil[i]).sum().to_dict()}"
        s += f" | ort. derinlik farkı {1e4 * abs(der[i] - der[j]).mean():.2f} bp, VIX farkı {abs(vix[i] - vix[j]).mean():.3f}, süre farkı {abs(sr[i] - sr[j]).mean():.2f}"
    print(s)


print("\neşleme (yaygın − baskın: sonraki 20 seansta %5 ihlali)")
for ad, se in (("üçüncü taraf tanımı", None), ("süre eşit", 0), ("süre farkı ≤ 2", 2)):
    cf = esle(se); rapor(ad, cf); rapor(f"   └ ufku örtüşmeyen alt örnek", ayrik(cf))

# model: baz + pay
kol = ["vix", "dd", "pay"]; pr, fl = [], []
for y_ in range(2013, 2026):
    te = X[X.index.year == y_]; tr = X[X.bit < te.index.min()]; gec = X[X.index < te.index.min()].iloc[-252:]
    a = tr[kol].to_numpy(); m, s = a.mean(0), a.std(0); mod = LogisticRegression().fit((a - m) / s, tr.y.to_numpy())
    pt = mod.predict_proba((te[kol].to_numpy() - m) / s)[:, 1]; tum = np.r_[mod.predict_proba((gec[kol].to_numpy() - m) / s)[:, 1], pt]
    pr.append(pd.Series(pt, te.index)); fl.append(pd.Series([pt[k] >= np.quantile(tum[k:k + 252], 0.8) for k in range(len(pt))], te.index))
P["baz+pay"] = pd.concat(pr); F["baz+pay"] = pd.concat(fl)
y = X.y.loc["2016":"2025"]; REF = ("vix", "rv", "baz")
b, e = puan(P["baz+pay"], y); bb, eb = puan(P["baz"], y)
iz = lambda k, j: puan(P[k], y.iloc[j::20])[0]
izg = sum(all(iz("baz+pay", j) < iz(r, j) for r in REF) for j in range(20))
gun = all(b < puan(P[r], y)[0] and e < puan(P[r], y)[1] for r in REF)
V = np.array([yol("baz+pay", j) for j in range(20)]); ort = np.ones(20, bool)
for r in REF:
    ort &= (V[:, 0] - D[r][:, 0] > .005) & (V[:, 1] - D[r][:, 1] > 1e-6)
m = np.median(V, axis=0)
print(f"\nmodel baz+pay: Brier/ECE10 {b:.7f}/{e:.7f} (baz {bb:.7f}/{eb:.7f}); günlük ölçüt {'evet' if gun else 'hayır'}; ızgara {izg}/20; "
      f"500 $ {m[0]:.3f} / {m[1]:.3f} (emir {m[2]:g}); ortak {int(ort.sum())}/20 → {'GEÇTİ' if gun and izg >= 15 and ort.sum() >= 15 else 'geçmedi'}")
