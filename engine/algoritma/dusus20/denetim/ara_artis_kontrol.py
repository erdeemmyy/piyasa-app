"""#21 risk21ay bağımsız tekrarı: ilk alarm bloğunun ortasındaki ara hedef ARTIŞINI (a < 0,5 → 1 − a) ertele, azaltımlar ve ilk tahsis aynen.
Bastırma HESAP İÇİNDE yapılır: ara gün hesabın j. kararıysa (1 ≤ j ≤ L−1) ağırlık j…j+9 = j−1. karar ağırlığı, j'de dengeleme yok.
j = 0 (hesap ara günde açılıyor) ya da ara gün hesaptan önceyse hesabın ilk tahsisi değişmez (başlangıç etkisi; "küresel" bastırmayla farkı sayılır).
Kollar: sıralı, artış yok, azaltım yok, ikisi de yok; al-tut. Hesaplar yillik_hesap_kontrol ile aynı (200, örtüşen), 1,50 $ + %0,1.
Ölçüt (üçüncü taraf): artış yok, 2020 hariç ≥6/9 yılda medyan son > sıralı VE > al-tut VE DD ≥ sıralı, VE 2020 medyan DD sıralıdan derin değil.
Sonradan tanı: 2016 sonrası her artış olayı için taze 500 $, blok t … t+22 (23 fiyat): sıralı − artış ertelenmiş son değer.
Çalıştır: python3 -I ara_artis_kontrol.py yahoo.csv > ../sonuc/ara_artis.txt"""
import os, io, sys, runpy, contextlib
import numpy as np

BURA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURA)

with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    M = runpy.run_path(os.path.join(BURA, "yillik_hesap_kontrol.py"), run_name="yillik")
    Y = runpy.run_path(os.path.join(BURA, "yavas_kural_kontrol.py"), run_name="yavas")
defter, olc, W, DG, ILK, pencere, tarih, veri, L, B = (M[k] for k in ("defter", "olc", "W", "DG", "ILK", "pencere", "tarih", "veri", "L", "B"))
h500 = Y["hesap500_genel"]
ARA = [t + 10 for t in ILK if t + 10 < len(tarih)]
YON = {m: int(np.sign(W[m] - W[m - 1])) for m in ARA}
KOL = {"sıralı": (), "artış yok": (1,), "azaltım yok": (-1,), "ikisi yok": (1, -1)}


def bastir(i, yonler):
    w, dg = W[i:i + L].copy(), np.r_[DG[i:i + L], False]
    for m in ARA:
        j = m - i
        if 1 <= j <= L - 1 and YON[m] in yonler:
            w[j:j + 10] = w[j - 1]; dg[j] = False
    return w, dg


def test():
    w, dg = bastir(ARA[0] - 1, (1, -1)) if YON[ARA[0]] else (None, None)
    assert w is None or (w[1:11] == w[0]).all() and not dg[1]
    w0, _ = bastir(ARA[0], (1, -1)); assert np.array_equal(w0[:10], W[ARA[0]:ARA[0] + 10])   # j = 0: ilk tahsis ve ikinci yarı aynen


test()
print("artış olayları (2016-25): " + ", ".join(f"{tarih[m]:%Y-%m-%d}" for m in ARA if tarih[m].year >= 2016 and YON[m] > 0))
print("azaltım olayları (2016-25): " + ", ".join(f"{tarih[m]:%Y-%m-%d}" for m in ARA if tarih[m].year >= 2016 and YON[m] < 0))
# başlangıç etkisi: hesap içi bastırma ile küresel bastırma (W'yi bütün seride değiştirmek) hangi hesaplarda ayrılıyor
fark = []
for y, i in pencere:
    for m in ARA:
        if YON[m] > 0 and i - 9 <= m <= i and m + 10 > i:        # ara gün hesap açılışında ya da açılıştan önceki 9 günde → ikinci yarı hesaba taşınıyor
            fark.append((tarih[i], tarih[m], m - i))
print(f"başlangıç etkisi: artış ara günü açılışta ya da önce olup ikinci yarısı hesaba taşınan hesap {len(fark)}/200 (bunlarda bastırma yok, ilk tahsis 1 − a): "
      + ", ".join(f"{a:%Y-%m-%d}(ara {b:%m-%d})" for a, b, _ in fark))
j16 = [(tarih[i], ARA_m - i) for y, i in pencere for ARA_m in ARA if tarih[ARA_m] == np.datetime64("2016-01-05") and 1 <= ARA_m - i <= L - 1]
print(f"2016-01-05 artışı (blok {tarih[[t for t in ILK if t + 10 == list(tarih).index(np.datetime64('2016-01-05'))][0]]:%Y-%m-%d}) hesap içinde bastırılan hesap: "
      + ", ".join(f"{a:%Y-%m-%d} j={j}" for a, j in j16))

