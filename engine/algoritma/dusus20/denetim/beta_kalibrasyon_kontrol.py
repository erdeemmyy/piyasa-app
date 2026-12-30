"""#21 risk21be bağımsız tekrarı: yıllık, ayıklanmış (purged) beta kalibrasyonu (Kull ve ark. 2017; negatif olmayan iki log eğimi, L2).
Ham olasılıklar: ilk_alarm.py'deki Pt[("L", k)] (ön kayıtlı uygulamamız; 5 model). Kalibrasyon havuzu yalnız 2016+ sınama günleri
(üçüncü tarafla aynı tohum: 2016-18). Her yıl Y için eğitim = bit (t+21. seans tarihi) < Y'nin ilk seansı olan 2016+ günler.
Platt (logit): [1, logit p] üzerinde, yalnız eğim cezalı (0,5·w²) lojistik; beta: [1, ln p, −ln(1−p)], iki eğim ≥ 0, eğimler cezalı.
İkisi de kendi Newton çözücümüzle (beta'da etkin küme: eksi eğim 0'a sabitlenip yeniden çözülür; KKT koşulu denetlenir). sklearn/scipy optimize yok.
Puan: Brier ve ECE10 (= Σ_j |Σ_{⌊10p⌋=j} (p−y)| / n). Kesitler 2019-21, 2022-25, 2019-25.
Hesap: p ≥ 0,20 → 20 seans yarım (kural_agirlik, günlük tarama), 500 $, 1,50 $ + %0,1, ilk_alarm.defter2; 20 başlangıç, medyan.
Ek doğrulamalar: (1) ayıklama: test başlangıcından sonra biten etiketler rastgele bozulunca kalibrasyon değişmiyor;
(2) bir gün erken kesim (bit ≤ başlangıç) sızıntı ekler mi; (3) yıl yıl gerçekleşen oran ve ortalama tahmin (dönemsel sapma).
Çalıştır: python3 -I beta_kalibrasyon_kontrol.py yahoo.csv > ../sonuc/beta_kalibrasyon.txt"""
import os, io, sys, runpy, contextlib
import numpy as np, pandas as pd

BURA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURA)
from ilk_alarm_kural import kural_agirlik


def newton(X, y, ceza, sabit0=(), it=100):
    """Ceza vektörlü lojistik (ceza[i]·w_i²/2), sabit0'daki sütunlar 0'da sabit. Kendi Newton adımı + adım yarılama."""
    serbest = [i for i in range(X.shape[1]) if i not in sabit0]; Xs = X[:, serbest]; c = ceza[serbest]
    w = np.zeros(len(serbest))
    if 1 in serbest: w[serbest.index(1)] = 1.0

    def kayip(w):
        a = Xs @ w; return np.sum(np.logaddexp(0, a) - y * a) + 0.5 * np.sum(c * w * w)
    for _ in range(it):
        a = Xs @ w; p = 1 / (1 + np.exp(-a)); g = Xs.T @ (p - y) + c * w
        H = Xs.T @ (Xs * (p * (1 - p))[:, None]) + np.diag(c); d = np.linalg.solve(H, g); s = 1.0; k0 = kayip(w)
        while kayip(w - s * d) > k0 + 1e-12 and s > 1e-10: s /= 2
        w = w - s * d
        if np.max(np.abs(g)) < 1e-9: break
    tam = np.zeros(X.shape[1]); tam[serbest] = w
    return tam


def tasarim_beta(p): return np.column_stack([np.ones(len(p)), np.log(p), -np.log1p(-p)])
def tasarim_logit(p): return np.column_stack([np.ones(len(p)), np.log(p) - np.log1p(-p)])


def beta_uydur(p, y):
    X = tasarim_beta(p); ceza = np.array([0.0, 1.0, 1.0])
    for sabit in ((), (1,), (2,), (1, 2)):
        w = newton(X, y, ceza, sabit)
        if np.all(w[1:] >= 0):
            g = X.T @ (1 / (1 + np.exp(-X @ w)) - y) + ceza * w          # KKT: serbestte ~0, sabit 0'da ≥ 0
            if all(abs(g[i]) < 1e-6 for i in range(3) if i not in sabit) and all(g[i] >= -1e-6 for i in sabit):
                return w
    raise RuntimeError("beta")


def logit_uydur(p, y): return newton(tasarim_logit(p), y, np.array([0.0, 1.0]))
sig = lambda a: 1 / (1 + np.exp(-a))


def kalibre(Z, k, yil, kesim="kati"):
    te = Z[Z.index.year == yil]; bas = te.index[0]
    tr = Z[Z.bit < bas] if kesim == "kati" else Z[Z.bit <= bas]
    if kesim == "kati": assert tr.bit.max() < bas and len(tr) > 600
    p, y, q = tr[k].to_numpy(), tr.y.to_numpy(), te[k].to_numpy()
    wl, wb = logit_uydur(p, y), beta_uydur(p, y)
    b = sig(tasarim_beta(q) @ wb); assert np.all(np.diff(b[np.argsort(q)]) >= -1e-12)
    return pd.DataFrame({"ham": q, "logit": sig(tasarim_logit(q) @ wl), "beta": b}, te.index), len(tr), wb


def puan(p, y):
    e = p - y; return np.mean(e ** 2), sum(abs(e[np.floor(10 * p) == j].sum()) for j in range(10)) / len(y)


