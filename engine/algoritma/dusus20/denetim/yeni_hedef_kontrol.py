"""#21 denetimi · üçüncü taraf risk21m (uygulanabilir hedefe yeniden eğitim) bağımsız tekrarı ve sızıntı sınaması.
python3 -I yeni_hedef_kontrol.py yahoo.csv
Yeni hedef (döngüyle): u_t = min(kapanış t+2…t+21) ≤ 0,95·kapanış t+1; sonuç t+21'de kesinleşir.
Eski hedefli tahminler dagilim_kontrol'den (eğitim t+20 < yıl başı). Yeni hedefli modeller: eğitim yalnız t+21 < sınama yılının ilk günü.
Sızıntı sınaması: sınama yılı başında henüz bilinmeyen (t+21 ≥ yıl başı) bütün yeni etiketler ters çevrilir → tahminler bit bit aynı kalmalı;
bir gün gevşek sınır (t+21 ≤ yıl başı) ile fark da raporlanır.
"""
import os, sys, runpy, contextlib, io
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
sys.argv = [sys.argv[0], sys.argv[1]]
with contextlib.redirect_stdout(io.StringIO()):
    G = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "dagilim_kontrol.py"))
P, F, d = G["P"], G["F"].copy(), G["d"]
c = d.SPY.to_numpy(); g = d.index; pos = {t: k for k, t in enumerate(g)}
u = pd.Series(np.nan, index=g); bit21 = pd.Series(pd.NaT, index=g, dtype="datetime64[ns]")
for k in range(len(g) - 21):
    u.iloc[k] = float(c[k + 2:k + 22].min() <= 0.95 * c[k + 1]); bit21.iloc[k] = g[k + 21]
F["u"] = u.reindex(F.index); F["bit21"] = bit21.reindex(F.index)


def kur(F, siki=True, bozuk=False):
    out = []
    for yil in range(2013, 2026):
        te = F[F.index.year == yil]; ilk = te.index.min()
        tr = F[(F.bit21 < ilk) if siki else (F.bit21 <= ilk)].copy()
        if bozuk:                                   # bilinmeyen etiketleri ters çevir (sıkı sınırda hiç kullanılmamalı)
            F2 = F.copy(); m = F2.bit21 >= ilk; F2.loc[m, "u"] = 1 - F2.loc[m, "u"]
            tr = F2[F2.bit21 < ilk]
        o = pd.DataFrame(index=te.index)
        for ad, kol in (("vix", ["vix"]), ("rv", ["rv"])):
            a = tr[kol].to_numpy(); b = te[kol].to_numpy(); m_, s_ = a.mean(0), a.std(0)
            o["n_" + ad] = LogisticRegression().fit((a - m_) / s_, tr.u).predict_proba((b - m_) / s_)[:, 1]
        out.append(o)
    return pd.concat(out)


N = kur(F); B = kur(F, bozuk=True); L = kur(F, siki=False)
Z = P.join(N).join(F[["u"]]).loc["2016":]
print("2016-25:", len(Z), "gün; eski etiket olay", int(Z.y.sum()), "yeni", int(Z.u.sum()),
      "kaybolan", int(((Z.y == 1) & (Z.u == 0)).sum()), "eklenen", int(((Z.y == 0) & (Z.u == 1)).sum()))
print("sızıntı sınaması: bilinmeyen etiketler ters çevrilince en büyük fark", float((B - N).abs().max().max()))
print("bir gün gevşek sınır (t+21 ≤ yıl başı) ile en büyük fark", round(float((L - N).abs().max().max()), 6))
for ad in ("vix", "rv"):
    eski = ((Z["p_" + ad] - Z.u) ** 2); yeni = ((Z["n_" + ad] - Z.u) ** 2); fark = (yeni - eski).to_numpy()
    kaz = sum(fark[j::20].mean() < 0 for j in range(20))
    print(f"{ad}: yeni etikette Brier eski model {eski.mean():.7f}, yeni model {yeni.mean():.7f}, fark {fark.mean():+.7f}, "
          f"20 ızgarada yeni daha iyi {kaz}/20")
