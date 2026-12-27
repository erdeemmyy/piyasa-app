"""#21 denetimi · üçüncü taraf risk21x (ilk %5 ihlalinden önce yakalanan olay; günlük ve 20 seanslık karar takvimi) bağımsız tekrarı.
python3 -I ihlal_takvim_kontrol.py yahoo.csv
Olay kümeleri alarm_olay_kontrol ile aynı (dip günleri, ≤G seans aynı olay; G = 20, 19, 10).
İlk ihlal: kümedeki her pozitif t için, t+2…t+21 arasında kapanışın 0,95·kapanış(t+1) altına ilk indiği gün; kümenin en erkeni.
Zamanında: alarm günü t ve işlem günü t+1 < kümenin ilk ihlal günü.
Takvim: başlangıç j için kararlar defterdeki gibi Z.iloc[j:] dizisinin her 20. günü (son iki gün hariç, n = len−2); karar günü bayrak
yanıyor ve zamanındaysa o olay yakalanmış sayılır (yarım pozisyonun sürmesi de karar).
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


A = {k: bayrak(Pt[("L", k)]) for k in OZ}; R = {k: bayrak_yeniden(Pr[("L", k)]) for k in OZ}
gun = y.index; yv = y.to_numpy().astype(int)
cl = spy.to_numpy(); pos = {t: i for i, t in enumerate(spy.index)}
dip = []
for t in gun[yv == 1]:
    i = pos[t]; dip.append((i + 2 + int(np.argmin(cl[i + 2:i + 22])), t))
dip.sort()
ihl = {}
for t in gun[yv == 1]:
    i = pos[t]; esik = 0.95 * cl[i + 1]
    j = next(j for j in range(i + 2, i + 22) if cl[j] <= esik)
    ihl[t] = j
    if j > i + 2 + int(np.argmin(cl[i + 2:i + 22])):
        raise RuntimeError("ihlal dipten sonra")


def olaylar(G):
    olay = {}; son = -99; no = -1
    for di, t in dip:
        if di - son > G: no += 1
        olay[t] = no; son = max(son, di)
    return pd.Series(olay).sort_index(), no + 1


Zg = P.loc["2016":]
takvim = []
for j in range(20):
    Zj = Zg.iloc[j:]; n = len(Zj) - 2
    takvim.append(set(Zj.index[:n:20]))
OZ5 = ("vix", "rv", "term", "credit", "breadth")
for G in (20, 19, 10):
    O, nO = olaylar(G)
    ilk = O.groupby(O).apply(lambda s: min(ihl[t] for t in s.index))
    print(f"\nG={G}: {nO} olay; ilk ihlalden önce en az bir pozitif gün olan olay {sum(any(pos[t] + 1 < ilk[O[t]] for t in O.index[O == e]) for e in range(nO))}/{nO}")
    for tg, B in (("A", A), ("R", R)):
        say = {}
        for k in OZ5:
            b = B[k].loc[O.index].to_numpy()
            zam = np.array([pos[t] + 1 < ilk[O[t]] for t in O.index])
            herhangi = len(set(O[b])); gunluk = len(set(O[b & zam]))
            say[k] = np.array([len(set(O[b & zam & np.array([t in takvim[j] for t in O.index])])) for j in range(20)])
            kaz = "-" if k in ("vix", "rv") else int(((say[k] > say["vix"]) & (say[k] > say["rv"])).sum())
            print(f"  {tg} {k:8s}: herhangi {herhangi}, zamanında günlük {gunluk}, takvimde min/medyan/maks {say[k].min()}/{np.median(say[k]):g}/{say[k].max()}, ikisini birden geçen başlangıç {kaz}")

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






Bf = {**{("A", k): A[k] for k in OZ}, **{("R", k): R[k] for k in OZ}}
# kesim duyarlılığı (G=20): kesin önce yerine aynı gün de sayılırsa; ikinci satır zaman filtresiz kontrol (günün kendi ihlali en erken t+2 olduğundan t+1 < ihlal hep doğru)
O, nO = olaylar(20); ilk = O.groupby(O).apply(lambda s: min(ihl[t] for t in s.index))
for ad, f in (("t+1 ≤ ilk ihlal", lambda t: pos[t] + 1 <= ilk[O[t]]), ("zaman filtresiz kontrol (ihlal en erken t+2, koşul hep doğru)", lambda t: pos[t] + 1 < ihl[t])):
    zam = np.array([f(t) for t in O.index]); sat = []
    for tg, B in (("A", A), ("R", R)):
        for k in OZ5:
            b = B[k].loc[O.index].to_numpy()
            sc = [len(set(O[b & zam & np.array([t in takvim[j] for t in O.index])])) for j in range(20)]
            sat.append(f"{tg}{k[:4]} {len(set(O[b & zam]))}/{np.median(sc):g}")
    print(f"kesim '{ad}': günlük/takvim medyanı →", ", ".join(sat))
