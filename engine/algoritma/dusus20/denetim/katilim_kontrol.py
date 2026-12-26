"""#21 denetimi · üçüncü taraf risk21q (sektör katılımı ile kesme iptali) bağımsız tekrarı.
python3 -I katilim_kontrol.py yahoo.csv
Katılım = 9 sektör ETF'sinden kapanışı 5 seans önceki kapanışın üstünde olanların sayısı (döngüyle; ilk 5 satır ve eksik veri NaN).
Kurallar (20 seans blok, karar günü kapanışında, işlem ertesi kapanış):
  sıra   : p_vix ≥ önceki 252 tahminin %80'i → %50
  katılım: sıra, ama SPY 20 seans düşüşteyse ve katılım ≥ 5 ise kesme yok
  fiyat  : sıra, ama SPY 20 seans düşüşteyse ve SPY 5 seans getirisi > 0 ise kesme yok
Kaydırma: uygun bloklarda (düşüş ve sıra bayrağı) katılım iptal deseni döndürülür; aynı yarım süre, farklı zaman.
Tahmin: uygulanabilir etiket min(t+2…t+21) ≤ 0,95·kapanış t+1; yıllık lojistik, eğitim yalnız t+21 < sınama yılı.
"""
import os, sys, runpy, contextlib, io
import numpy as np, pandas as pd
from decimal import Decimal as D, ROUND_DOWN, ROUND_HALF_EVEN
from sklearn.linear_model import LogisticRegression
sys.argv = [sys.argv[0], sys.argv[1]]
with contextlib.redirect_stdout(io.StringIO()):
    G = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "dagilim_kontrol.py"))
P, d, F, SEK = G["P"], G["d"], G["F"], G["SEK"]
spy = d.SPY; g = d.index; n_all = len(g)


def katilim(sek, k=5):
    a = sek.to_numpy(float); o = np.full(len(a), np.nan)
    for t in range(k, len(a)):
        if np.isfinite(a[t]).all() and np.isfinite(a[t - k]).all():
            o[t] = float((a[t] > a[t - k]).sum())
    return pd.Series(o, index=sek.index)


def gecmis(fiyat, k):
    a = fiyat.to_numpy(float); o = np.full(len(a), np.nan)
    for t in range(k, len(a)):
        o[t] = a[t] - a[t - k]
    return pd.Series(o, index=fiyat.index)


kat = katilim(d[SEK])
_b = d[SEK].copy(); _b.iloc[-100:] *= 1.7
if not kat.iloc[:-100].equals(katilim(_b).iloc[:-100]):
    raise RuntimeError("katılım geleceğe bakıyor")
d20, d5 = gecmis(spy, 20), gecmis(spy, 5)

# --- tahmin: VIX ve VIX + katılım, uygulanabilir etiket
c = spy.to_numpy(); ye = np.full(n_all, np.nan); bit = np.full(n_all, np.datetime64("NaT", "ns"))
for t in range(n_all - 21):
    ye[t] = float(c[t + 2:t + 22].min() <= 0.95 * c[t + 1]); bit[t] = g[t + 21]
X = pd.DataFrame({"vix": F.vix, "five": kat.reindex(F.index) / 9, "y": pd.Series(ye, g).reindex(F.index),
                  "bit": pd.Series(bit, g).reindex(F.index)})
if X.five.isna().any():
    raise RuntimeError("katılım eksik")
T = []
for yil in range(2013, 2026):
    te = X[X.index.year == yil]; tr = X[X.bit < te.index.min()].dropna()
    if te.y.isna().any() or tr.bit.max() >= te.index.min():
        raise RuntimeError("ayrım")
    o = pd.DataFrame(index=te.index)
    for ad, kol in (("vix", ["vix"]), ("five", ["vix", "five"])):
        a = tr[kol].to_numpy(); b = te[kol].to_numpy(); m, s = a.mean(0), a.std(0)
        o[ad] = LogisticRegression().fit((a - m) / s, tr.y).predict_proba((b - m) / s)[:, 1]
    T.append(o)
T = pd.concat(T).join(X.y).loc["2016":]
for ad in ("vix", "five"):
    e = T[ad] - T.y; ece = sum(abs(e[np.floor(10 * T[ad]) == b].sum()) for b in range(10)) / len(T)
    print(f"{ad}: Brier {(e ** 2).mean():.6f} ECE10 {ece:.6f}")
