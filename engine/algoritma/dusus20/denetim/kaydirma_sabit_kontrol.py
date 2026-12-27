"""#21 denetimi · üçüncü taraf risk21v (uzun modelin eğimleri, kısa eğitimin olay sıklığına sabit kaydırma) bağımsız tekrarı.
python3 -I kaydirma_sabit_kontrol.py yahoo.csv
C modeli: L (2008-05'ten) lojistiğin logit'i z; sabit δ, kısa eğitim (ilk 252 gün hariç) üzerinde ortalama σ(z+δ) = kısa olay sıklığı
olacak şekilde ikiye bölmeyle bulunur. Yıl içi sıralama değişmez; bayrak farkları yalnız 252 günlük eşik penceresi yıl sınırını
aştığında (geçen yılın modelinin arşivlenmiş tahminleri) doğabilir. Bunu ayırmak için ikinci eşik: geçmiş 252 gün o yılın modeliyle
yeniden puanlanır.
Örneklem 2008-05-08'den (risk21t ile aynı ortak başlangıç); uzun (L) eğitim bu tarihten, kısa (S) ilk 252 gün atlanarak.
Grup çıkarımı: uzun eğitimin ilk 7 adet 252 günlük grubu tek tek çıkarılır; olasılık değişimi (ortalama mutlak, puan).
Pencere ortalaması: tam eğitim + son 756, 1008, … gün (tam eğitimden kısa olanlar) tahminlerinin eşit ortalaması.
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

K = lambda v: v.quantize(D("0.01"), rounding=ROUND_HALF_EVEN)
c = spy.to_numpy(); ye = np.full(N, np.nan); bit = np.full(N, np.datetime64("NaT", "ns"))
for t in range(N - 21):
    ye[t] = float(c[t + 2:t + 22].min() <= 0.95 * c[t + 1]); bit[t] = g[t + 21]
sek = d["XLK XLF XLE XLV XLI XLY XLP XLU XLB".split()]; o50 = sek / sek.rolling(50).mean()
X = pd.DataFrame({"vix": F.vix, "rv": F.rv, "term": np.log(d["^VIX"] / d["^VIX3M"]).reindex(F.index),
                  "credit": np.log(d.HYG / d.IEF).diff(20).reindex(F.index),
                  "breadth": (o50 > 1).mean(axis=1).where(o50.notna().all(axis=1)).reindex(F.index),
                  "y": pd.Series(ye, g).reindex(F.index), "bit": pd.Series(bit, g).reindex(F.index)}).loc["2008-05-08":]
if X.index[252] != pd.Timestamp("2009-05-08") or X[["vix", "rv", "term", "credit", "breadth"]].isna().any().any():
    raise RuntimeError("örneklem")
OZ = ["vix", "rv", "term", "credit", "breadth"]
kol = lambda k: [k] if k in ("vix", "rv") else ["vix", k]


def tahmin(tr, te, k):
    a = tr[kol(k)].to_numpy(); b = te[kol(k)].to_numpy(); m, s = a.mean(0), a.std(0)
    return LogisticRegression().fit((a - m) / s, tr.y.to_numpy()).predict_proba((b - m) / s)[:, 1]



def fit(tr, k):
    a = tr[kol(k)].to_numpy(); m, sd = a.mean(0), a.std(0)
    M = LogisticRegression().fit((a - m) / sd, tr.y.to_numpy())
    return lambda df: M.decision_function((df[kol(k)].to_numpy() - m) / sd)


sig = lambda z: 1 / (1 + np.exp(-z))


def kaydirma(z, hedef):
    lo, hi = -50.0, 50.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if sig(z + mid).mean() < hedef: lo = mid
        else: hi = mid
    return (lo + hi) / 2


Pt = {}; Pr = {}; dlt = {}
for yil in range(2013, 2026):
    te = X[X.index.year == yil]; tr = X[X.bit < te.index.min()]; ks = tr.iloc[252:]
    if tr.y.isna().any() or tr.bit.max() >= te.index.min() or te.y.isna().any():
        raise RuntimeError("ayrım")
    gecmis = X[X.index < te.index.min()].iloc[-252:]          # eşik penceresi: bu yılın modeliyle yeniden puanlama
    for k in OZ:
        fL = fit(tr, k); fS = fit(ks, k); dd = kaydirma(fL(ks), ks.y.mean()); dlt[(yil, k)] = dd
        if abs(sig(fL(ks) + dd).mean() - ks.y.mean()) > 1e-10:
            raise RuntimeError("kaydırma")
        zt = fL(te)
        for ad, v in (("L", sig(zt)), ("C", sig(zt + dd)), ("S", sig(fS(te)))):
            Pt.setdefault((ad, k), []).append(pd.Series(v, te.index))
        for ad, off in (("L", 0.0), ("C", dd)):
            Pr.setdefault((ad, k), []).append((te.index, sig(zt + off), sig(fL(gecmis) + off)))
Pt = {a: pd.concat(v) for a, v in Pt.items()}
y = X.y.loc["2016":"2025"]
if len(y) != 2514 or y.sum() != 374:
    raise RuntimeError("sınama günleri")


def puan(p):
    p = p.loc[y.index]; e = p - y
    return (e ** 2).mean(), sum(abs(e[np.floor(10 * p) == j].sum()) for j in range(10)) / len(y), e.mean()


for k in OZ:
    r = {a: puan(Pt[(a, k)]) for a in ("L", "S", "C")}
    mad = [100 * (Pt[(a, k)] - Pt[("S", k)]).loc[y.index].abs().mean() for a in ("L", "C")]
    print(f"{k}: " + " | ".join(f"{a} {r[a][0]:.6f}/{r[a][1]:.6f}/{r[a][2]:+.4f}" for a in r) + f" | S'ye uzaklık {mad[0]:.3f} → {mad[1]:.3f} puan; "
          f"δ 2016-25 {min(dlt[(t, k)] for t in range(2016, 2026)):+.3f}…{max(dlt[(t, k)] for t in range(2016, 2026)):+.3f}")


def bayrak(p):
    v = p.to_numpy(); o = np.zeros(len(v), bool)
    for i in range(252, len(v)):
        o[i] = v[i] >= np.quantile(v[i - 252:i], 0.8)
    return pd.Series(o, index=p.index)


def bayrak_yeniden(liste):
    """Eşik: geçmiş 252 günün o yılın modeliyle yeniden puanlanmış olasılıkları + yıl içi günler (aynı model)."""
    out = []
    for idx, pt, pg in liste:
        tum = np.r_[pg, pt]
        out.append(pd.Series([pt[i] >= np.quantile(tum[i:i + 252], 0.8) for i in range(len(pt))], idx))
    return pd.concat(out)


Bf = {(a, k): bayrak(Pt[(a, k)]) for a in ("L", "S", "C") for k in ("vix", "rv")}
Bf["eski"] = bayrak(P.p_vix)
for k in ("vix", "rv"):
    Bf[("Lyeni", k)] = bayrak_yeniden(Pr[("L", k)])
gun = y.index
for k in ("vix", "rv"):
    f = Bf[("C", k)].loc[gun] != Bf[("L", k)].loc[gun]
    yL = bayrak_yeniden(Pr[("L", k)]).loc[gun]; yC = bayrak_yeniden(Pr[("C", k)]).loc[gun]
    ay = [t.month for t in gun[f.to_numpy()]]
    print(f"{k}: C vs L arşiv eşikli bayrak farkı {f.sum()} gün {[str(t.date()) for t in gun[f.to_numpy()]]}; "
          f"yeniden puanlanmış eşikle fark {(yL != yC).sum()} gün; arşiv − yeniden (L) fark {(Bf[('L', k)].loc[gun] != yL).sum()} gün")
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





SN = []
for j in range(20):
    Zj = P.loc["2016":].iloc[j:]; fiyat = spy.loc[Zj.index].to_numpy()[1:]; n = len(fiyat) - 1; karar = Zj.index[:n:20]; r = {}
    for k, b in Bf.items():
        v = defter(fiyat, np.repeat(np.where(b.loc[karar].to_numpy(), .5, 1.), 20)[:n]); r[k] = (v[-1], 100 * (v / np.maximum.accumulate(v) - 1).min())
    SN.append(r)
for k in ("vix", "rv"):
    for ref in (("L", k), ("S", k), "eski"):
        df = np.array([[r[("C", k)][0] - r[ref][0], r[("C", k)][1] - r[ref][1]] for r in SN]); iyi = df > [.005, 1e-6]
        print(f"C {k} vs {ref}: son {iyi[:, 0].sum()}/20, düşüş {iyi[:, 1].sum()}/20, birlikte {iyi.all(1).sum()}/20; aynı son {(abs(df[:, 0]) < .005).sum()}/20")
for k in ("vix", "rv"):
    df = np.array([[r[("Lyeni", k)][0] - r[("L", k)][0], r[("Lyeni", k)][1] - r[("L", k)][1]] for r in SN])
    print(f"yıl geçişi etkisi {k} (yeniden puanlanmış − arşiv eşik, L): son farkı {df[:, 0].min():+.2f}…{df[:, 0].max():+.2f} $, medyan {np.median(df[:, 0]):+.2f}; "
          f"düşüş farkı {df[:, 1].min():+.2f}…{df[:, 1].max():+.2f} puan; aynı son {(abs(df[:, 0]) < .005).sum()}/20")
print("medyan son/düşüş:", {str(k): tuple(np.round(np.median([r[k] for r in SN], 0), 3)) for k in Bf})
