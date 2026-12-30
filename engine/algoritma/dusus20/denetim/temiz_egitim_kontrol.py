"""#21 risk21bg bağımsız tekrarı: eğitimi yalnız "temiz" günlerle (son 20 seansta hiçbir kapanış önceki 20 kapanış zirvesinin %95'ine inmemiş) kurmak.
Havuz modeli: ilk_alarm.py Pt[("L", k)] (bit < yıl başı, 2008-05-08+ tüm günler). Kısıtlı model: aynı X, aynı fit() (standartlaştırma + lojistik),
eğitim = bit < yıl başı VE temiz. Temiz tanımı temiz_gun_kontrol ile aynı, X'in tüm günleri için konumdan yeniden sayıldı.
Puan: 2019-21, 2022-25, 2019-25 temiz karar günlerinde Brier/ECE10. Hesap: p = temizse olasılık, değilse 0; p ≥ 0,20 → 20 seans yarım (kural_agirlik),
ilk_alarm.defter2 (Decimal, kuruş ROUND_HALF_EVEN, adet 6 basamak ROUND_DOWN), 1,50 $ + %0,1, 20 başlangıç; medyan = 10. ve 11. değerin ortalaması (yuvarlanmaz).
RV düşüş farkı: her başlangıçta en derin düşüşün tepe/dip tarihleri ve 2020 Şubat-Mart'ta yarım gün sayısı (havuz vs kısıtlı).
Çalıştır: python3 -I temiz_egitim_kontrol.py yahoo.csv > ../sonuc/temiz_egitim.txt"""
import os, io, sys, runpy, contextlib
import numpy as np, pandas as pd

BURA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURA)
from ilk_alarm_kural import kural_agirlik

with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    M = runpy.run_path(os.path.join(BURA, "ilk_alarm.py"), run_name="ilk_alarm")
Pt, X, OZ, spy, defter2, fit = M["Pt"], M["X"], M["OZ"], M["spy"], M["defter2"], M["fit"]
c = spy.to_numpy(); pos = {t: i for i, t in enumerate(spy.index)}
ihlal = np.zeros(len(c), bool)
for i in range(20, len(c)): ihlal[i] = c[i] <= 0.95 * c[i - 20:i].max()
temiz = pd.Series([pos[t] >= 39 and not ihlal[pos[t] - 19:pos[t] + 1].any() for t in X.index], X.index)
sig = lambda a: 1 / (1 + np.exp(-a))

Z = pd.DataFrame(index=X.loc["2019":"2025"].index); Z["y"] = X.y; Z["temiz"] = temiz; Z["fiyat"] = spy.loc[Z.index]
egitim_n = {}
for yil in range(2019, 2026):
    te = Z.index[Z.index.year == yil]; tr = X[(X.bit < te[0]) & temiz]
    assert tr.bit.max() < te[0] and tr.y.notna().all(); egitim_n[yil] = (len(tr), int((X.bit < te[0]).sum()))
    for k in OZ:
        Z.loc[te, "c" + k] = sig(fit(tr, k)(X.loc[te]))
for k in OZ: Z["p" + k] = Pt[("L", k)].loc[Z.index]
U = Z[Z.temiz]; K = [U.loc[:"2021"], U.loc["2022":], U]
print(f"temiz karar günü (n, pozitif): {[(len(a), int(a.y.sum())) for a in K]}; eğitim satırı temiz/tümü: {egitim_n}")


def puan(p, y):
    e = p - y; return np.mean(e ** 2), sum(abs(e[np.floor(10 * p) == j].sum()) for j in range(10)) / len(y)


def hesap(p, ayrinti=False):
    S = []
    for j in range(20):
        b = Z.iloc[j:]; n = len(b) - 2; w = kural_agirlik(p[j:][:n] >= 0.2)[0]
        nav, emir, uc = defter2(b.fiyat.to_numpy()[1:], w); r = nav[1:] / nav[:-1] - 1
        dd = nav / np.maximum.accumulate(nav) - 1; it = int(np.argmin(dd)); ip = int(np.argmax(nav[:it + 1]))
        gt = b.index[1:]; kr = gt.slice_indexer("2020-02-01", "2020-03-31")
        S.append([nav[-1], 100 * dd.min(), np.sqrt(252) * r.mean() / r.std(ddof=1), emir, uc, gt[max(ip - 1, 0)], gt[it - 1], int((w[kr] == 0.5).sum())])
    A = np.array([s[:5] for s in S], float); med = np.median(A, 0)
    return med, S, np.sort(A[:, 0])[9:11]