with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    M = runpy.run_path(os.path.join(BURA, "ilk_alarm.py"), run_name="ilk_alarm")
Pt, X, OZ, spy, defter2 = M["Pt"], M["X"], M["OZ"], M["spy"], M["defter2"]
Z = pd.DataFrame({k: Pt[("L", k)] for k in OZ}).loc["2016":"2025"]
Z["y"] = X.y.loc[Z.index]; Z["bit"] = X.bit.loc[Z.index]; Z["fiyat"] = spy.loc[Z.index]
assert len(Z) == 2514 and Z.y.sum() == 374
YIL = range(2019, 2026); K1, K2 = slice("2019", "2021"), slice("2022", "2025")


def hesap(Zs, p):
    S = []
    for j in range(20):
        b = Zs.iloc[j:]; n = len(b) - 2; w = kural_agirlik(p[j:][:n] >= 0.2)[0]
        nav, emir, uc = defter2(b.fiyat.to_numpy()[1:], w); r = nav[1:] / nav[:-1] - 1
        S.append([nav[-1], 100 * (nav / np.maximum.accumulate(nav) - 1).min(), np.sqrt(252) * r.mean() / r.std(ddof=1), emir, uc])
    return np.median(np.array(S), 0)


O = Z.loc["2019":].copy(); rng = np.random.default_rng(20261230)
print(f"sınama 2019-25: {len(O)} gün, pozitif {int(O.y.sum())}; kalibrasyon havuzu 2016+ (eğitim satırı 2019: "
      f"{int((Z.bit < O.index[0]).sum())}, 2025: {int((Z.bit < Z.loc['2025'].index[0]).sum())})")
h = hesap(O, np.zeros(len(O)))
print(f"al-tut: son {h[0]:.2f} $, DD {h[1]:.2f}, Sharpe0 {h[2]:.4f}, emir {h[3]:.0f}, ücret {h[4]:.3f}\n")
SON = {}
for k in OZ:
    parca = [kalibre(Z, k, y) for y in YIL]; C = pd.concat([a[0] for a in parca])
    # (1) ayıklama: test başlangıcı sonrası biten etiketler bozulunca sonuç aynı
    for y in (2019, 2022, 2025):
        Zb = Z.copy(); m = Zb.bit >= Zb.loc[str(y)].index[0]; Zb.loc[m, "y"] = rng.integers(0, 2, m.sum())
        assert np.array_equal(kalibre(Zb, k, y)[0].to_numpy(), parca[y - 2019][0].to_numpy())
    # (2) bir gün gevşek kesim: kaç satır sızar
    siz = [kalibre(Z, k, y, "gevsek")[1] - parca[y - 2019][1] for y in YIL]
    T = {ad: [puan(C.loc[s, a].to_numpy(), O.loc[s, "y"].to_numpy()) for a in ("ham", "logit", "beta")] for ad, s in (("19-21", K1), ("22-25", K2), ("19-25", slice(None)))}
    SON[k] = T
    print(f"## {k}  (gevşek kesimde ek satır/yıl: {siz}; ayıklama bozma testi 3/3 aynı)")
    for ad in T:
        print(f"   {ad} Brier ham/logit/beta {T[ad][0][0]:.6f}/{T[ad][1][0]:.6f}/{T[ad][2][0]:.6f}  ECE10 {T[ad][0][1]:.6f}/{T[ad][1][1]:.6f}/{T[ad][2][1]:.6f}")
    if k == "vix":
        print("   yıl: gerçekleşen / ort. ham / logit / beta ; beta eğimleri (ln p, −ln(1−p))")
        for y in YIL:
            c = C.loc[str(y)]; print(f"     {y}: {O.loc[str(y), 'y'].mean():.4f} / {c.ham.mean():.4f} / {c.logit.mean():.4f} / {c.beta.mean():.4f} ; {parca[y - 2019][2][1]:.3f}, {parca[y - 2019][2][2]:.3f}")
        for ad, s in (("19-21", K1), ("22-25", K2), ("19-25", slice(None))):
            c = C.loc[s]; print(f"     {ad}: {O.loc[s, 'y'].mean():.6f} / {c.ham.mean():.6f} / {c.logit.mean():.6f} / {c.beta.mean():.6f}")
    for a in ("ham", "logit", "beta"):
        hh = hesap(O, C[a].to_numpy()); print(f"   p≥0,20 {a}: son {hh[0]:.2f} $, DD {hh[1]:.2f}, Sharpe0 {hh[2]:.4f}, emir {hh[3]:.0f}, ücret {hh[4]:.3f}")
    print()
print("ölçüt (beta, iki kesitte Brier ve ECE10 hem ham hem logit'ten düşük; ek değişkenlerde ayrıca beta VIX ve beta RV'den düşük):")
for k in OZ:
    T = SON[k]; kendi = all(T[s][2][i] < T[s][j][i] for s in ("19-21", "22-25") for j in (0, 1) for i in (0, 1))
    iki = all(T[s][2][i] < SON[t][s][2][i] for s in ("19-21", "22-25") for t in ("vix", "rv") for i in (0, 1)) if k not in ("vix", "rv") else None
    print(f"   {k}: kendi {kendi}, VIX ve RV betasını geçer {iki}")
print("Brier ham → beta yön: " + "; ".join(f"{k} 19-21 {SON[k]['19-21'][2][0] - SON[k]['19-21'][0][0]:+.6f}, 22-25 {SON[k]['22-25'][2][0] - SON[k]['22-25'][0][0]:+.6f}" for k in OZ))
