"""#21 risk21bz (#84) bağımsız tekrarı: RV yarım dönemlerinde nakit 91 günlük bonoya konsaydı faiz iki ek emrin maliyetini karşılar mıydı?
Her yarım dönemde defterdeki nakit (dönem boyunca sabit) dönem başı dolumunda bonoya girer, dönem sonu dolumunda çıkar. Bono: karar gününden
önceki seansın ^IRX iskonto oranı r, dönem boyunca sabit; getiri = fiyat(91 − gün) / fiyat(91) − 1, fiyat(n) = 1 − r·n/360. Emir: 1,50 $ + %0,1
(makassız durumda yalnız 2 × 1,50 $). Defter, fonların gideri, vergi, gerçek BIL/SGOV fiyatı yok. Ölçüt (üçüncü taraf): dönemler toplamı net fark > 0
≥ 15/20 başlangıç, 2019-22 ve 2023-25. 2026 tanı.
Çalıştır: python3 -I nakit_faiz_kontrol.py yahoo.csv > ../sonuc/nakit_faiz.txt"""
import os, io, sys, runpy, contextlib
import numpy as np, pandas as pd

BURA = os.path.dirname(os.path.abspath(__file__))
sys.argv = sys.argv[:2]
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    Y = runpy.run_path(os.path.join(BURA, "yil2026_kontrol.py"), run_name="y26")
Z, H, Th, spy, defter2, kural_agirlik, Pt, DP = (Y[a] for a in "Z H Th spy defter2 kural_agirlik Pt DP".split())
irx = Y["A"]["d"]["^IRX"] / 100
T = pd.concat([pd.DataFrame({"fiyat": spy.loc[H.index], "temiz": Th, "prv": Pt[("L", "rv")].loc[H.index]}, index=H.index), Z[["fiyat", "temiz", "prv"]]])


def bono(nakit, gun, r):
    fy = lambda n: 1 - r * n / 360
    getiri = fy(91 - gun) / fy(91) - 1
    tutar = (nakit - 1.5) / 1.001                             # alım: tutar + 1,50 + %0,1 · tutar = nakit
    net = tutar * (1 + getiri) * 0.999 - 1.5 - nakit          # satış sonrası nakde göre fark
    return 100 * getiri, net, (nakit - 1.5) * getiri - 3.0    # makassız: yalnız sabit ücretler


assert bono(250, 28, 0.0)[2] == -3.0
for a_, b_ in (("2019", "2022"), ("2023", "2025"), ("2026", "2026")):
    t = T.loc[a_:b_]; S = []; print(f"{a_}-{b_}")
    for j in range(20):
        b = t.iloc[j:]; m = len(b) - 2; F = b.fiyat.to_numpy()[1:]; ix = b.index
        w = kural_agirlik((b.temiz & (b.prv >= 0.2)).to_numpy()[:m])[0]; nav, pay = DP(F, w)
        assert np.allclose(nav, defter2(F, w)[0], atol=1e-9)
        s = w == 0.5; top = np.zeros(2)
        for bs, bt in np.flatnonzero(np.diff(np.r_[False, s, False])).reshape(-1, 2):
            nk = nav[bs + 1:bt + 1] * (1 - pay[bs:bt]); nakit = round(float(nk[0]), 2); assert np.allclose(nk, nakit, atol=1e-6)
            gun = (ix[bt + 1] - ix[bs + 1]).days; r = float(irx.shift(1).loc[ix[bs]]); g, net, mk = bono(nakit, gun, r); top += [net, mk]
            if j == 0: print(f"   {ix[bs + 1].date()}: {gun} gün, nakit {nakit:.2f} $, oran (önceki seans) %{100 * r:.3f}, bono getirisi %{g:.5f}, net {net:+.5f} $, makassız {mk:+.5f} $")
        S.append(top)
    S = np.array(S)
    print(f"   dönem toplamı medyanı: net {np.median(S[:, 0]):+.5f} $, makassız {np.median(S[:, 1]):+.5f} $; > 0 olan başlangıç {int((S[:, 0] > 0).sum())}/20, makassız {int((S[:, 1] > 0).sum())}/20")
