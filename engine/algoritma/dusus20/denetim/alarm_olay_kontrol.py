"""#21 denetimi · üçüncü taraf risk21w (vade / HYG-IEF / genişlik: doğru-yanlış alarm, arşiv (A) ve yeniden puanlanmış (R) eşik) bağımsız tekrarı
ve genişlikteki yön değişiminin ayrı düşüş olayları bazında sınaması.
python3 -I alarm_olay_kontrol.py yahoo.csv
Modeller uzun eğitim (2008-05-08'den). A: eşik önceki 252 günün arşiv tahminleri. R: önceki 252 gün o yılın modeliyle yeniden puanlanır.
Düşüş olayı: pozitif etiketli her t günü için dip günü = argmin kapanış (t+2…t+21); dip günleri sıralanır; önceki olayın son dibinden
en çok G seans sonraki dip aynı olaya katılır (≤ G), daha uzaksa yeni olay. G = 20 (ana), 19 ve 10 (duyarlılık).
Gecikme: olay başına ilk doğru alarm günü, genişlik − VIX (seans; artı = genişlik daha geç). Bir alarm, olayın pozitif günlerinden birinde yanıyorsa olayı "yakalamış" sayılır.
Yanlış alarm kümeleri: y=0 alarm günleri, aralarında 20 seanstan az boşluk varsa aynı küme.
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
for k in OZ:
    print(f"{k}: Brier/ECE10/sapma {np.round(puan(Pt[('L', k)]), 7)}; A≠R {(A[k].loc[gun] != R[k].loc[gun]).sum()} gün")
    for t, B in (("A", A), ("R", R)):
        al = B[k].loc[gun].to_numpy(); v = B["vix"].loc[gun].to_numpy()
        ek = al & ~v; cik = v & ~al
        print(f"   {t}: doğru {yv[al].sum()} yanlış {(1 - yv[al]).sum()}" + (f" | VIX'e göre fark doğru {yv[al].sum() - yv[v].sum():+d} yanlış {(1 - yv[al]).sum() - (1 - yv[v]).sum():+d}; eklenen {ek.sum()} gün ({yv[ek].sum()} doğru), çıkan {cik.sum()} gün ({yv[cik].sum()} doğru)" if k != "vix" else ""))
# --- olaylar
cl = spy.to_numpy(); pos = {t: i for i, t in enumerate(spy.index)}
dip = []
for t in gun[yv == 1]:
    i = pos[t]; dip.append((i + 2 + int(np.argmin(cl[i + 2:i + 22])), t))
dip.sort()


def olaylar(G):
    olay = {}; son = -99; no = -1
    for di, t in dip:
        if di - son > G: no += 1
        olay[t] = no; son = max(son, di) if di - son <= G else di
    return pd.Series(olay).sort_index(), no + 1


def yanlis_kume(b):
    f = [pos[t] for t in gun[b.loc[gun].to_numpy() & (yv == 0)]]
    return sum(1 for i, x in enumerate(f) if i == 0 or x - f[i - 1] >= 20)


for G in (20, 19, 10):
    O, nO = olaylar(G)
    print(f"\nG={G} (≤{G} seans aynı olay): {len(O)} pozitif gün → {nO} ayrı düşüş olayı")
    for t, B in (("A", A), ("R", R)):
        yak = {k: set(O[B[k].loc[O.index].to_numpy()].unique()) for k in ("vix", "breadth")}
        print(f"  {t}: VIX {len(yak['vix'])}/{nO}, genişlik {len(yak['breadth'])}/{nO}; yalnız genişlik {len(yak['breadth'] - yak['vix'])}, yalnız VIX {len(yak['vix'] - yak['breadth'])}; "
              f"yanlış alarm kümesi VIX {yanlis_kume(B['vix'])}, genişlik {yanlis_kume(B['breadth'])}")
        sat = []
        for e in sorted(yak["vix"] | yak["breadth"]):
            g = O.index[O.to_numpy() == e]
            ilk = {k: (g[B[k].loc[g].to_numpy()][0] if B[k].loc[g].any() else None) for k in ("vix", "breadth")}
            gec = pos[ilk["breadth"]] - pos[ilk["vix"]] if ilk["vix"] is not None and ilk["breadth"] is not None else None
            sat.append((e, g[0].date(), ilk["vix"].date() if ilk["vix"] is not None else "-", ilk["breadth"].date() if ilk["breadth"] is not None else "-", gec))
        gl = [x[4] for x in sat if x[4] is not None]
        print(f"     genişlik daha geç {sum(v > 0 for v in gl)}, aynı {sum(v == 0 for v in gl)}, daha erken {sum(v < 0 for v in gl)} (olay {len(gl)})")
        if G == 20 or t == "R":
            for e, b0, iv, ib, gec in sat:
                print(f"     olay {e:2d} ilk pozitif {b0} | VIX ilk doğru {iv} | genişlik ilk doğru {ib} | gecikme {gec}")
O, nO = olaylar(20)
bas = O.groupby(O).apply(lambda s: s.index.min())
print("G=20 olay başlangıçları:", {k: str(bas[k].date()) for k in range(nO)})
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
SN = []
for j in range(20):
    Zj = P.loc["2016":].iloc[j:]; fiyat = spy.loc[Zj.index].to_numpy()[1:]; n = len(fiyat) - 1; karar = Zj.index[:n:20]; r = {}
    for k, b in Bf.items():
        v = defter(fiyat, np.repeat(np.where(b.loc[karar].to_numpy(), .5, 1.), 20)[:n]); r[k] = (v[-1], 100 * (v / np.maximum.accumulate(v) - 1).min())
    SN.append(r)
for t in "AR":
    for k in ("term", "credit", "breadth"):
        w = [sum(1 for r in SN if r[(t, k)][0] - r[(t, ref)][0] > .005 and r[(t, k)][1] - r[(t, ref)][1] > 1e-6) for ref in ("vix", "rv")]
        print(f"{t} {k}: birlikte vs VIX {w[0]}/20, vs RV {w[1]}/20; medyan son/düşüş {tuple(np.round(np.median([r[(t, k)] for r in SN], 0), 3))}")