fark = ((T.five - T.y) ** 2 - (T.vix - T.y) ** 2).to_numpy(); L = len(fark); rng = np.random.default_rng(5)
bs = [np.concatenate([np.take(fark, range(s, s + 60), mode="wrap") for s in rng.integers(L, size=-(-L // 60))])[:L].mean() for _ in range(5000)]
print(f"Brier farkı (katılımlı − VIX) {fark.mean():+.6f}, dairesel 60 seans blok %95 aralık [{np.quantile(bs, .025):+.6f}, {np.quantile(bs, .975):+.6f}]")

# --- sıra bayrağı
pv = P.p_vix.to_numpy(); bay = np.zeros(len(pv), bool)
for i in range(252, len(pv)):
    bay[i] = pv[i] >= np.quantile(pv[i - 252:i], 0.8)
bay = pd.Series(bay, index=P.index)
Z = P.loc["2016":]
dus = d20.loc[Z.index] < 0; kat_iptal = dus & (kat.loc[Z.index] >= 5); fiy_iptal = dus & (d5.loc[Z.index] > 0)
if d20.loc[Z.index].isna().any() or d5.loc[Z.index].isna().any() or kat.loc[Z.index].isna().any():
    raise RuntimeError("eksik")
u = (dus & bay.loc[Z.index]).iloc[:-2]
print(f"günlük uygun (düşüş ve sıra bayrağı) {u.sum()}; iki iptal kuralı aynı karar {(kat_iptal[u[u].index] == fiy_iptal[u[u].index]).sum()}; "
      f"katılım iptal {kat_iptal[u[u].index].sum()}, fiyat iptal {fiy_iptal[u[u].index].sum()}, ikisi birden {(kat_iptal & fiy_iptal)[u[u].index].sum()}")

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


def ozet(v):
    return np.array([v[-1], 100 * (v / np.maximum.accumulate(v) - 1).min()])


R = []
for j in range(20):
    Zj = Z.iloc[j:]; fiyat = spy.loc[Zj.index].to_numpy()[1:]; n = len(fiyat) - 1
    karar = Zj.index[:n:20]; nb = -(-n // 20)
    b_ = bay.loc[karar].to_numpy(); ki = kat_iptal.loc[karar].to_numpy(); fi = fiy_iptal.loc[karar].to_numpy()
    kes = {"sıra": b_, "katılım": b_ & ~ki, "fiyat": b_ & ~fi}
    sonuc = {k: ozet(defter(fiyat, np.repeat(np.where(v, .5, 1.), 20)[:n])) for k, v in kes.items()}
    ix = [i for i in range(n // 20) if b_[i] and dus.loc[karar[i]]]       # risk21q ile aynı: yalnız tam bloklar
    taban = kes["katılım"].copy(); rot = []
    for k in range(1, len(ix)):
        alt = taban.copy(); alt[ix] = np.roll(taban[ix], k)
        w = np.repeat(np.where(alt, .5, 1.), 20)[:n]
        if w.sum() != np.repeat(np.where(taban, .5, 1.), 20)[:n].sum():
            raise RuntimeError("süre eşleşmedi")
        rot.append(ozet(defter(fiyat, w)))
    sonuc["kaydırma"] = np.median(rot, axis=0); sonuc["uygun"] = len(ix)
    R.append(sonuc)
k_ = np.array([r["katılım"] for r in R])
for ad in ("sıra", "fiyat", "kaydırma"):
    m = np.array([r[ad] for r in R]); df = k_ - m; iyi = df > [.005, 1e-6]
    print(f"katılım vs {ad}: son {iyi[:, 0].sum()}/20, düşüş {iyi[:, 1].sum()}/20, birlikte {iyi.all(1).sum()}/20; medyan fark {np.median(df[:, 0]):+.2f} $ "
          f"{np.median(df[:, 1]):+.4f} puan; düşüşte >1 puan ve yüksek son {((df[:, 1] > 1) & iyi[:, 0]).sum()}/20; aynı son {(abs(df[:, 0]) < .005).sum()}/20")
print("medyan son/düşüş: katılım", np.median(k_, 0).round(3), "sıra", np.median([r["sıra"] for r in R], 0).round(3),
      "kaydırma", np.median([r["kaydırma"] for r in R], 0).round(3), "; uygun blok", [r["uygun"] for r in R])
dd = k_[:, 1] - np.array([r["sıra"][1] for r in R])
print("katılım − sıra düşüş farkı (puan) dağılımı:", " ".join(f"{v:+.2f}" for v in np.sort(dd)), "; >0,1 puan iyi", (dd > .1).sum(), "/20, <−0,1 puan kötü", (dd < -.1).sum(), "/20")
f_ = np.array([r["fiyat"] for r in R]); df = k_ - f_
print(f"katılım − fiyat: son yüksek {(df[:, 0] > .005).sum()}, düşük {(df[:, 0] < -.005).sum()}, eşit {(abs(df[:, 0]) <= .005).sum()}; "
      f"son farkı {df[:, 0].min():+.2f}…{df[:, 0].max():+.2f} $; düşüş farkı {df[:, 1].min():+.2f}…{df[:, 1].max():+.2f} puan")
