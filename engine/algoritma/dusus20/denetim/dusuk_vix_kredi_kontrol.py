"""#21 denetimi · üçüncü taraf risk21t (düşük VIX + zayıf kredi bayrağı, eğitim geçmişi duyarlılığı) bağımsız tekrarı.
python3 -I dusuk_vix_kredi_kontrol.py yahoo.csv
Bayrak: VIX_t < önceki 252 ortak günün VIX medyanı VE vekil_t ≤ önceki 252 ortak günün vekil %10'u (döngüyle).
Alarm: bayrağın ilk günü, sonra 20 seans beklenir. İsabet: uygulanabilir etiket (t+2…t+21 ≤ 0,95·t+1).
Kredi vekili: u_t = log(HYG/LQD) günlük farkı. t günü için u = c + b1·r_IEF + b2·r_TLT regresyonu yalnız t−271…t−20 (252 gün)
ile QR ayrıştırmasıyla kurulur; vekil = t−19…t (20 gün) artıklarının toplamı. Pencereler örtüşmez (sızıntı denetimi aşağıda).
Ortak örneklem: dagilim_kontrol özellikleri + ham (u'nun 20 gün toplamı) + vekil dolu olan günler.
Tahmin: uygulanabilir etiket, yıllık lojistik, eğitim t+21 < sınama yılı. Sıra bayrağı: p ≥ önceki 252 tahminin %80'i.
"""
import os, sys, runpy, contextlib, io
import numpy as np, pandas as pd
from decimal import Decimal as D, ROUND_DOWN, ROUND_HALF_EVEN
from sklearn.linear_model import LogisticRegression
sys.argv = [sys.argv[0], sys.argv[1]]
with contextlib.redirect_stdout(io.StringIO()):
    G = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "dagilim_kontrol.py"))
P, d, F = G["P"], G["d"], G["F"]
spy = d.SPY; g = d.index; N = len(g)
lg = lambda k: np.r_[np.nan, np.diff(np.log(d[k].to_numpy(float)))]
u = lg("HYG") - lg("LQD"); R = np.c_[lg("IEF"), lg("TLT")]


def vekil(u, R, t):
    if t < 272:
        return np.nan
    a, b = t - 271, t - 19
    if not (np.isfinite(u[a:t + 1]).all() and np.isfinite(R[a:t + 1]).all()):
        return np.nan
    A = np.c_[np.ones(b - a), R[a:b]]
    Q, Rm = np.linalg.qr(A)
    if np.linalg.matrix_rank(A) != 3:
        raise RuntimeError("tekil")
    beta = np.linalg.solve(Rm, Q.T @ u[a:b])
    return float((u[b:t + 1] - np.c_[np.ones(20), R[b:t + 1]] @ beta).sum())


V = np.array([vekil(u, R, t) for t in range(N)])
for t in (2000, 3500, N - 40):      # sızıntı denetimi
    u2 = u.copy(); u2[t - 19:t + 1] += 0.01; u2[t + 1:] *= 5; R2 = R.copy(); R2[t + 1:] *= -3
    if abs(vekil(u2, R2, t) - V[t] - 0.2) > 1e-12:
        raise RuntimeError("regresyon penceresi artık günlerini ya da geleceği görüyor")
ham = pd.Series(u, g).rolling(20).sum()
ilk = {k: d[k].first_valid_index().date() for k in ("HYG", "LQD", "IEF", "TLT")}
c = spy.to_numpy(); ye = np.full(N, np.nan); bit = np.full(N, np.datetime64("NaT", "ns"))
for t in range(N - 21):
    ye[t] = float(c[t + 2:t + 22].min() <= 0.95 * c[t + 1]); bit[t] = g[t + 21]
X = pd.DataFrame({"vix": F.vix, "rv": F.rv, "raw": ham.reindex(F.index), "adj": pd.Series(V, g).reindex(F.index),
                  "y": pd.Series(ye, g).reindex(F.index), "bit": pd.Series(bit, g).reindex(F.index)})
X = X[X[["raw", "adj"]].notna().all(axis=1)]
print("veri ilk günleri", ilk, "; vekil ilk gün", g[np.flatnonzero(np.isfinite(V))[0]].date(), "; ortak örneklem ilk gün", X.index[0].date())

uz = X.copy()                                   # uzun geçmiş: 2008-05-08'den
vx, ad = X.vix.to_numpy(), X.adj.to_numpy(); n0 = len(X)
med = np.full(n0, np.nan); q10 = np.full(n0, np.nan)
for i in range(252, n0):
    med[i] = np.median(vx[i - 252:i]); q10[i] = np.quantile(ad[i - 252:i], 0.1)
