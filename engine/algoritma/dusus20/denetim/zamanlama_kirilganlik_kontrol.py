"""#21 risk21aa bağımsız tekrarı: günlük RV kuralının brüt zamanlama katkısı birkaç güne mi dayanıyor?
GERİYE DÖNÜK TANI: gerçekleşmiş ağırlık ve emirler sabit tutulur, yeni işlem yapılmaz; tahmin ya da işlem kuralı değildir.
Tarih hizası (açık): w(t-1) = t-1 günü kapanışındaki gerçekleşen SPY ağırlığı; r(t) = SPY'nin t-1 → t kapanış getirisi; çift t tarihiyle
anılır. Çiftler Zj gün 2 … son gün (son gün tasfiye günü olduğundan ağırlığı dışarıda).
Zamanlama = 252 × 100 × Cov(w, r) (ddof 0), her silmeden sonra KALAN çiftlerde ağırlık ortalaması yeniden hesaplanarak.
Silmeler: en kötü 10 getiri, en iyi 10 getiri, ikisi birlikte (değer sırası, kararlı); her bitişik 20 çift (tek tek, döngüyle).
Servet farkı: 100 × Σ [log(nav_RV(t)/nav_RV(t-1)) − log(nav_yıllık(t)/nav_yıllık(t-1))]; ilk gün (giriş ücreti) hiç silinmez.
Ölçüt (üçüncü taraf ön tanımı): kuyruklar birlikte silinince VE en kötü 20'lik blok silinince zamanlama > 0, aynı başlangıçlarda ≥15/20.
Çalıştır: python3 -I zamanlama_kirilganlik_kontrol.py yahoo.csv > ../sonuc/zamanlama_kirilganlik.txt"""
import os, io, sys, runpy, contextlib
import numpy as np

BURA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURA)
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    M = runpy.run_path(os.path.join(BURA, "rv_sabit_kontrol.py"), run_name="rv_sabit")
spy, R, Zg, defter, HEDEF, kural_agirlik = M["spy"], M["R"], M["Zg"], M["defter"], M["HEDEF"], M["kural_agirlik"]
B = 20


def zam(w, r):
    return 25200 * np.mean((w - w.mean()) * r)


def yol(Zj):
    fiyat = spy.loc[Zj.index].to_numpy()[1:]; n = len(fiyat) - 1
    yil = Zj.index.year.to_numpy(); yeni = np.r_[False, yil[1:] != yil[:-1]][1:]
    wr = kural_agirlik(R["rv"].loc[Zj.index].to_numpy()[:n])[0]
    nav_r, agr_r, _, _ = defter(fiyat, wr, np.zeros(n + 1, bool))
    nav_y, _, _, _ = defter(fiyat, np.full(n, HEDEF), yeni)
    p = spy.loc[Zj.index]
    r = (p / p.shift(1) - 1).iloc[2:]                 # r(t), t = Zj gün 2 … son
    w = agr_r[1:-1]                                   # agr[i] = gün i kapanışı ağırlığı → gün 1 … son-1
    if len(w) != len(r):
        raise RuntimeError("hiza")
    lg = np.log(nav_r[1:] / nav_r[:-1]) - np.log(nav_y[1:] / nav_y[:-1])   # lg[0]: gün 0→1 (giriş), lg[i]: gün i → i+1
    return w, r.to_numpy(), r.index, lg


def kos(bas, bit, ad):
    Zp = Zg.loc[bas:bit]; sat = []; pen = []
    for j in range(20):
        w, r, tar, lg = yol(Zp.iloc[j:])
        sira = np.argsort(r, kind="stable"); m = len(r)
        tut = {"kotu10": np.ones(m, bool), "iyi10": np.ones(m, bool), "ikisi": np.ones(m, bool)}
        tut["kotu10"][sira[:10]] = False; tut["iyi10"][sira[-10:]] = False; tut["ikisi"][sira[:10]] = False; tut["ikisi"][sira[-10:]] = False
        bl = np.empty(m - B + 1); ng = np.empty(m - B + 1); hepsi = np.ones(m, bool)
        lr = lg[1:]                                    # lr[k] ↔ r[k] (gün k+1 → k+2, tarih tar[k])
        for i in range(m - B + 1):
            k = hepsi.copy(); k[i:i + B] = False
            bl[i] = zam(w[k], r[k]); ng[i] = 100 * (lg[0] + lr[k].sum())
        i = int(np.argmin(bl))
        sat.append([zam(w, r), zam(w[tut["kotu10"]], r[tut["kotu10"]]), zam(w[tut["iyi10"]], r[tut["iyi10"]]),
                    zam(w[tut["ikisi"]], r[tut["ikisi"]]), bl[i], int((bl <= 0).sum()), 100 * lg.sum(), ng[i], ng.min(),
                    100 * (lg[0] + lr[tut["ikisi"]].sum())])
        pen.append((tar[i].strftime("%Y-%m-%d"), tar[i + B - 1].strftime("%Y-%m-%d")))
    x = np.array(sat)
    ad_ = ["tam", "kötü10 yok", "iyi10 yok", "ikisi yok", "en kötü blok yok", "işaret çeviren blok", "servet farkı",
           "o blok yok servet", "en düşük servet", "ikisi yok servet"]
    print(f"\n== {ad}: 20 başlangıç ==")
    for k, a in enumerate(ad_):
        print(f"   {a:20s} medyan {np.median(x[:, k]):+10.5f}   artı {int((x[:, k] > 0).sum()):2d}/20   aralık {x[:, k].min():+.3f} … {x[:, k].max():+.3f}")
    ok = int(((x[:, 3] > 0) & (x[:, 4] > 0)).sum())
    print(f"   en kötü blok(lar): {sorted(set(pen))}")
    print(f"   ölçüt (kuyruklar birlikte silinince VE en kötü blok silinince > 0): {ok}/20 → {'GEÇTİ' if ok >= 15 else 'geçmedi'}")


for a, b, ad in (("2016-01-01", "2025-12-31", "2016-25"), ("2016-01-01", "2020-12-31", "2016-20 ayrı 500 $"),
                 ("2021-01-01", "2025-12-31", "2021-25 ayrı 500 $")):
    kos(a, b, ad)
