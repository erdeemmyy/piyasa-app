"""#21 risk21cc (#87) bağımsız tekrarı: örtüşen pozitif pencereleri küme başına eşit ağırlıkla RV eğitimi.
Her test yılında eğitim = etiketi test başından önce kesinleşmiş satırlar (X.bit < ilk test günü). Pozitif satırlar, etiket pencereleri
(t+2…t+21) örtüşenler aynı kümede olacak şekilde zincirlenir (ardışık pozitif konum farkı < 20 → aynı küme); her kümeye toplam
ağırlık P/K (P pozitif sayısı, K küme), negatifler 1. Lojistik regresyon yalnız RV özelliğiyle, kendi standartlaştırmamızla;
ağırlıksız hali dondurulmuş prv ile karşılaştırılır. Puan: temiz ve etiketli günler, günlük BS / MCB (corp), tanı olarak küme eşit
ağırlıklı BS. Ekonomi: p ≥ 0,20 temiz günde 20 seans yarım pay (kural_agirlik), 500 $, Decimal defter2, 20 başlangıç.
Ölçüt (üçüncü taraf): günlük BS ve MCB'de RV ve VIX'ten iyi, iki dönemde; ekonomi: son ve Sharpe0 yüksek, DD daha derin değil,
RV'ye ve al-tuta ≥ 15/20. Çalıştır: python3 -I kume_agirlik_kontrol.py yahoo.csv > ../sonuc/kume_agirlik.txt"""
import os, io, sys, runpy, contextlib
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression

BURA = os.path.dirname(os.path.abspath(__file__))
sys.argv = sys.argv[:2]
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    Y = runpy.run_path(os.path.join(BURA, "yil2026_kontrol.py"), run_name="y26")
    C = runpy.run_path(os.path.join(BURA, "corp_kontrol.py"), run_name="corp")
Z, H, Th, X, spy, defter2, kural_agirlik, Pt, istat = (Y[a] for a in "Z H Th X spy defter2 kural_agirlik Pt istat".split())
corp = C["corp"]
MOD = ["vix", "rv", "term", "credit", "breadth"]
A = pd.DataFrame({"fiyat": spy.loc[H.index], "temiz": Th, "y": H.y, **{"p" + k: Pt[("L", k)].loc[H.index] for k in MOD}}, index=H.index)
T = pd.concat([A, Z[A.columns]])
sira = pd.Series(np.arange(len(spy)), spy.index)


def kume(konum, y):
    """pozitif konumları zincirle: art arda iki pozitifin farkı < 20 ise aynı küme."""
    poz = np.flatnonzero(y == 1); K = [[poz[0]]]
    for a, b in zip(poz[:-1], poz[1:]):
        (K[-1].append(b) if konum[b] - konum[a] < 20 else K.append([b]))
    w = np.ones(len(y))
    for g in K: w[g] = len(poz) / (len(K) * len(g))
    assert abs(w @ y - y.sum()) < 1e-9
    return w, K


def lr(a, y, b, w=None):
    m, s = a.mean(0), a.std(0); return LogisticRegression().fit((a - m) / s, y, sample_weight=w).predict_proba((b - m) / s)[:, 1]


pe = {}
for yil in range(2019, 2027):
    te = T.index[T.index.year == yil]; tr = X[X.bit < te[0]]; assert tr.y.notna().all()
    a, y = tr[["rv"]].to_numpy(), tr.y.to_numpy(); b = Y["Xa"].loc[te, ["rv"]].to_numpy()
    p0 = lr(a, y, b); assert np.abs(p0 - T.loc[te, "prv"].to_numpy()).max() < 1e-8, yil
    w, K = kume(sira.loc[tr.index].to_numpy(), y); pe[yil] = pd.Series(lr(a, y, b, w), te)
    print(f"{yil} eğitim pozitif {int(y.sum())}, küme {len(K)}, en büyük küme {max(map(len, K))}")
T["pevent"] = pd.concat(pe.values()); MOD2 = MOD + ["event"]
tol = 1e-8
for a_, b_ in (("2019", "2022"), ("2023", "2025"), ("2026", "2026")):
    t = T.loc[a_:b_]; q = t[t.temiz & t.y.notna()]; yy = q.y.to_numpy()
    w, K = kume(np.flatnonzero(t.index.isin(q.index)), yy)
    el = t.loc[t.temiz, "pevent"]
    print(f"{a_}-{b_}: puanlanan {len(q)}, pozitif {int(yy.sum())}, küme {len(K)} {list(map(len, K))}; temiz günde en yüksek aday olasılığı {el.max():.7f}, ≥0,20 gün {int((el >= 0.2).sum())}")
    S = {}
    for k in MOD2:
        p = q["p" + k].to_numpy(); S[k] = corp(p, yy); bw = np.average((p - yy) ** 2, weights=w)
        print(f"   {k:8s} BS {S[k][0]:.7f} MCB {S[k][1]:.7f} | küme eşit BS {bw:.7f}")
    print(f"   aday RV ve VIX'ten iyi (BS ve MCB): {all(S['event'][i] < S[r][i] for r in ('rv', 'vix') for i in (0, 1))}")
    R = {}
    for j in range(20):
        b = t.iloc[j:]; n = len(b) - 2; F = b.fiyat.to_numpy()
        for k in ["al-tut"] + MOD2:
            w_ = np.ones(n) if k == "al-tut" else kural_agirlik((b.temiz & (b["p" + k] >= 0.2)).to_numpy()[:n])[0]
            nav, emir, ucret = defter2(F[1:], w_); R.setdefault(k, []).append(istat(nav, b.index) + [emir, float(ucret)])
    R = {k: np.array(v) for k, v in R.items()}
    for k in ["al-tut", "rv", "event"]:
        md = np.median(R[k], 0); print(f"   {k:7s} son {md[0]:.3f}, DD {md[1]:.4f}, Sharpe0 {md[2]:.5f}, emir {md[-2]:.0f}")
    ok = np.ones(20, bool)
    for ref in ("rv", "al-tut"):
        d = R["event"] - R[ref]; ok &= (d[:, 0] > tol) & (d[:, 1] >= -tol) & (d[:, 2] > tol)
    print(f"   ekonomi ortak {int(ok.sum())}/20")