Sc = {}
for k, kk in [(k, "p" + k) for k in OZ] + [("c" + k, "c" + k) for k in OZ]:
    Sc[k] = [puan(a[kk].to_numpy(), a.y.to_numpy()) for a in K]
    p = np.where(Z.temiz, Z[kk], 0.0); med, S, orta = hesap(p)
    print(f"{k:9s} Brier/ECE10 19-21 {Sc[k][0][0]:.6f}/{Sc[k][0][1]:.6f}  22-25 {Sc[k][1][0]:.6f}/{Sc[k][1][1]:.6f}  19-25 {Sc[k][2][0]:.6f}/{Sc[k][2][1]:.6f} | "
          f"son medyan {med[0]:.4f} $ (10./11. {orta[0]:.2f}/{orta[1]:.2f}), DD {med[1]:.4f}, Sharpe0 {med[2]:.4f}, emir {med[3]:.1f}, ücret {med[4]:.3f}")
    if k in ("rv", "crv"):
        dd = [s[1] for s in S]; print(f"          DD başlangıç başına: min {min(dd):.2f}, maks {max(dd):.2f}; en derin düşüş tepe→dip tarihleri: "
                                     f"{sorted(set((str(s[5].date()), str(s[6].date())) for s in S))}; 2020 Şub-Mar yarım gün: {sorted(set(s[7] for s in S))}")
med, S, _ = hesap(np.where(np.ones(len(Z), bool), Z.pvix, 0.0)); print(f"sınırsız VIX: {med[0]:.4f} $, DD {med[1]:.4f}")
med, S, _ = hesap(np.zeros(len(Z))); print(f"al-tut: {med[0]:.4f} $, DD {med[1]:.4f}; en derin düşüş {S[0][5].date()} → {S[0][6].date()}")
print("ölçüt (kısıtlı, iki kesitte Brier ve ECE10 havuzdan düşük; ek değişkenlerde ayrıca havuz/kısıtlı VIX ve RV'den):")
for k in OZ:
    ref = [k] + ([] if k in ("vix", "rv") else ["vix", "rv", "cvix", "crv"])
    print(f"   {k}: {all(Sc['c' + k][s][i] < Sc[r][s][i] for s in (0, 1) for i in (0, 1) for r in ref)}")
F = Z.loc["2020-01-21":"2020-03-06", ["temiz", "prv", "crv"]]
print("2020 başı, temiz günlerde RV olasılıkları (havuz / kısıtlı), ≥0,20 olan günler ve en yüksekler:")
Ft = F[F.temiz]; print(f"   havuz ≥0,20: {[str(t.date()) for t in Ft.index[Ft.prv >= 0.2]]}; kısıtlı ≥0,20: {[str(t.date()) for t in Ft.index[Ft.crv >= 0.2]]}")
print(f"   en yüksek havuz {Ft.prv.max():.4f} ({Ft.prv.idxmax().date()}), kısıtlı {Ft.crv.max():.4f} ({Ft.crv.idxmax().date()}); ilk temiz olmayan gün {F.index[~F.temiz][0].date()}")
t0 = Ft.prv.idxmax(); print(f"   {t0.date()}: X.rv (log 20g oynaklık) {X.rv.loc[t0]:.4f}; 2020 eğitiminde rv ortalama tümü {X[X.bit < Z.loc['2020'].index[0]].rv.mean():.4f}, temiz {X[(X.bit < Z.loc['2020'].index[0]) & temiz].rv.mean():.4f}")
from sklearn.linear_model import LogisticRegression
def parca(tr):
    a = tr[["rv"]].to_numpy(); m, sd = a.mean(0), a.std(0); L = LogisticRegression().fit((a - m) / sd, tr.y.to_numpy())
    return m[0], sd[0], L.intercept_[0], L.coef_[0, 0]
b0 = Z.loc["2020"].index[0]; H = parca(X[X.bit < b0]); T_ = parca(X[(X.bit < b0) & temiz]); x0 = X.rv.loc[t0]
f = lambda m, sd, a, b: sig(a + b * (x0 - m) / sd)
assert abs(f(*H) - Z.prv.loc[t0]) < 1e-12 and abs(f(*T_) - Z.crv.loc[t0]) < 1e-12
print(f"2020-02-24 ayrıştırma (ortalama, std, sabit, eğim): havuz {tuple(round(float(v), 4) for v in H)}, temiz {tuple(round(float(v), 4) for v in T_)}")
print(f"   havuz {f(*H):.4f}; yalnız ortalama temize {f(T_[0], *H[1:]):.4f}; + std {f(*T_[:2], *H[2:]):.4f}; + sabit {f(*T_[:3], H[3]):.4f}; + eğim = temiz {f(*T_):.4f}")
print(f"   yalnız sabit ve eğim temize (ortalama/std havuz): {f(*H[:2], *T_[2:]):.4f}; ham ölçekte (x−m)/sd·b: havuz eğim/sd {H[3] / H[1]:.4f}, temiz {T_[3] / T_[1]:.4f}")
