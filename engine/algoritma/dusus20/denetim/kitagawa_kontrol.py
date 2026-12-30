"""#21 risk21bf bağımsız tekrarı: VIX bantlarıyla (kesim 15/20/25; bant = kaç kesimin ≤ VIX olduğu) Kitagawa ayrıştırması.
Hedef: t+2…t+21 kapanışlarından biri ≤ 0,95·kapanış(t+1) (ilk_alarm.py X.y; bit = t+21. seans tarihi).
Fark (2022-25 − 2019-21 sıklığı) = dağılım Σ(v−u)(q+p)/2 + bant içi Σ(u+v)(q−p)/2 (u, v pay; p, q bant oranı).
2022 sınırı kendi tanımımızla: karar günü konumu t için etiket penceresi t+1…t+21 seansları; penceresi ya da karar günü 2022'ye
değen kararlar çıkarılır (konumdan sayılır, bit sütunu kullanılmaz; sonra üçüncü tarafın 'end < 2022 / 2023+' tanımıyla eşitliği denetlenir).
Bant kapsamı: her kesitte ve her faz alt örneğinde (her 20. karar, 20 faz) bant başına gün sayısı; eksik bant hangi fazda, hangi tarafta.
Sınır duyarlılığı: VIX tam 15/20/25 olan günler ve kesim ±0,01 kaydırılınca bant içi fark.
Bant adayı: her yıl, bit < yılın ilk seansı olan 2008-05-08+ günlerde bant başına (pozitif+1)/(n+2). Brier/ECE10 ve p ≥ 0,20 hesabı (20 başlangıç medyanı).
Çalıştır: python3 -I kitagawa_kontrol.py yahoo.csv > ../sonuc/kitagawa.txt"""
import os, io, sys, runpy, contextlib
import numpy as np, pandas as pd

BURA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURA)
from ilk_alarm_kural import kural_agirlik

with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    M = runpy.run_path(os.path.join(BURA, "ilk_alarm.py"), run_name="ilk_alarm")
Pt, X, spy, d, defter2 = M["Pt"], M["X"], M["spy"], M["d"], M["defter2"]
KES = (15.0, 20.0, 25.0)
vix = d["^VIX"].reindex(X.index); assert vix.notna().all()


def bant(v, kes=KES): return sum((v >= c).astype(int) for c in kes)


g = spy.index; gp = {t: i for i, t in enumerate(g)}
B = pd.DataFrame({"y": X.y, "bit": X.bit, "b": bant(vix)}, X.index)
Z = B.loc["2019":"2025"].copy(); assert len(Z) == 1760 and Z.y.sum() == 287
konum = np.array([gp[t] for t in Z.index]); son = g[np.minimum(konum + 21, len(g) - 1)]
Z["deger22"] = [(t.year == 2022) or (t.year < 2022 and s.year >= 2022) for t, s in zip(Z.index, son)]
assert (son == Z.bit.to_numpy()).all()


def ayir(a, b, yaz=True, ad=""):
    u = np.array([(a.b == k).mean() for k in range(4)]); v = np.array([(b.b == k).mean() for k in range(4)])
    na = np.array([(a.b == k).sum() for k in range(4)]); nb = np.array([(b.b == k).sum() for k in range(4)])
    if (na == 0).any() or (nb == 0).any(): return None, na, nb
    p = np.array([a.y[a.b == k].mean() for k in range(4)]); q = np.array([b.y[b.b == k].mean() for k in range(4)])
    fark, dag, ic = b.y.mean() - a.y.mean(), (v - u) @ (q + p) / 2, (u + v) @ (q - p) / 2
    assert abs(fark - dag - ic) < 1e-12
    if yaz:
        print(f"   {ad}: n {len(a)}/{len(b)}; fark {100 * fark:+.5f} = dağılım {100 * dag:+.5f} + bant içi {100 * ic:+.5f} puan; "
              f"bant n {na.tolist()} / {nb.tolist()}; oran % {np.round(100 * p, 3).tolist()} → {np.round(100 * q, 3).tolist()}")
    return (fark, dag, ic), na, nb


a, b = Z.loc[:"2021"], Z.loc["2022":]
print(f"VIX tam 15/20/25 olan karar günü (2019-25): {int(vix.loc['2019':'2025'].isin(KES).sum())}")
print("Ana ayrıştırma:")
r0 = ayir(a, b, ad="2019-21 → 2022-25")[0]
a2, b2 = a[~a.deger22], b[~b.deger22]
assert a2.index.equals(a[a.bit < "2022"].index) and b2.index.equals(b.loc["2023":].index)
r1 = ayir(a2, b2, ad="2022'ye değen kararlar çıkarıldı (kendi tanım = üçüncü taraf tanımı)")[0]
print(f"   çıkarılan: 2019-21'den {int(a.deger22.sum())} (son karar {a[a.deger22].index[0].date()}…), 2022-25'ten {int(b.deger22.sum())}")
print(f"   kalıcılık ölçütü (fark > 0, bant içi ≥ fark/2, 2022'siz bant içi > 0): {r0[0] > 0 and r0[2] >= r0[0] / 2 and r1[2] > 0}")
print("Sınır duyarlılığı (kesim kaydırma, bant içi puan, tam / 2022'siz):")
for dk in (-0.01, 0.01):
    kes = tuple(c + dk for c in KES); Zk = Z.copy(); Zk["b"] = bant(vix.loc[Z.index], kes)
    x0 = ayir(Zk.loc[:"2021"], Zk.loc["2022":], False)[0]; x1 = ayir(Zk.loc[:"2021"][~a.deger22], Zk.loc["2022":][~b.deger22], False)[0]
    print(f"   kesim {kes}: {100 * x0[2]:+.5f} / {100 * x1[2]:+.5f}")