X["dusuk"] = vx < med; X["bayrak"] = ((vx < med) & (ad <= q10)).astype(float)
X = X[np.isfinite(med) & np.isfinite(q10)]
print("bayraklı örneklem ilk gün", X.index[0].date())


def kur(X, modeller, yillar):
    T = []
    for yil in yillar:
        te = X[X.index.year == yil]; tr = X[X.bit < te.index.min()].dropna(subset=["y"])
        if te.y.isna().any() or tr.bit.max() >= te.index.min():
            raise RuntimeError("ayrım")
        o = pd.DataFrame(index=te.index)
        for ad, kol in modeller:
            a = tr[kol].to_numpy(); b = te[kol].to_numpy(); m, s = a.mean(0), a.std(0)
            o[ad] = LogisticRegression().fit((a - m) / s, tr.y).predict_proba((b - m) / s)[:, 1]
        T.append(o)
    return pd.concat(T).join(X[["y"]])


def puan(Z, ad):
    e = Z[ad] - Z.y
    return (e ** 2).mean(), sum(abs(e[np.floor(10 * Z[ad]) == k].sum()) for k in range(10)) / len(Z), e.mean()


MOD = (("vix", ["vix"]), ("rv", ["rv"]), ("adj", ["vix", "adj"]), ("flag", ["vix", "adj", "bayrak"]))
Z = kur(X, MOD, range(2013, 2026)).loc["2016":]
for ad, _ in MOD:
    print(f"{ad}: Brier/ECE10/sapma", np.round(puan(Z, ad), 6))
L = len(Z); rng = np.random.default_rng(11); bas = rng.integers(L, size=(5000, -(-L // 60)))
ix = (bas[:, :, None] + np.arange(60)).reshape(5000, -1)[:, :L] % L
for ref in ("vix", "rv", "adj"):
    fk = ((Z.flag - Z.y) ** 2 - (Z[ref] - Z.y) ** 2).to_numpy(); bs = fk[ix].mean(1)
    print(f"Brier farkı (bayraklı − {ref}) {fk.mean():+.6f}, Bonferroni (3) [{np.quantile(bs, .025/3):+.6f}, {np.quantile(bs, 1-.025/3):+.6f}]")
# alarm
bz = X.bayrak.loc[Z.index].to_numpy().astype(bool); al = []
for i in range(len(bz)):
    if bz[i] and (not al or i - al[-1] >= 20):
        al.append(i)
gunler = Z.index[al]; isabet = Z.y.iloc[al]
print(f"alarm {len(al)}, isabet {int(isabet.sum())} (ön koşul 20/5 → {'sağlandı' if len(al) >= 20 and isabet.sum() >= 5 else 'sağlanmadı'}):",
      [(str(t.date()), int(v)) for t, v in zip(gunler, isabet)])
du = X.dusuk.loc[Z.index].to_numpy()
for ad, m in (("tümü", np.ones(L, bool)), ("düşük VIX", du), ("bayraklı", bz), ("diğer düşük VIX", du & ~bz)):
    print(f"{ad}: {m.sum()} gün, {int(Z.y[m].sum())} olay, oran {Z.y[m].mean():.4f}")
# eğitim geçmişi: aynı sınama günleri, eğitim 2008-05-08 ya da 2009-05-08'den
U = kur(uz, (("vix", ["vix"]), ("rv", ["rv"])), range(2016, 2026)).reindex(Z.index)
for ad in ("vix", "rv"):
    print(f"{ad}: eğitim 2008-05 → Brier/ECE10/sapma {np.round(puan(U, ad), 6)} | 2009-05 → {np.round(puan(Z, ad), 6)}")
ilk_tr = uz[(uz.bit < pd.Timestamp("2016-01-01"))].dropna(subset=["y"])
fark = ilk_tr.loc[:"2009-05-07"]
print(f"yalnız uzun geçmişte olan günler: {len(fark)} gün ({fark.index[0].date()}–{fark.index[-1].date()}), olay oranı {fark.y.mean():.3f}, "
      f"ort. VIX {np.exp(fark.vix).mean():.1f}; 2009-05 sonrası 2015 sonuna kadar olay oranı {ilk_tr.loc['2009-05-08':].y.mean():.3f}")
for ad in ("vix", "rv"):
    yb = pd.DataFrame({"uzun": (U[ad] - U.y) ** 2, "kisa": (Z[ad] - Z.y) ** 2}).groupby(Z.index.year).mean()
    print(ad, "yıllara göre Brier (uzun − kısa):", " ".join(f"{y}:{v:+.4f}" for y, v in (yb.uzun - yb.kisa).items()))
