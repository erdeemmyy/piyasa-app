"""#21 · İlk alarmda 20 seans risk azaltımı (ön kayıt ONKAYIT_ilk_alarm.md, 7d…/5484fdb8). Kendi uygulamamız.
python3 -I ilk_alarm.py yahoo.csv
Çalıştır: python3 -I ilk_alarm.py yahoo.csv > sonuc/ilk_alarm.txt (model tanı satırları stderr'e gider; stdout kayıtlı sonuçla birebir aynı olmalı).
Bayraklar ihlal_takvim_kontrol ile aynı (uzun eğitim, R birincil, A duyarlılık). Kural/kapsama/geçme: ilk_alarm_kural.py.
"""
import os, sys, runpy, contextlib, io
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ilk_alarm_kural import kural_agirlik, takvim_agirlik, kapsama, gecer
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
          f"δ 2016-25 {min(dlt[(t, k)] for t in range(2016, 2026)):+.3f}…{max(dlt[(t, k)] for t in range(2016, 2026)):+.3f}", file=sys.stderr)   # tanı satırları stderr'e; stdout = sonuc/ilk_alarm.txt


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


def defter2(fiyat, w, sabit=D("1.50"), oran=D("0.001")):
    nakit, q = D(500), D(0); nav = [500.]; eski = None; emir = 0; ucret = D(0)
    for i in range(len(fiyat)):
        f = D(repr(float(fiyat[i]))); hedef = D(repr(float(w[i]))) if i < len(w) else D(0)
        if hedef != eski:
            fk = hedef * (nakit + q * f - sabit) - q * f; sg = 1 if fk > 0 else -1
            adet = (abs(fk) / (f * (1 + sg * oran * hedef))).quantize(D("0.000001"), rounding=ROUND_DOWN) * sg
            br = K(abs(adet) * f); u = K(sabit + oran * br); nakit -= sg * br + u; q += adet; eski = hedef; emir += 1; ucret += u
            if nakit < 0 or q < 0:
                raise RuntimeError("eksi bakiye")
        nav.append(float(nakit + q * f))
    return np.array(nav), emir, float(ucret)


O, nO = olaylar(20)
ilk = O.groupby(O).apply(lambda s: min(ihl[t] for t in s.index))          # global sıra (spy.index konumu)
Zg = P.loc["2016":]
gpos = np.array([pos[t] for t in Zg.index])


def kos(bas_tarih, bit_tarih, bayr, ad):
    Zp = Zg.loc[bas_tarih:bit_tarih]; R_ = []
    for j in range(20):
        Zj = Zp.iloc[j:]; fiyat = spy.loc[Zj.index].to_numpy()[1:]; n = len(fiyat) - 1
        b = bayr.loc[Zj.index].to_numpy()[:n]; g0 = pos[Zj.index[0]]; songun = pos[Zj.index[-1]]
        wk, bk = kural_agirlik(b); wt, bt = takvim_agirlik(b)
        ih = {e: g - g0 for e, g in ilk.items() if g0 <= g <= songun + 0}
        r = {}
        for nm, w, bs in (("gunluk", wk, bk), ("takvim", wt, bt), ("pasif", np.ones(n), [])):
            v, emir, uc = defter2(fiyat, w)
            kap, tam, bos, eks = kapsama(bs, ih, son=len(Zj) - 1)
            yuk = [t for t in tam if spy.loc[Zj.index[t + 21]] > spy.loc[Zj.index[t + 1]]]
            yuk_bos = [t for t in bos if t in yuk]
            r[nm] = dict(son=v[-1], dd=100 * (v / np.maximum.accumulate(v) - 1).min(), emir=emir, ucret=uc, kap=len(kap), blok=len(bs),
                         tam=len(tam), bos=len(bos), eksik=len(eks), yuk=len(yuk), yuk_bos=len(yuk_bos), yarim=float((w == .5).mean()),
                         yenileme=sum(1 for a_, b_ in zip(bs, bs[1:]) if b_ - a_ == 20) if nm == "gunluk" else 0)
        R_.append(r)
    m = lambda nm, k: np.median([r[nm][k] for r in R_])
    gk = {nm: (np.array([r[nm]["son"] for r in R_]), np.array([r[nm]["dd"] for r in R_])) for nm in ("gunluk", "takvim", "pasif")}
    kes, ok = gecer(*gk["gunluk"], [gk["pasif"], gk["takvim"]])
    ayri = [gecer(*gk["gunluk"], [gk[x]])[0] for x in ("pasif", "takvim")]
    print(f"{ad}: günlük vs pasif {ayri[0]}/20, vs takvim {ayri[1]}/20, kesişim {kes}/20 → {'GEÇTİ' if ok else 'geçmedi'}")
    for nm in ("gunluk", "takvim", "pasif"):
        print(f"   {nm:6s} medyan son {m(nm, 'son'):.3f} düşüş {m(nm, 'dd'):.3f} | emir {m(nm, 'emir'):g} ücret {m(nm, 'ucret'):.3f} | yarım gün oranı {m(nm, 'yarim'):.3f} | "
              f"blok {m(nm, 'blok'):g} (tam {m(nm, 'tam'):g}, ihlalsiz {m(nm, 'bos'):g}, eksik {m(nm, 'eksik'):g}, yenileme {m(nm, 'yenileme'):g}); "
              f"yükselişle biten tam blok {m(nm, 'yuk'):g} (ihlalsizlerden {m(nm, 'yuk_bos'):g}); kapsanan olay {m(nm, 'kap'):g}")
    return R_


print(f"olay ≤20: {nO}")
for etk, B in (("R", R), ("A", A)):
    for k in (("vix", "rv", "term") if etk == "R" else ("vix",)):
        kos("2016-01-01", "2025-12-31", B[k], f"{etk} {k} 2016-25")
for k in ("vix",):
    for a_, b_ in (("2016-01-01", "2020-12-31"), ("2021-01-01", "2025-12-31")):
        kos(a_, b_, R[k], f"R {k} {a_[:4]}-{b_[:4]}")
