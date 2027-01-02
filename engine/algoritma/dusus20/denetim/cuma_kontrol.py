"""#21 risk21ca (#85) bağımsız tekrarı: RV savunması sürerken pay yalnız cuma kapanışından sonraki seansın kapanışına kadar %50 (cuma kapanışında
satış, sonraki seans kapanışında geri alım; cuma kapalıysa yok). Karar t kapanışında, işlem t+1 kapanışında → t+1 cuma olan RV yarım günleri.
500 $, 1,50 $ + %0,1, Decimal defter2. Masrafsız karşılaştırma: günlük hedef paylı brüt servet. Ölçüt (üçüncü taraf): son ve Sharpe0 yüksek, DD daha
derin değil, hem al-tuta hem RV'ye ≥ 15/20, 2019-22 ve 2023-25. 2026 tanı.
Çalıştır: python3 -I cuma_kontrol.py yahoo.csv > ../sonuc/cuma.txt"""
import os, io, sys, runpy, contextlib
import numpy as np, pandas as pd

BURA = os.path.dirname(os.path.abspath(__file__))
sys.argv = sys.argv[:2]
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    Y = runpy.run_path(os.path.join(BURA, "yil2026_kontrol.py"), run_name="y26")
Z, H, Th, spy, istat, defter2, kural_agirlik, Pt = (Y[a] for a in "Z H Th spy istat defter2 kural_agirlik Pt".split())
T = pd.concat([pd.DataFrame({"fiyat": spy.loc[H.index], "temiz": Th, "prv": Pt[("L", "rv")].loc[H.index]}, index=H.index), Z[["fiyat", "temiz", "prv"]]])
tol = 1e-8
for a_, b_ in (("2019", "2022"), ("2023", "2025"), ("2026", "2026")):
    t = T.loc[a_:b_]; R = {}; print(f"{a_}-{b_}")
    for j in range(20):
        b = t.iloc[j:]; m = len(b) - 2; F = b.fiyat.to_numpy(); r = F[2:] / F[1:-1] - 1
        s = kural_agirlik((b.temiz & (b.prv >= 0.2)).to_numpy()[:m])[0] == 0.5
        cuma = s & (b.index[1:m + 1].weekday == 4)
        for k, ss in (("al-tut", np.zeros(m, bool)), ("rv", s), ("cuma", cuma)):
            w = 1 - 0.5 * ss; nav, emir, ucret = defter2(F[1:], w); brut = 500 * np.prod(1 + r * w)
            R.setdefault(k, []).append(istat(nav, b.index) + [emir, float(ucret), brut])
        if j == 0:
            i = np.flatnonzero(cuma) + 1; print(f"   cuma aralığı {len(i)}, SPY düşen {int((F[i + 1] < F[i]).sum())}")
    R = {k: np.array(v) for k, v in R.items()}
    for k, v in R.items():
        md = np.median(v, 0); print(f"   {k:7s} son {md[0]:.3f}, DD {md[1]:.4f}, Sharpe0 {md[2]:.5f}, emir {md[4]:.0f}, ücret {md[5]:.3f}; masrafsız brüt {md[6]:.5f}")
    ok = np.ones(20, bool)
    for ref in ("al-tut", "rv"):
        dl = R["cuma"] - R[ref]; g = (dl[:, 0] > tol) & (dl[:, 1] >= -tol) & (dl[:, 2] > tol); ok &= g
        print(f"   cuma − {ref}: {int(g.sum())}/20, net son farkı medyanı {np.median(dl[:, 0]):+.3f} $, brüt farkı medyanı {np.median(dl[:, 6]):+.3f} $ (artı {int((dl[:, 6] > tol).sum())}/20)")
    print(f"   ortak {int(ok.sum())}/20")
