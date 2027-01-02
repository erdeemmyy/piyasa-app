"""#21 risk21ch (#92) bağımsız tekrarı: VIX + göreli sektör genişliği (9 SPDR sektör ETF'sinden son 20 seans getirisi SPY'ninkini
geçenlerin oranı) ile lojistik model. Her test yılında eğitim: etiketi yıl başından önce kesinleşmiş satırlar (X.bit < ilk test günü), kendi
standartlaştırmamız. Puan: temiz ve etiketli günler, BS / MCB (kendi PAV'ımız, corp). Ekonomi: p ≥ 0,20 temiz günde 20 seans yarım pay,
500 $, Decimal defter2, 20 başlangıç. Ölçüt (üçüncü taraf): BS ve MCB'de hem VIX hem RV'den iyi, 2019-22 ve 2023-25; ekonomi ayrıca:
son ve Sharpe0 yüksek, DD derin değil, al-tuta ve RV'ye ≥ 15/20. Tanı: ilk başlangıçta vade savunmalarının sinyal gününde sektör çoğunluğu.
Çalıştır: python3 -I sektor_genislik_kontrol.py yahoo.csv > ../sonuc/sektor_genislik.txt"""
import os, io, sys, runpy, contextlib
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression

BURA = os.path.dirname(os.path.abspath(__file__))
sys.argv = sys.argv[:2]
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    M = runpy.run_path(os.path.join(BURA, "ilk_ihlal_pay_kontrol.py"), run_name="ihlal")
    C = runpy.run_path(os.path.join(BURA, "corp_kontrol.py"), run_name="corp")
Y = M["Y"]; T, kural_agirlik, defter2, istat, X, spy = M["T"].copy(), M["kural_agirlik"], Y["defter2"], Y["istat"], Y["X"], Y["spy"]
corp, d = C["corp"], Y["A"]["d"]
SEK = "XLK XLF XLE XLV XLI XLY XLP XLU XLB".split()
s20 = spy / spy.shift(20) - 1
rs = pd.DataFrame({k: (d[k] / d[k].shift(20) - 1).reindex(spy.index) > s20 for k in SEK}).mean(axis=1)
assert d[SEK].reindex(spy.index).loc["2008-04-01":].notna().all().all()
V = pd.DataFrame({"vix": np.log(d["^VIX"].reindex(spy.index)), "rs": rs})
pe = {}
for yil in range(2019, 2027):
    te = T.index[T.index.year == yil]; tr = X[X.bit < te[0]]; a, b = V.loc[tr.index].to_numpy(), V.loc[te].to_numpy()
    m, sd = a.mean(0), a.std(0); pe[yil] = pd.Series(LogisticRegression().fit((a - m) / sd, tr.y.to_numpy()).predict_proba((b - m) / sd)[:, 1], te)
T["prel"] = pd.concat(pe.values()); T["rs"] = rs.loc[T.index]
MOD = ["vix", "rv", "term", "credit", "breadth", "rel"]
for a_, b_ in (("2019", "2022"), ("2023", "2025"), ("2026", "2026")):
    t = T.loc[a_:b_]; q = t[t.temiz & t.y.notna()]; yy = q.y.to_numpy(); S = {}
    print(f"{a_}-{b_}: {len(q)} gün, {int(yy.sum())} pozitif")
    for k in MOD:
        p = q["p" + k].to_numpy(); S[k] = corp(p, yy)[:2]; al = p >= 0.2
        print(f"   {k:8s} BS {S[k][0]:.7f} MCB {S[k][1]:.7f} | alarm günü doğru {int(yy[al].sum())}, yanlış {int((1 - yy[al]).sum())}")
    print(f"   rel BS ve MCB'de VIX ve RV'den iyi: {all(S['rel'][i] < S[r][i] for r in ('vix', 'rv') for i in (0, 1))}")
    # tanı: ilk başlangıç, vade savunmaları ve sinyal gününde sektör çoğunluğu
    F = t.fiyat.to_numpy(); ok = (t.temiz & t.y.notna()).to_numpy(); K = []
    for i in np.flatnonzero(ok & (t.y.to_numpy() == 1)):
        (K[-1].append(i) if K and i - K[-1][-1] < 20 else K.append([i]))
    FT = spy.loc[t.index[0]:].to_numpy()
    ihl = []
    for g in K:
        h = min(j for i in g for j in range(i + 2, i + 22) if j < len(FT) and FT[j] <= 0.95 * FT[i + 1]); ihl.append(h) if h < len(t) else None
    ihl = np.array(ihl); n = len(t) - 2; w = kural_agirlik((t.temiz & (t.pterm >= 0.2)).to_numpy()[:n])[0] == 0.5
    bas = [m for m in range(n) if w[m] and (m == 0 or not w[m - 1])]; son = [m for m in range(n) if w[m] and (m == n - 1 or not w[m + 1])]
    for kap in (False, True):
        sec = [m for m, e in zip(bas, son) if np.any((ihl > m + 1) & (ihl <= e + 2)) == kap]
        print(f"   vade savunması ilk ihlali {'kapsıyor' if kap else 'kapsamıyor'}: sinyal günü sektör çoğunluğu {int((t.rs.to_numpy()[sec] > 0.5).sum())}/{len(sec)}")
    R = {}
    for j in range(20):
        b = t.iloc[j:]; m_ = len(b) - 2; Fb = b.fiyat.to_numpy()
        for k in ["al-tut"] + MOD:
            ww = np.ones(m_) if k == "al-tut" else kural_agirlik((b.temiz & (b["p" + k] >= 0.2)).to_numpy()[:m_])[0]
            R.setdefault(k, []).append(istat(defter2(Fb[1:], ww)[0], b.index))
    R = {k: np.array(v) for k, v in R.items()}
    for k in ("al-tut", "vix", "rv", "rel"):
        md = np.median(R[k], 0); print(f"   {k:7s} son {md[0]:.3f}, DD {md[1]:.4f}, Sharpe0 {md[2]:.5f}")
    ort = np.ones(20, bool)
    for ref in ("al-tut", "rv", "vix"):
        dl = R["rel"] - R[ref]; g_ = (dl[:, 0] > 1e-9) & (dl[:, 1] >= -1e-9) & (dl[:, 2] > 1e-9)
        if ref != "vix": ort &= g_
        print(f"   rel − {ref}: son yüksek {int((dl[:, 0] > 1e-9).sum())}/20, üçü birden {int(g_.sum())}/20")
    print(f"   al-tut ve RV'ye ortak {int(ort.sum())}/20")