print("Bir yıl çıkarma (o yıla değen kararlar):")
for yil in range(2019, 2026):
    dg = np.array([(t.year == yil) or (t.year < yil and s.year >= yil) for t, s in zip(Z.index, son)])
    ayir(Z.loc[:"2021"][~dg[:len(a)]], Z.loc["2022":][~dg[len(a):]], ad=f"{yil}")
print("Faz alt örnekleri (her 20. karar; örtüşmeyen etiket pencereleri):")
for cikar in (False, True):
    D_ = []; eksik = []
    for j in range(20):
        h = Z.iloc[j::20]; kh = konum[j::20]; assert (np.diff(kh) >= 20).all()
        if cikar: h = h[~h.deger22]
        r, na, nb = ayir(h.loc[:"2021"], h.loc["2022":], False)
        if r is None:
            eksik.append(f"faz {j}: " + ", ".join([f"2019-21 bant {k}" for k in range(4) if na[k] == 0] + [f"2022-25 bant {k}" for k in range(4) if nb[k] == 0]))
            continue
        u = np.array([(h.loc[:'2021'].b == k).mean() for k in range(4)])
        D_.append(100 * r[2])
    D_ = np.array(D_)
    print(f"   2022 çıkarıldı={cikar}: geçerli {len(D_)}, pozitif {(D_ > 0).sum()}, aralık {D_.min():+.5f} … {D_.max():+.5f}, medyan {np.median(D_):+.5f}; eksik: {eksik}")


def tahmin(yil):
    te = B[B.index.year == yil]; tr = B[B.bit < te.index[0]]; assert tr.bit.max() < te.index[0]
    k = np.array([tr.y[tr.b == i].sum() for i in range(4)]); n = np.array([(tr.b == i).sum() for i in range(4)])
    return pd.Series(((k + 1) / (n + 2))[te.b.to_numpy()], te.index)


Z["pbin"] = pd.concat([tahmin(y) for y in range(2019, 2026)])
Bb = B.copy(); m = Bb.bit >= Bb.loc["2022"].index[0]; Bb.loc[m, "y"] = 1 - Bb.loc[m, "y"]
B_, B = B, Bb; t22 = tahmin(2022); B = B_; assert t22.equals(Z.pbin.loc["2022"])


def puan(p, y):
    e = p - y; return np.mean(e ** 2), sum(abs(e[np.floor(10 * p) == j].sum()) for j in range(10)) / len(y)


def hesap(p):
    S = []
    for j in range(20):
        bj = Z.iloc[j:]; n = len(bj) - 2; w = kural_agirlik(p[j:][:n] >= 0.2)[0]
        nav, emir, uc = defter2(spy.loc[bj.index].to_numpy()[1:], w); r = nav[1:] / nav[:-1] - 1
        S.append([nav[-1], 100 * (nav / np.maximum.accumulate(nav) - 1).min(), np.sqrt(252) * r.mean() / r.std(ddof=1), emir])
    return np.median(np.array(S), 0)


print("Bant adayı ve karşılaştırma (Brier / ECE10: 2019-21, 2022-25, 2019-25; hesap: son $, DD, Sharpe0, emir):")
P = {"vix": Pt[("L", "vix")].loc[Z.index].to_numpy(), "rv": Pt[("L", "rv")].loc[Z.index].to_numpy(), "bant": Z.pbin.to_numpy()}
Sc = {}
for k, p in P.items():
    Sc[k] = [puan(p[s], Z.y.to_numpy()[s]) for s in (slice(0, len(a)), slice(len(a), None), slice(None))]
    h = hesap(p)
    print(f"   {k}: " + "; ".join(f"{x[0]:.6f}/{x[1]:.6f}" for x in Sc[k]) + f" | {h[0]:.3f} $, DD {h[1]:.2f}, Sharpe0 {h[2]:.4f}, emir {h[3]:.0f}")
h = hesap(np.zeros(len(Z))); print(f"   al-tut: {h[0]:.3f} $, DD {h[1]:.2f}")
print(f"   bant adayı ölçütü (iki kesitte Brier ve ECE10, VIX ve RV'den düşük): "
      f"{all(Sc['bant'][s][i] < Sc[t][s][i] for s in (0, 1) for i in (0, 1) for t in ('vix', 'rv'))}")
print("   2022 tahmininde görülen bant oranları (eğitim 2008-05 … 2021; 2022de VIX<15 günü yok): " + str(np.round(100 * np.sort(np.unique(t22.to_numpy())), 3).tolist()))