for fon in ("RSP", "IWM"):
    s = veri[fon].dropna(); S = {k: [] for k in ("al-tut", *KOL)}; esle = 0
    for y, i in pencere:
        fiyat = s.loc[tarih[i:i + L + 2]].to_numpy()[1:]; hic = np.zeros(L + 1, bool)
        for k in S:
            ww, d_ = (np.ones(L), hic) if k == "al-tut" else bastir(i, KOL[k])
            nav, ag, em, uc = defter(fiyat, ww, d_); nk, ne = h500(fiyat, ww, d_); esle += abs(float(nk) - nav[-1]) < 1e-9 and ne == em
            o = olc(B.iloc[i:i + L + 2], nav, ag); S[k].append([o["son"], o["dd"], em, uc])
    A = {k: np.array(x) for k, x in S.items()}; yil = np.array([y for y, _ in pencere]); dis = yil != 2020
    print(f"\n#### {fon}: hesap500_genel ile aynı {esle}/1000")
    for k, a in A.items():
        print(f"{k:12s} 2020 hariç medyan son {np.median(a[dis, 0]):.3f} DD {np.median(a[dis, 1]):.4f} ücret {np.median(a[dis, 3]):.3f} | 2020 son {np.median(a[~dis, 0]):.3f} DD {np.median(a[~dis, 1]):.4f}")
    r, h = A["sıralı"], A["al-tut"]
    for k in ("artış yok", "azaltım yok"):
        x = A[k]; d = np.c_[x[:, 0] - r[:, 0], x[:, 0] - h[:, 0], x[:, 1] - r[:, 1], x[:, 3] - r[:, 3]]
        ym = np.array([np.median(d[yil == y], 0) for y in range(2016, 2026)])
        print(f"{k} − sıralı, yıl medyanı: son $ / son − al-tut $ / DD puan / ücret $")
        for y, v in zip(range(2016, 2026), ym):
            print(f"  {y}  " + " / ".join(f"{z:+9.3f}" for z in v))
        v = ym[np.arange(2016, 2026) != 2020]; a1, a2, a3 = v[:, 0] > 1e-9, v[:, 1] > 1e-9, v[:, 2] >= -1e-12
        print(f"  2020 hariç: sıralıyı geçen {a1.sum()}/9, al-tutu geçen {a2.sum()}/9, DD derin değil {a3.sum()}/9, ortak {(a1 & a2 & a3).sum()}/9; "
              f"eşit (son farkı 0) {int((np.abs(v[:, 0]) < 1e-9).sum())}/9; 2020 DD farkı {ym[4, 2]:+.3f}")
    a, b, c, t = (A[k][:, 0] for k in ("sıralı", "artış yok", "azaltım yok", "ikisi yok"))
    al, sat = (a - b + c - t) / 2, (a - c + b - t) / 2
    assert np.allclose(al + sat, a - t)
    print(f"ara artışı / azaltımı tutmanın ortalama katkısı (iki sıra ortalaması) $: 2020 hariç {al[dis].mean():+.4f} / {sat[dis].mean():+.4f}; 2020 {al[~dis].mean():+.4f} / {sat[~dis].mean():+.4f}")

print("\n#### Sonradan tanı: artış olayı başına taze 500 $, blok t … t+22; sıralı − artış ertelenmiş (RSP / IWM)")
art = {}
for m in ARA:
    if tarih[m].year < 2016 or YON[m] <= 0:
        continue
    t = m - 10; u = W[t:t + 21].copy(); reb = np.r_[DG[t:t + 21], False]
    assert u[20] == 1.0
    u2 = u.copy(); u2[10:20] = u[9]; reb2 = reb.copy(); reb2[10] = False
    g = []
    for fon in ("RSP", "IWM"):
        x = veri[fon].loc[tarih[t:t + 23]].to_numpy()[1:]
        g.append(round(defter(x, u, reb)[0][-1] - defter(x, u2, reb2)[0][-1], 2))
    art[tarih[m]] = g
    print(f"  {tarih[m]:%Y-%m-%d} (blok {tarih[t]:%Y-%m-%d}): {g[0]:+.2f} / {g[1]:+.2f}")
G = np.array(list(art.values()))
print(f"  artış olumlu: RSP {(G[:, 0] > 0).sum()}/{len(G)}, IWM {(G[:, 1] > 0).sum()}/{len(G)}")
