"""#21 denetimi · üçüncü taraf risk21s (faiz etkisi çıkarılmış HYG−LQD kredi vekili) bağımsız tekrarı.
python3 -I kredi_kontrol.py yahoo.csv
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
X = pd.DataFrame({"vix": F.vix, "credit": np.log(d.HYG / d.IEF).diff(20).reindex(F.index), "raw": ham.reindex(F.index), "adj": pd.Series(V, g).reindex(F.index),
                  "y": pd.Series(ye, g).reindex(F.index), "bit": pd.Series(bit, g).reindex(F.index)})
X = X[X[["raw", "adj"]].notna().all(axis=1)]
print("veri ilk günleri", ilk, "; vekil ilk gün", g[np.flatnonzero(np.isfinite(V))[0]].date(), "; ortak örneklem ilk gün", X.index[0].date())
T = []
for yil in range(2013, 2026):
    te = X[X.index.year == yil]; tr = X[X.bit < te.index.min()].dropna()
    if te.y.isna().any() or tr.bit.max() >= te.index.min():
        raise RuntimeError("ayrım")
    o = pd.DataFrame(index=te.index)
    for ad, kol in (("vix", ["vix"]), ("credit", ["vix", "credit"]), ("raw", ["vix", "raw"]), ("adj", ["vix", "adj"])):
        a = tr[kol].to_numpy(); b = te[kol].to_numpy(); m, s = a.mean(0), a.std(0)
        o[ad] = LogisticRegression().fit((a - m) / s, tr.y).predict_proba((b - m) / s)[:, 1]
    T.append(o)
T = pd.concat(T).join(X.y)
Z = T.loc["2016":]
for ad in ("vix", "credit", "raw", "adj"):
    e = Z[ad] - Z.y; ece = sum(abs(e[np.floor(10 * Z[ad]) == k].sum()) for k in range(10)) / len(Z)
    print(f"{ad}: Brier {(e ** 2).mean():.6f} ECE10 {ece:.6f}")
L = len(Z); rng = np.random.default_rng(9); bas = rng.integers(L, size=(5000, -(-L // 60)))
ix = (bas[:, :, None] + np.arange(60)).reshape(5000, -1)[:, :L] % L
for ref in ("vix", "credit", "raw"):
    fk = ((Z.adj - Z.y) ** 2 - (Z[ref] - Z.y) ** 2).to_numpy(); bs = fk[ix].mean(1)
    print(f"Brier farkı (vekil − {ref}) {fk.mean():+.6f}, dairesel 60 seans Bonferroni (4) [{np.quantile(bs, .025/4):+.6f}, {np.quantile(bs, 1-.025/4):+.6f}]")


def bayrak(p):
    v = p.to_numpy(); o = np.zeros(len(v), bool)
    for i in range(252, len(v)):
        o[i] = v[i] >= np.quantile(v[i - 252:i], 0.8)
    return pd.Series(o, index=p.index)


B = {"eski": bayrak(P.p_vix), "vix": bayrak(T.vix), "adj": bayrak(T.adj)}
gun = P.loc["2016":].index[:-2]
for ref in ("vix", "eski"):
    fark = B["adj"].loc[gun] != B[ref].loc[gun]
    print(f"vekil bayrağı vs {ref} VIX bayrağı: {fark.sum()} / {len(gun)} gün farklı; tarihler {[str(t.date()) for t in gun[fark.to_numpy()]]}")

K = lambda v: v.quantize(D("0.01"), rounding=ROUND_HALF_EVEN)


def defter(fiyat, w, sabit=D("1.50"), oran=D("0.001")):
    nakit, q = D(500), D(0); nav = [500.]; eski = None
    for i in range(len(fiyat)):
        f = D(repr(float(fiyat[i]))); hedef = D(repr(float(w[i]))) if i < len(w) else D(0)
        if hedef != eski:
            fk = hedef * (nakit + q * f - sabit) - q * f; sg = 1 if fk > 0 else -1
            adet = (abs(fk) / (f * (1 + sg * oran * hedef))).quantize(D("0.000001"), rounding=ROUND_DOWN) * sg
            br = K(abs(adet) * f); nakit -= sg * br + K(sabit + oran * br); q += adet; eski = hedef
            if nakit < 0 or q < 0:
                raise RuntimeError("eksi bakiye")
        nav.append(float(nakit + q * f))
    return np.array(nav)


S = []
for j in range(20):
    Zj = P.loc["2016":].iloc[j:]; fiyat = spy.loc[Zj.index].to_numpy()[1:]; n = len(fiyat) - 1; karar = Zj.index[:n:20]
    r = {}
    for k, b in B.items():
        v = defter(fiyat, np.repeat(np.where(b.loc[karar].to_numpy(), .5, 1.), 20)[:n]); r[k] = (v[-1], 100 * (v / np.maximum.accumulate(v) - 1).min())
    S.append(r)
for ref in ("eski", "vix"):
    df = np.array([[r["adj"][0] - r[ref][0], r["adj"][1] - r[ref][1]] for r in S]); iyi = df > [.005, 1e-6]
    print(f"vekil vs {ref} VIX (500 $): son {iyi[:, 0].sum()}/20, düşüş {iyi[:, 1].sum()}/20, birlikte {iyi.all(1).sum()}/20; aynı son {(abs(df[:, 0]) < .005).sum()}/20")
print("medyan son/düşüş:", {k: tuple(np.round(np.median([r[k] for r in S], 0), 3)) for k in B})
