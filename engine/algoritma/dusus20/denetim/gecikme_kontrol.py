"""#21 risk21bt (#78) ve risk21bu (#79) bağımsız tekrarı. Dondurulmuş sinyaller (temiz gün & p ≥ 0,20 → 20 seans yarım, kural_agirlik), 500 $,
1,50 $ + %0,1, Decimal defter2, 20 başlangıç. #78: savunma geçişlerinin ikisi de bir kapanış sonra (her model); RV'nin her yarım dönemi tek tek
kaldırılınca geri alım günündeki ve dönem sonundaki net etki; en faydalı dönem kaldırılınca (sonradan yoğunlaşma tanısı). #79: satışta / geri alımda
0 ya da 1 ek kapanış gecikmesi (dört birleşim). Ölçüt (üçüncü taraf): son, DD, Sharpe0 üçü de al-tuttan iyi (1e-9 tolerans) ≥ 15/20;
#78 2019-25, #79 2019-25 ve 2021-25 (dördü birden). 2026 betimsel.
Çalıştır: python3 -I gecikme_kontrol.py yahoo.csv > ../sonuc/gecikme.txt"""
import os, io, sys, runpy, contextlib
import numpy as np, pandas as pd

BURA = os.path.dirname(os.path.abspath(__file__))
sys.argv = sys.argv[:2]
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    Y = runpy.run_path(os.path.join(BURA, "yil2026_kontrol.py"), run_name="y26")
Z, H, Th, spy, istat, defter2, kural_agirlik, OZ, Pt = (Y[a] for a in "Z H Th spy istat defter2 kural_agirlik OZ Pt".split())
D19 = pd.DataFrame({"fiyat": spy.loc[H.index], "temiz": Th, **{"p" + k: Pt[("L", k)].loc[H.index] for k in OZ}}, index=H.index)
D26 = Z[["fiyat", "temiz"] + ["p" + k for k in OZ]]


def hesap(b, s):
    """s: karar günü bazında yarım pay (bool, uzunluk len(b)−2)."""
    nav, emir, ucret = defter2(b.fiyat.to_numpy()[1:], 1 - 0.5 * s.astype(float)); return nav, istat(nav, b.index) + [emir, float(ucret)]


def donemler(s):
    x = np.flatnonzero(np.diff(np.r_[False, s, False])); return x.reshape(-1, 2)


onceki = lambda s: np.r_[False, s[:-1]]
GEC = {"taban": lambda s: s, "satış+1": lambda s: s & onceki(s), "alım+1": lambda s: s | onceki(s), "ikisi+1": onceki}
kazan = lambda a, ref: int(np.all(a[:, :3] > ref[:, :3] + 1e-9, axis=1).sum())
for ad, Dn in (("2019-25", D19), ("2026", D26)):
    print(f"#78 {ad}")
    R = {}
    for j in range(20):
        b = Dn.iloc[j:]; m = len(b) - 2
        R.setdefault("al-tut", []).append(hesap(b, np.zeros(m, bool))[1])
        for k in OZ:
            s0 = kural_agirlik((b.temiz.to_numpy() & (b["p" + k].to_numpy() >= 0.2))[:m])[0] == 0.5
            for ad2, s in ((k, s0), (k + "+1", onceki(s0))):
                nav, a = hesap(b, s); R.setdefault(ad2, []).append(a)
                if k != "rv": continue
                etk = []
                for bs, bt in donemler(s):
                    alt = s.copy(); alt[bs:bt] = False; ref, r = hesap(b, alt); assert np.array_equal(nav[:bs + 1], ref[:bs + 1])
                    etk.append((nav[-1] - ref[-1], r))
                    if j == 0: print(f"   {ad2} {b.index[bs + 1].date()} → {b.index[bt + 1].date()}: geri alımda {nav[bt + 1] - ref[bt + 1]:+.2f} $, sonda {nav[-1] - ref[-1]:+.2f} $")
                if etk: R.setdefault(ad2 + " (en faydalı dönem yok)", []).append(max(etk, key=lambda e: e[0])[1])
    R = {k: np.array(v) for k, v in R.items()}
    for k, a in R.items():
        md = np.median(a, 0); print(f"   {k:28s} son {md[0]:.3f}, DD {md[1]:.4f}, Sharpe0 {md[2]:.4f}, emir {md[4]:.0f}; al-tuttan üçü iyi {kazan(a, R['al-tut'])}/20, RV'den {kazan(a, R['rv'])}/20")
for ad, Dn in (("2019-25", D19), ("2021-25", D19.loc["2021":]), ("2026", D26)):
    R = {}
    for j in range(20):
        b = Dn.iloc[j:]; m = len(b) - 2
        s0 = kural_agirlik((b.temiz.to_numpy() & (b.prv.to_numpy() >= 0.2))[:m])[0] == 0.5
        R.setdefault("al-tut", []).append(hesap(b, np.zeros(m, bool))[1])
        for k, f in GEC.items():
            s = f(s0)
            R.setdefault(k, []).append(hesap(b, s)[1])
    R = {k: np.array(v) for k, v in R.items()}; W = np.array([np.all(R[k][:, :3] > R["al-tut"][:, :3] + 1e-9, axis=1) for k in GEC]).T
    print(f"#79 {ad}: " + "; ".join(f"{k} {np.median(a[:, 0]):.3f}/{np.median(a[:, 1]):.4f}/{np.median(a[:, 2]):.4f} ({kazan(a, R['al-tut'])}/20)" for k, a in R.items())
          + f"; dördü birden {int(W.all(1).sum())}/20")
