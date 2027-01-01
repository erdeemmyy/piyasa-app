"""#21 risk21bs bağımsız tekrarı: 20 seanslık tek başına 500 $ gidiş-dönüşün (t+1 kapanışında tam alım, t+21 kapanışında satış; 1,50 $ + %0,1, Decimal
defter2) net zararı. Soru: net zarar çoğunlukla %5 ara düşüşü (mevcut etiket) olmadan mı geliyor, ve VIX+vade net zararı VIX, RV ve geçmiş sıklıktan
iyi öngörüyor mu? Modeller yıllık, yalnız etiketi yıl başından önce biten günlerle (2008-05-08 sonrası), ilk_alarm.fit. Puan yalnız temiz günlerde.
Birincil ölçüt (üçüncü taraf): vade Brier ve MCB'de VIX, RV ve sıklıktan düşük, 2019-22 ve 2023-25. Ekonomik: mevcut RV blokları yalnız tahmini net
zarar ≥ %50 ise kalsın; son, DD, Sharpe0 üçü de iyi ≥ 15/20. 2026 tanı.
Çalıştır: python3 -I net_zarar_kontrol.py yahoo.csv > ../sonuc/net_zarar.txt"""
import os, io, sys, runpy, contextlib
import numpy as np, pandas as pd

BURA = os.path.dirname(os.path.abspath(__file__))
sys.argv = sys.argv[:2]
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    Y = runpy.run_path(os.path.join(BURA, "yil2026_kontrol.py"), run_name="y26")
X, Xa, Z, H, Th, ph, spy, istat, defter2, kural_agirlik, corp, fit, OZ = (
    Y[a] for a in "X Xa Z H Th ph spy istat defter2 kural_agirlik corp fit OZ".split())
sig = lambda z: 1 / (1 + np.exp(-z)); g = spy.index; c = spy.to_numpy(); N = len(c)
i0 = g.get_loc(pd.Timestamp("2008-05-08")); zarar = pd.Series(np.nan, g)
for i in range(i0, N - 21):
    nav, emir, _ = defter2(c[i + 1:i + 22], np.ones(20)); assert emir == 2; zarar.iloc[i] = float(nav[-1] < 500)
T = pd.concat([pd.DataFrame({"temiz": Th, "p": ph, "fiyat": spy.loc[H.index]}, index=H.index),
               pd.DataFrame({"temiz": Z.temiz, "p": Z.prv, "fiyat": Z.fiyat})])
T["y5"] = X.y.reindex(T.index); T["net"] = zarar.reindex(T.index); assert T.net.isna().equals(T.y5.isna())
bit = X.bit
for yil in sorted(set(T.index.year)):
    ix = T.index[T.index.year == yil]; tr = X.index[(bit < ix[0]).to_numpy()]; assert zarar.loc[tr].notna().all() and bit.loc[tr].max() < ix[0]
    trd = Xa.loc[tr].assign(y=zarar.loc[tr]); T.loc[ix, "p_taban"] = trd.y.mean()
    for k in OZ: T.loc[ix, "p_" + k] = sig(fit(trd, k)(Xa.loc[ix]))
MOD = OZ + ["taban"]; gec = []
for a, b in (("2019", "2022"), ("2023", "2025"), ("2019", "2025"), ("2026", "2026")):
    q = T.loc[a:b]; q = q[q.temiz & q.net.notna()]; n, e = q.net.to_numpy(), q.y5.to_numpy()
    brut = np.array([c[g.get_loc(t) + 21] / c[g.get_loc(t) + 1] - 1 for t in q.index]); esiksiz = (n == 1) & (e == 0)
    pos = np.array([g.get_loc(t) for t in q.index]); pay = [esiksiz[(pos % 20 == j) & (n == 1)].mean() for j in range(20) if ((pos % 20 == j) & (n == 1)).any()]
    print(f"{a}-{b}: temiz gün {len(q)}, %5 ara düşüş {int(e.sum())}, net zarar {int(n.sum())}, ara düşüş ama net zarar yok {int(((e == 1) & (n == 0)).sum())}, "
          f"net zarar ama ara düşüş yok {int(esiksiz.sum())}; masraf öncesi eksi değil ama net zarar {int(((brut >= 0) & (n == 1)).sum())} (ara düşüşsüz {int(((brut >= 0) & esiksiz).sum())})")
    print(f"   örtüşmeyen 20'li gruplar ({len(pay)}): zararlarda ara düşüşsüz pay en az {min(pay):.4f}, medyan {np.median(pay):.4f}, en çok {max(pay):.4f}")
    S = {k: corp(q["p_" + k].to_numpy(), n)[:2] for k in MOD}
    print("   net zarar Brier / MCB: " + ", ".join(f"{k} {S[k][0]:.6f}/{S[k][1]:.6f}" for k in MOD))
    gec.append(all(S["term"][i] < min(S["vix"][i], S["rv"][i], S["taban"][i]) for i in (0, 1)))
print(f"birincil ölçüt (2019-22 ve 2023-25): {gec[0] and gec[1]}")
for ad, Dn in (("2019-25", T.loc[:"2025"]), ("2026", T.loc["2026":])):
    taban = Dn.temiz.to_numpy() & (Dn.p.to_numpy() >= 0.2); R = {}
    for k in ["al-tut", "kural"] + OZ:
        bay = np.zeros(len(Dn), bool) if k == "al-tut" else taban if k == "kural" else taban & (Dn["p_" + k].to_numpy() >= 0.5)
        if k == "term": print(f"{ad}: mevcut kuralın aday günü {int(taban.sum())}, vade vetosundan kalan {int(bay.sum())}")
        rows = []
        for j in range(20):
            b = Dn.iloc[j:]; w = kural_agirlik(bay[j:][:len(b) - 2])[0]; nav, emir, ucret = defter2(b.fiyat.to_numpy()[1:], w)
            rows.append(istat(nav, b.index) + [emir, float(ucret)])
        R[k] = np.array(rows); md = np.median(R[k], 0)
        print(f"{ad} {k:8s} medyan son {md[0]:.3f} $, DD {md[1]:.4f}%, Sharpe0 {md[2]:.4f}, emir {md[4]:.0f}")
    kz = R["term"][:, :3] > R["kural"][:, :3] + 1e-9   # eşit düşüşlerde kayan nokta gürültüsü (~1e-14) kazanç sayılmasın
    print(f"{ad} vade − kural kazanılan: son {int(kz[:, 0].sum())}, DD {int(kz[:, 1].sum())}, Sharpe0 {int(kz[:, 2].sum())}, üçü birden {int(kz.all(1).sum())}/20")
