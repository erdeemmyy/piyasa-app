"""#21 risk21bj bağımsız tekrarı: kayan 252 seanslık blok silme (Giacomini-Rossi'den esinli yerel kıyas; onların testi değil).
Olasılıklar ve bayraklar negatif_pay_kontrol.py'den (dondurulmuş #67; yeniden eğitim yok). Sınama günleri 2019-25 (1760).
Blok b = [lo, lo+252) için puanlamadan çıkan kararlar: konumu t olan karar, etiket penceresi t+1…t+21 bloğa değiyorsa (t+21 ≥ lo ve t < lo+252);
kendi tanımımız t ∈ [lo−21, lo+252) ile denetlenir (pencere tarihleri X.bit'ten). Puan her blok için tümleyende doğrudan (döngüyle) hesaplanır.
Getiri: her başlangıçta defter2 nav'ından günlük log getiri; blok içindeki günlerin (lo…lo+251 gününde gerçekleşen getiriler) katkısı çıkarılır,
kalan log fark (aday − RV) 20 başlangıcın medyanı. Yıl silme: o yıla değen kararlar puandan, o yılın günleri getiriden çıkar.
Çalıştır: python3 -I blok_silme_kontrol.py yahoo.csv > ../sonuc/blok_silme.txt"""
import os, io, sys, runpy, contextlib
import numpy as np, pandas as pd

BURA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURA)
from ilk_alarm_kural import kural_agirlik

sys.argv = sys.argv[:2]
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    N_ = runpy.run_path(os.path.join(BURA, "negatif_pay_kontrol.py"), run_name="negatif_pay")
Z, X, defter2 = N_["Z"], N_["X"], N_["defter2"]
N = len(Z); assert N == 1760 and Z.y.sum() == 287
MOD = ["vix", "rv", "term", "credit", "breadth", "neg"]; P = {k: Z["p" + k].to_numpy() for k in MOD}; Y = Z.y.to_numpy()
assert ((Z.pneg >= 0.2) != (Z.prv >= 0.2))[Z.temiz].sum() == 14
bit = X.bit.loc[Z.index].to_numpy(); gun = Z.index.to_numpy()
LO = np.arange(N - 251); HI = LO + 252; B = len(LO)


def puan(p, y):
    e = p - y; return np.mean(e ** 2), sum(abs(e[np.floor(10 * p) == j].sum()) for j in range(10)) / len(y)


# hangi kararlar bloğa değiyor: etiket penceresi (t+1 … bit) ile blok tarihleri kesişir mi
sil = np.zeros((B, N), bool)
for b in range(B):
    bas, son = gun[LO[b]], gun[HI[b] - 1]
    sil[b] = (bit >= bas) & (gun <= son)
    t = np.arange(N); assert np.array_equal(sil[b], (t >= max(0, LO[b] - 21)) & (t < HI[b]))
SC = {k: np.array([puan(P[k][~sil[b]], Y[~sil[b]]) for b in range(B)]) for k in MOD}
print(f"blok sayısı {B}; her blokta çıkan karar 252 + {int(sil[100].sum()) - 252} (ilk 21 blokta daha az: {[int(sil[b].sum()) - 252 for b in (0, 10, 20, 21)]})")


def loggetiri(p):
    L = np.zeros((N, 20))
    for j in range(20):
        n = N - j - 2; w = kural_agirlik(p[j:][:n] >= 0.2)[0]
        nav = defter2(Z.fiyat.to_numpy()[j:][1:], w)[0]; assert len(nav) == N - j
        L[j + 1:, j] = np.diff(np.log(nav))
    return L


LG = {k: loggetiri(np.where(Z.temiz, P[k], 0.0)) for k in MOD}
for k in MOD:
    print(f"   {k:8s} medyan son {np.median(500 * np.exp(LG[k].sum(0))):.3f} $")
tarih = lambda b: f"{pd.Timestamp(gun[LO[b]]).date()}..{pd.Timestamp(gun[HI[b] - 1]).date()}"
for k in ("term", "credit", "breadth", "neg"):
    for ref in ("vix", "rv"):
        m = SC[k] - SC[ref]; iyi = m < 0
        kal = np.array([np.median((LG[k] - LG[ref])[np.r_[0:LO[b], HI[b]:N]].sum(0)) for b in range(B)])
        print(f"{k} − {ref}: Brier iyi {iyi[:, 0].sum()}/{B}, ECE10 iyi {iyi[:, 1].sum()}, ikisi {iyi.all(1).sum()}; Brier farkı {m[:, 0].min():+.7f} … {m[:, 0].max():+.7f} "
              f"(en kötü silme {tarih(m[:, 0].argmax())}); kalan log fark > 0: {(kal > 0).sum()}, aralık {kal.min():+.6f} … {kal.max():+.6f}")
        if (k, ref) == ("neg", "rv"):
            print(f"   pozitif kalan log farklı bloklar: {[tarih(b) for b in np.flatnonzero(kal > 0)]}")
print("ortak koşul (iki kıyasta da Brier ve ECE10 her silmede iyi): " + ", ".join(
    f"{k} {int(((SC[k] - SC['vix'] < 0).all(1) & (SC[k] - SC['rv'] < 0).all(1)).sum())}/{B}" for k in ("term", "credit", "breadth", "neg")))
print("yıl silme (neg − RV): Brier, ECE10, kalan medyan log fark; ayrıca başlangıç başına kalan log farkın aralığı")
for y in range(2019, 2026):
    yil = pd.DatetimeIndex(gun).year == y; i0 = np.flatnonzero(yil)[0]
    k = ~((bit >= gun[i0]) & (gun <= gun[np.flatnonzero(yil)[-1]]))
    a, r = puan(P["neg"][k], Y[k]), puan(P["rv"][k], Y[k]); d = (LG["neg"] - LG["rv"])[~yil].sum(0)
    print(f"   {y}: {a[0] - r[0]:+.7f} {a[1] - r[1]:+.7f} {np.median(d):+.6f}  (min {d.min():+.6f}, maks {d.max():+.6f}; medyana eşit başlangıç {int(np.isclose(d, np.median(d)).sum())})")
