"""#21 risk21ag bağımsız tekrarı: masrafsız zamanlama katkısını yıllar arası ve yıl içi bileşenlere ayırma (SONRADAN TANI, işlem kuralı değil).
Çift: w(t−1) = t−1 kapanışında MASRAFSIZ defterdeki gerçekleşen SPY ağırlığı, r(t) = t−1 → t getirisi; yıl = t'nin yılı. N = tüm çiftler.
  toplam   = 25200 · Σ (w − w̄) r / N
  yıl içi  = 25200 · Σ_yıl Σ (w − w̄_yıl) r / N        yıllar arası = 25200 · Σ_yıl (w̄_yıl − w̄) Σ_yıl r / N  (toplam = ikisinin toplamı)
  RV − VIX yıl içi farkı; en etkili yıl çıkınca: 25200 · min_yıl (A − a_yıl) / (N − n_yıl)  (a_yıl = o yılın yıl içi toplam farkı)
Ağırlık düzeyi (istenen ek): yıl içi kovaryans ağırlığa sabit eklemekten etkilenmez, ölçekle orantılı değişir. Düzey etkisini ayırmak için
RV'nin hedefleri (1 / 0,5) her başlangıçta c = VIX ort. hedef / RV ort. hedef ile ölçeklenip aynı defterde yeniden işlenir (kaldıraç yok),
böylece iki kural aynı ortalama hedefte karşılaştırılır.
Ölçüt (üçüncü taraf ön tanımı): en etkili yıl çıkınca yıl içi fark > 0 VE brüt ve net son bakiye RV > VIX, aynı ≥15/20 başlangıç.
Çalıştır: python3 -I yil_ici_kontrol.py yahoo.csv > ../sonuc/yil_ici.txt"""
import os, io, sys, runpy, contextlib
import numpy as np
from decimal import Decimal as D, ROUND_DOWN, ROUND_HALF_EVEN

BURA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURA)
from ilk_alarm_kural import kural_agirlik

with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    M = runpy.run_path(os.path.join(BURA, "ilk_alarm.py"), run_name="ilk_alarm")
spy, R, Zg, defter2 = M["spy"], M["R"], M["Zg"], M["defter2"]
K = lambda v: v.quantize(D("0.01"), rounding=ROUND_HALF_EVEN)


def masrafsiz(fiyat, w):
    """defter2 ile aynı emir mantığı, masraf 0; gün sonu ağırlıklarını da döndürür."""
    nakit, q = D(500), D(0); nav = [500.]; agr = [0.]; eski = None
    for i in range(len(fiyat)):
        f = D(repr(float(fiyat[i]))); h = D(repr(float(w[i]))) if i < len(w) else D(0)
        if h != eski:
            fk = h * (nakit + q * f) - q * f
            adet = (abs(fk) / f).quantize(D("0.000001"), rounding=ROUND_DOWN) * (1 if fk > 0 else -1)
            nakit -= K(adet * f) if adet >= 0 else -K(-adet * f); q += adet; eski = h
        v = nakit + q * f; nav.append(float(v)); agr.append(float(q * f / v))
    return np.array(nav), np.array(agr)


def ayir(w, r, yil):
    N = len(r); top = 25200 * np.mean((w - w.mean()) * r)
    yy = np.unique(yil); a = np.array([((w[yil == t] - w[yil == t].mean()) * r[yil == t]).sum() for t in yy]); n = np.array([(yil == t).sum() for t in yy])
    ara = 25200 * sum((w[yil == t].mean() - w.mean()) * r[yil == t].sum() for t in yy) / N
    ic = 25200 * a.sum() / N
    if not np.isclose(top, ic + ara):
        raise RuntimeError("ayrıştırma")
    return top, ic, ara, a, n, yy


sat = {k: [] for k in ("vix", "rv", "rv@vix")}; fark = []
for j in range(20):
    Zj = Zg.iloc[j:]; fiyat = spy.loc[Zj.index].to_numpy()[1:]; n = len(fiyat) - 1
    p = spy.loc[Zj.index]; r = (p / p.shift(1) - 1).iloc[2:].to_numpy(); yil = Zj.index[2:].year.to_numpy()
    W = {k: kural_agirlik(R[k].loc[Zj.index].to_numpy()[:n])[0] for k in ("vix", "rv")}
    W["rv@vix"] = np.round(W["rv"] * (W["vix"].mean() / W["rv"].mean()), 6)          # RV hedefleri VIX ortalama hedefine ölçekli
    A = {}
    for k, w in W.items():
        brut, agr = masrafsiz(fiyat, w); net = defter2(fiyat, w)[0]
        top, ic, ara, a, nn, yy = ayir(agr[1:-1], r, yil); A[k] = (a, nn)
        sat[k].append([brut[-1], net[-1], 100 * agr[1:-1].mean(), 100 * w.mean(), top, ic, ara])
    for k2 in ("rv", "rv@vix"):
        a = A[k2][0] - A["vix"][0]; nn = A["vix"][1]; Nt = nn.sum()
        tek = 25200 * (a.sum() - a) / (Nt - nn)                                         # her yıl teker teker çıkınca
        fark.append((k2, 25200 * a.sum() / Nt, tek.min(), int((a > 0).sum()), 100 * a, tek, int(yy[tek.argmin()])))
x = {k: np.array(v) for k, v in sat.items()}
print("20 başlangıç medyanı: brüt son $ / net son $ / ort. brüt ağırlık % / ort. hedef % / toplam / yıl içi / yıllar arası (puan/yıl)")
for k, v in x.items():
    m = np.median(v, axis=0); print(f"   {k:7s} {m[0]:9.3f} / {m[1]:9.3f} / {m[2]:7.3f} / {m[3]:7.3f} / {m[4]:+8.4f} / {m[5]:+8.4f} / {m[6]:+8.4f}")
for k2 in ("rv", "rv@vix"):
    f = [z for z in fark if z[0] == k2]; ic = np.array([z[1] for z in f]); en = np.array([z[2] for z in f]); tum = np.concatenate([z[5] for z in f]); hy = [z[6] for z in f]; art = np.array([z[3] for z in f])
    yk = np.median(np.array([z[4] for z in f]), axis=0)
    d = x[k2] - x["vix"]; ok = (d[:, 0] > 0) & (d[:, 1] > 0) & (en > 0)
    print(f"\n{k2} − vix: yıl içi fark medyan {np.median(ic):+.4f} puan; en etkili yıl çıkınca medyan {np.median(en):+.4f} (aralık {en.min():+.4f} … {en.max():+.4f}); "
          f"artı yıl {np.median(art):g}/10")
    print(f"   en küçük farklar (başlangıç başına 1, 20 sonuç) aralığı {en.min():+.4f} … {en.max():+.4f}; yılların teker teker çıktığı tüm {len(tum)} sonucun aralığı "
          f"{tum.min():+.4f} … {tum.max():+.4f}; en küçük farkı veren çıkarılan yıl: {dict(sorted({y: hy.count(y) for y in set(hy)}.items()))}")
    print(f"   yıl katkıları (Σ, %, medyan) 2016-25: {', '.join(f'{v:+.3f}' for v in yk)}")
    print(f"   brüt fark medyan {np.median(d[:, 0]):+.3f} $, net fark {np.median(d[:, 1]):+.3f} $, kaçınılan masraf {np.median(d[:, 1] - d[:, 0]):+.3f} $; "
          f"ölçüt (yıl çıkınca > 0 VE brüt > 0 VE net > 0): {int(ok.sum())}/20")
