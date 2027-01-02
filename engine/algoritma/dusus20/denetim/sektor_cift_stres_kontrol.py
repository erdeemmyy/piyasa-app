"""#21 risk21ci (#93) bağımsız tekrarı: VIX + sektör çifti ortak stresi. Her gün 9 SPDR sektör ETF'sinin günlük getirisi kendi önceki
252 seansının %5 yüzdeliğinin (doğrusal aralama) altında mı; 36 çiftten ikisi de altında olanların oranı (9 sektörün tümü ve eşikler
tanımlıysa), son 20 seans ortalaması. Eşik ve sayım kendi döngümüzle (itertools çiftleri), pandas rolling kullanmadan. Her test yılında eğitim: etiketi yıl başından önce kesinleşmiş satırlar (X.bit < ilk test günü), kendi
standartlaştırmamız. Puan: temiz ve etiketli günler, BS / MCB (kendi PAV'ımız, corp). Ekonomi: p ≥ 0,20 temiz günde 20 seans yarım pay,
500 $, Decimal defter2, 20 başlangıç. Ölçüt (üçüncü taraf): BS ve MCB'de hem VIX hem RV'den iyi, 2019-22 ve 2023-25; ekonomi ayrıca:
son ve Sharpe0 yüksek, DD derin değil, al-tuta ve RV'ye ≥ 15/20.
Çalıştır: python3 -I sektor_cift_stres_kontrol.py yahoo.csv > ../sonuc/sektor_cift_stres.txt"""
import os, io, sys, runpy, contextlib
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sklearn.linear_model import LogisticRegression

BURA = os.path.dirname(os.path.abspath(__file__))
sys.argv = sys.argv[:2]
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    M = runpy.run_path(os.path.join(BURA, "ilk_ihlal_pay_kontrol.py"), run_name="ihlal")
    C = runpy.run_path(os.path.join(BURA, "corp_kontrol.py"), run_name="corp")
Y = M["Y"]; T, kural_agirlik, defter2, istat, X, spy = M["T"].copy(), M["kural_agirlik"], Y["defter2"], Y["istat"], Y["X"], Y["spy"]
corp, d = C["corp"], Y["A"]["d"]
SEK = "XLK XLF XLE XLV XLI XLY XLP XLU XLB".split()
from itertools import combinations
P = d[SEK].to_numpy(float); gun = d.index; R_ = np.full_like(P, np.nan); R_[1:] = P[1:] / P[:-1] - 1
kes = np.full_like(P, np.nan)
for i in range(253, len(P)):
    w = R_[i - 252:i]
    for c in range(9):
        if not np.isnan(w[:, c]).any(): kes[i, c] = np.percentile(w[:, c], 5)
ger = ~np.isnan(kes).any(1) & ~np.isnan(R_).any(1); kotu = R_ < kes
cift = np.full(len(P), np.nan)
for i in np.flatnonzero(ger): cift[i] = sum(kotu[i, a] and kotu[i, b] for a, b in combinations(range(9), 2)) / 36
ort = np.full(len(P), np.nan)
for i in range(19, len(P)):
    w = cift[i - 19:i + 1]
    if not np.isnan(w).any(): ort[i] = w.mean()
V = pd.DataFrame({"vix": np.log(d["^VIX"]), "cift": pd.Series(ort, gun)}).reindex(spy.index)
assert V.loc["2008-05-08":].notna().all().all()
pe = {}
for yil in range(2019, 2027):
    te = T.index[T.index.year == yil]; tr = X[X.bit < te[0]]; a, b = V.loc[tr.index].to_numpy(), V.loc[te].to_numpy()
    m, sd = a.mean(0), a.std(0); pe[yil] = pd.Series(LogisticRegression().fit((a - m) / sd, tr.y.to_numpy()).predict_proba((b - m) / sd)[:, 1], te)
T["pcift"] = pd.concat(pe.values())
MOD = ["vix", "rv", "term", "credit", "breadth", "cift"]
for a_, b_ in (("2019", "2022"), ("2023", "2025"), ("2026", "2026")):
    t = T.loc[a_:b_]; q = t[t.temiz & t.y.notna()]; yy = q.y.to_numpy(); S = {}
    print(f"{a_}-{b_}: {len(q)} gün, {int(yy.sum())} pozitif")
    for k in MOD:
        p = q["p" + k].to_numpy(); S[k] = corp(p, yy)[:2]; al = p >= 0.2
        print(f"   {k:8s} BS {S[k][0]:.7f} MCB {S[k][1]:.7f} | alarm günü doğru {int(yy[al].sum())}, yanlış {int((1 - yy[al]).sum())}")
    print(f"   cift BS ve MCB'de VIX ve RV'den iyi: {all(S['cift'][i] < S[r][i] for r in ('vix', 'rv') for i in (0, 1))}")
    R = {}
    for j in range(20):
        b = t.iloc[j:]; m_ = len(b) - 2; Fb = b.fiyat.to_numpy()
        for k in ["al-tut"] + MOD:
            ww = np.ones(m_) if k == "al-tut" else kural_agirlik((b.temiz & (b["p" + k] >= 0.2)).to_numpy()[:m_])[0]
            R.setdefault(k, []).append(istat(defter2(Fb[1:], ww)[0], b.index))
    R = {k: np.array(v) for k, v in R.items()}
    for k in ("al-tut", "vix", "rv", "cift"):
        md = np.median(R[k], 0); print(f"   {k:7s} son {md[0]:.3f}, DD {md[1]:.4f}, Sharpe0 {md[2]:.5f}")
    ort = np.ones(20, bool)
    for ref in ("al-tut", "rv", "vix"):
        dl = R["cift"] - R[ref]; g_ = (dl[:, 0] > 1e-9) & (dl[:, 1] >= -1e-9) & (dl[:, 2] > 1e-9)
        if ref != "vix": ort &= g_
        print(f"   cift − {ref}: son yüksek {int((dl[:, 0] > 1e-9).sum())}/20, üçü birden {int(g_.sum())}/20")
    print(f"   al-tut ve RV'ye ortak {int(ort.sum())}/20")
