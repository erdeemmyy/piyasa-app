"""#21 risk21bn bağımsız tekrarı: 500 $ son değer farkının brüt / sabit ücret / 10 bp ayrıştırması (Barber-Odean: brüt ve net).
Sinyaller ve işlem günleri #71'den dondurulmuş (sektor_korelasyon_kontrol.py). Her kural ve başlangıç için ilk_alarm.defter2 dört ücret ayağıyla:
(sabit, oran) ∈ {(0,0) brüt, (0, %0,1), (1,50, 0), (1,50, %0,1) net}. Fark (taban − kural) = brüt + sabit + oran; iki faktörün etkisi
iki ekleme sırasının ortalaması (Shapley): sabit = ((S−B) + (N−O))/2, oran = ((O−B) + (N−S))/2.
Denetimler: brüt ayak sürtünmesiz "ağırlık değişimleri arası al-tut" çarpımıyla (1 $ içinde; kuruş ve 6 basamak yuvarlaması), net ayak #71 hesabıyla.
Ölçüt (üçüncü taraf): genişlik − korelasyonlu modelde net fark > 0 ve maliyet payı (net − brüt) > net/2 olan başlangıç ≥ 15/20.
Çalıştır: python3 -I maliyet_ayristirma_kontrol.py yahoo.csv > ../sonuc/maliyet_ayristirma.txt"""
import os, io, sys, runpy, contextlib
import numpy as np
from decimal import Decimal as D

BURA = os.path.dirname(os.path.abspath(__file__))
sys.argv = sys.argv[:2]
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    S = runpy.run_path(os.path.join(BURA, "sektor_korelasyon_kontrol.py"), run_name="sektor")
Z, P, T, spy, defter2, kural_agirlik, M = S["Z"], S["P"], S["T"], S["spy"], S["defter2"], S["kural_agirlik"], S["M"]
N = len(Z); FY = spy.loc[Z.index].to_numpy()
AYAK = [(D("0"), D("0")), (D("0"), D("0.001")), (D("1.50"), D("0")), (D("1.50"), D("0.001"))]


def ayaklar(p):
    R = []; E = []
    for j in range(20):
        n = N - j - 2; w = kural_agirlik(p[j:][:n] >= 0.2)[0]; f = FY[j:][1:]
        son = []
        for sb, orn in AYAK:
            nav, emir, uc = defter2(f, w, sb, orn); son.append(nav[-1]); E.append(emir)
        # sürtünmesiz: ağırlık sabitken getiri w·(f_k/f_k−1 − 1); son gün nakde
        ww = np.r_[w, 0.0]; deg = np.r_[0, np.flatnonzero(np.diff(ww)) + 1]; assert ww[deg[-1]] == 0 and deg[-1] == len(f) - 1
        ideal = 500 * np.prod([1 + ww[a] * (f[b] / f[a] - 1) for a, b in zip(deg[:-1], deg[1:])] or [1])
        assert abs(ideal - son[0]) < 1, (ideal, son[0])
        R.append(son)
    return np.array(R), E


KUR = ["vix", "rv", "term", "credit", "breadth", "sync", "hold"]; RES = {}; say = 0
for k in KUR:
    p = np.zeros(N) if k == "hold" else np.where(T, P[k], 0.0)
    RES[k], _ = ayaklar(p); say += RES[k].size
    print(f"{k:8s} medyan brüt / yalnız oran / yalnız sabit / net: " + " / ".join(f"{v:.3f}" for v in np.median(RES[k], 0)))
print(f"son değer sayısı: {say} (7 kural × 20 başlangıç × 4 ayak)")
for taban, k in (("breadth", "sync"), ("vix", "term"), ("vix", "credit"), ("vix", "breadth"), ("hold", "vix"), ("hold", "rv")):
    B_, O_, S_, N_ = (RES[taban] - RES[k]).T
    sabit = ((S_ - B_) + (N_ - O_)) / 2; oran = ((O_ - B_) + (N_ - S_)) / 2
    assert np.allclose(B_ + sabit + oran, N_, atol=1e-9)
    cogun = (N_ > 0) & ((N_ - B_) > N_ / 2)
    print(f"{taban} − {k}: ortalama brüt {B_.mean():+.4f}, sabit {sabit.mean():+.4f}, oran {oran.mean():+.4f}, net {N_.mean():+.4f}; "
          f"brüt>0 {int((B_ > 0).sum())}/20, net>0 {int((N_ > 0).sum())}/20, maliyet çoğunluğu {int(cogun.sum())}/20; net aralık {N_.min():.2f} … {N_.max():.2f}")
