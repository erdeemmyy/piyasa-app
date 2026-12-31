"""#21 risk21bo bağımsız tekrarı: kuralın zamanlaması ortalama SPY payının ötesinde bir şey katıyor mu (FRB IFDP 817'den esinli varlık tabanlı ayrıştırma).
Kural: temiz günlerde p ≥ 0,20 → 20 seans yarım (#65 kurgusu), 500 $, 1,50 $ + %0,1, Decimal; gerçekleşen pay q·f/nav (beta_ayristirma_kontrol.defter_pay
ile aynı defter, burada kopyası; nav defter2 ile denetlenir). Statik eşi: ilk işlem gününde tek alım, sonuna kadar tut, son gün sat; adet (6 basamak)
gerçekleşen ortalama payı kuralınkini aşmayan en büyük adet (ikili arama). Elde tutulan aralık: getirisi 2020 ve 2022 dışında gerçekleşen günler;
yeniden eşleme: statik adet bu günlerdeki ortalama paya göre yeniden seçilir. Ölçüt (üçüncü taraf): tam, elde tutulan ve yeniden eşlenmiş log farkın
üçü de > 0 olan başlangıç ≥ 15/20. Zamanlama = ortalama (w_kural − w_statik)·r × 252 (brüt).
Çalıştır: python3 -I agirlik_esleme_kontrol.py yahoo.csv > ../sonuc/agirlik_esleme.txt"""
import os, io, sys, runpy, contextlib
import numpy as np
from decimal import Decimal as D, ROUND_DOWN, ROUND_HALF_EVEN

BURA = os.path.dirname(os.path.abspath(__file__))
sys.argv = sys.argv[:2]
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    S = runpy.run_path(os.path.join(BURA, "sektor_korelasyon_kontrol.py"), run_name="sektor")
Z, P, T, spy, defter2, kural_agirlik = S["Z"], S["P"], S["T"], S["spy"], S["defter2"], S["kural_agirlik"]
N = len(Z); FY = spy.loc[Z.index].to_numpy(); YIL = Z.index.year.to_numpy()
K = lambda v: v.quantize(D("0.01"), rounding=ROUND_HALF_EVEN)


def defter_pay(fiyat, w, sabit=D("1.50"), oran=D("0.001")):
    nakit, q = D(500), D(0); nav = [500.]; pay = []; eski = None
    for i in range(len(fiyat)):
        f = D(repr(float(fiyat[i]))); h = D(repr(float(w[i]))) if i < len(w) else D(0)
        if h != eski:
            fk = h * (nakit + q * f - sabit) - q * f; sg = 1 if fk > 0 else -1
            adet = (abs(fk) / (f * (1 + sg * oran * h))).quantize(D("0.000001"), rounding=ROUND_DOWN) * sg
            br = K(abs(adet) * f); nakit -= sg * br + K(sabit + oran * br); q += adet; eski = h
            assert nakit >= 0 and q >= 0
        v = nakit + q * f; nav.append(float(v)); pay.append(float(q * f / v))
    return np.array(nav), np.array(pay[:-1])


def statik(f, hedef, maske):
    """f: işlem fiyatları (ilk alım f[0], son satış f[-1]); dönüş nav (başta 500) ve pay (f[0]…f[-2])."""
    f0 = D(repr(float(f[0])))
    def al(u):
        q = D(u) / 10 ** 6; br = K(q * f0); return q, D(500) - br - K(D("1.50") + D("0.001") * br)
    def pay(u):
        q, n = al(u); v = float(q) * f[:-1]; return v / (v + float(n))
    lo, hi = 1, int(500e6 / f[0]) + 1
    while hi - lo > 1:
        m = (lo + hi) // 2; q, n = al(m)
        if n >= 0 and pay(m)[maske].mean() <= hedef: lo = m
        else: hi = m
    q, n = al(lo); assert n >= 0
    sat = K(q * D(repr(float(f[-1])))); son = n + sat - K(D("1.50") + D("0.001") * sat)
    nav = np.r_[500.0, float(q) * f[:-1] + float(n), float(son)]
    return nav, pay(lo)


for k in ("vix", "rv", "term", "credit", "breadth"):
    p = np.where(T, P[k], 0.0); G = []
    for j in range(20):
        n = N - j - 2; w = kural_agirlik(p[j:][:n] >= 0.2)[0]; f = FY[j:][1:]
        nav, wk = defter_pay(f, w); assert np.allclose(nav, defter2(f, w)[0], atol=1e-9)
        ry = YIL[j:][1:]                           # nav[i] (i ≥ 1) tarihi = gün j+i; getiri nav[i]/nav[i−1] gün j+i'de
        tut = ~np.isin(ry, [2020, 2022])           # nav[1:]'e hizalı
        wmask = tut[1:]                            # pay wk[i] (gün j+1+i kapanışında) getirisi gün j+2+i'de
        nb, ws = statik(f, wk.mean(), np.ones(len(wk), bool))
        na, wa = statik(f, wk[wmask].mean(), wmask)
        d0 = np.diff(np.log(nav / nb)); d1 = np.diff(np.log(nav / na))
        # nav[1] = ilk alım sonrası; nav dizisi 500, f[0]…f[-1] → getiriler nav[1:]/nav[:-1]; ilk getiri (alım maliyeti) gün j+1
        r = f[1:] / f[:-1] - 1
        G.append([d0.sum(), d0[tut].sum(), d1[tut].sum(), wk.mean(), wk[wmask].mean(), ws[wmask].mean(), 252 * np.mean((wk - ws) * r),
                  abs(wk.mean() - ws.mean()), nav[-1], nb[-1], np.expm1(d1[tut].sum())])
    G = np.array(G); md = np.median(G, 0)
    kaz = (G[:, :3] > 0).sum(0); ort = int((G[:, :3] > 0).all(1).sum())
    print(f"## {k}: medyan son kural {md[8]:.3f} $ / statik {md[9]:.3f} $; ortalama pay kural {md[3]:.7f}, eşleme hatası en çok {G[:, 7].max():.2e}")
    print(f"   medyan log fark tam {md[0]:+.7f}, 2020+2022 hariç {md[1]:+.7f}, yeniden eşlenmiş {md[2]:+.7f} (göreli {md[10]:+.7f}); zamanlama (yıllık brüt) {md[6]:+.7f}")
    print(f"   elde tutulan aralıkta ortalama pay: kural {md[4]:.7f}, ilk statik {md[5]:.7f}; kazanılan başlangıç tam/hariç/yeniden {kaz.tolist()}, üçü birden {ort}/20")
    if k == "rv": print(f"   RV ölçütü (≥15/20): {ort >= 15}")
