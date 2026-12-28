"""#21 risk21al bağımsız tekrarı: döngü DIŞI günlerde RV − taban log farkının bileşenleri (SONRADAN SEÇİLMİŞ TARİH, TANI).
Her yolda günlük log getiri tam olarak üçe ayrılır (Decimal defter yeniden oynatılarak):
  log(nav[i+1]/nav[i]) = log(1 + x_i·y_i) + yuvarlama_{i+1} + masraf_{i+1}
  x_i = gün i kapanışında emirden SONRA tutulan SPY ağırlığı (q·p_i / nav_i), y_i = p_{i+1}/p_i − 1;
  gün i+1 kapanış emrinin ücreti ve kuruş yuvarlaması r(i)'ye (i → i+1) yazılır.
Döngü dışı küme (dongu_disi_kontrol ile aynı, r(0) giriş günü yalnız masraf taşır, ağırlık kısmından çıkarılır):
  ağırlık = x̄·Σy, zamanlama = Σ(x − x̄)·y, bileşik = Σ[log(1+xy) − xy], masraf = Σ log((orta − ücret)/orta),
  yuvarlama = Σ log(orta/önce), orta = önce + adet·p − K(adet·p).
RV − taban farkı her yolda log cinsinden toplanır, sonra o yolun expm1(fark)/fark çarpanıyla yüzdeye çevrilir (toplamsallık korunur).
Baskın: fark < 0 ve ağırlık bileşeni < fark/2. Çalıştır: python3 -I dongu_disi_bilesen_kontrol.py yahoo.csv > ../sonuc/dongu_disi_bilesen.txt"""
import os, io, sys, runpy, contextlib
from decimal import Decimal as D, ROUND_DOWN
import numpy as np

BURA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURA)
from ilk_alarm_kural import kural_agirlik

with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    M = runpy.run_path(os.path.join(BURA, "dongu_kontrol.py"), run_name="dongu")
spy, R, Zg, dongu, derin, defter = M["spy"], M["R"], M["Zg"], M["dongu"], M["derin"], M["defter"]
RS = M["M"]; HEDEF, SABIT, ORAN, K = RS["HEDEF"], RS["SABIT"], RS["ORAN"], RS["K"]
tarih = spy.index; g0 = tarih.get_loc(Zg.index[0])


def oynat(fiyat, w, dengele):
    """defter ile aynı kurallar; ek olarak her gün emir öncesi değer, kuruş yuvarlaması ve ücret ayrı tutulur.
    Dönüş: nav (len fiyat + 1), x (r(i) boyunca tutulan ağırlık), yuv, mas (r(i)'ye yazılan log terimler)."""
    nakit, q = D(500), D(0); nav = [D(500)]; eski = None; n = len(w); L = len(fiyat)
    yuv = np.zeros(L); mas = np.zeros(L); x = np.zeros(L)
    for k in range(L):
        f = D(repr(float(fiyat[k]))); son = k == n
        h = D(0) if son else D(repr(float(w[k])))
        once = nakit + q * f
        if son or h != eski or dengele[k]:
            fk = h * (once - SABIT) - q * f; sg = 1 if fk > 0 else -1
            adet = (abs(fk) / (f * (1 + sg * ORAN * h))).quantize(D("0.000001"), rounding=ROUND_DOWN) * sg
            if son:
                adet = -q
            br = K(abs(adet) * f); u = K(SABIT + ORAN * br)
            if br > u or son:
                orta = once + adet * f - sg * br                       # yalnız kuruş yuvarlaması
                yuv[k] = np.log(float(orta / once)); mas[k] = np.log(float((orta - u) / orta))
                nakit -= sg * br + u; q += adet
            elif eski is None:
                raise RuntimeError("ilk emir brüt ≤ ücret")
            eski = h
            if nakit < 0 or q < 0:
                raise RuntimeError("eksi bakiye")
        v = nakit + q * f; nav.append(v)
        if k + 1 < L:
            x[k + 1] = float(q * f / v)                                 # fiyat[k] = gün k+1; r(k+1) boyunca tutulur
    navf = np.array([float(v) for v in nav])                            # nav[i] = Zj gün i kapanışı
    y = np.r_[0.0, fiyat[1:] / fiyat[:-1] - 1]                          # r(i) için SPY getirisi; r(0) giriş, y yok
    lr = np.log(navf[1:] / navf[:-1])
    if np.abs(lr - (np.log1p(x * y) + yuv + mas)).max() > 1e-12:
        raise RuntimeError("log köprüsü tutmuyor")
    return navf, x, y, yuv, mas


def bilesen(x, y, yuv, mas, maske):
    m = maske.copy(); m[0] = False                                      # giriş getirisi: ağırlık 0, yalnız masraf
    xa, ya = x[m], y[m]; xo = xa.mean()
    par = np.array([xo * ya.sum(), ((xa - xo) * ya).sum(), (np.log1p(xa * ya) - xa * ya).sum(), mas[maske].sum(), yuv[maske].sum()])
    return par, xo


TAB = ("al-tut", "yıllık", "sabit-tut", "vix")
F = {k: [] for k in TAB}; G = {k: [] for k in TAB}; esle = 0; enfazla = 0.0
for j in range(20):
    Zj = Zg.iloc[j:]; fiyat = spy.loc[Zj.index].to_numpy()[1:]; n = len(fiyat) - 1
    yil = Zj.index.year.to_numpy(); yeni = np.r_[False, yil[1:] != yil[:-1]][1:]; hic = np.zeros(n + 1, bool)
    W = {"rv": (kural_agirlik(R["rv"].loc[Zj.index].to_numpy()[:n])[0], hic), "vix": (kural_agirlik(R["vix"].loc[Zj.index].to_numpy()[:n])[0], hic),
         "yıllık": (np.full(n, HEDEF), yeni), "sabit-tut": (np.full(n, HEDEF), hic), "al-tut": (np.ones(n), hic)}
    dis = np.ones(n + 1, bool)
    for a, d, b in dongu:
        dis[a - g0 - j:b - g0 - j] = False
    S = {}
    for k, (w, dg) in W.items():
        navf, x, y, yuv, mas = oynat(fiyat, w, dg)
        ref = defter(fiyat, w, dg)[0]
        if not np.array_equal(navf, ref):
            raise RuntimeError(f"günlük bakiye defterle uyuşmuyor: {k} {j}")
        esle += 1
        par, xo = bilesen(x, y, yuv, mas, dis)
        net = np.log(navf[1:] / navf[:-1])[dis].sum()
        enfazla = max(enfazla, abs(par.sum() - net))
        S[k] = (par, net, xo)
    for k in TAB:
        fark = S["rv"][1] - S[k][1]; par = S["rv"][0] - S[k][0]
        F[k].append(np.r_[100 * par * np.expm1(fark) / fark, 100 * np.expm1(fark)]); G[k].append((fark, par[0], S["rv"][2] - S[k][2]))

print(f"günlük bakiye eşleşmesi: {esle}/100 defter, her gün aynı (Decimal'den float'a, tam eşitlik); bileşen toplamı − net log en fazla {enfazla:.1e}")
ad = ("ağırlık", "zamanlama", "bileşik", "masraf", "yuvarlama", "toplam")
for k in TAB:
    a = np.array(F[k]); g = np.array(G[k])
    bas = int(((g[:, 0] < 0) & (g[:, 1] < g[:, 0] / 2)).sum())
    print(f"\nRV − {k}, döngü dışı (puan, 20 başlangıç): fark < 0 olan {int((g[:, 0] < 0).sum())}/20, ağırlık baskın {bas}/20, "
          f"ortalama ağırlık farkı medyanı {100 * np.median(g[:, 2]):+.4f} puan")
    print("   ortalama: " + ", ".join(f"{a_} {v:+.3f}" for a_, v in zip(ad, a.mean(0)[:6])))
    print("   medyan  : " + ", ".join(f"{a_} {v:+.3f}" for a_, v in zip(ad, np.median(a, 0)[:6])))
    print(f"   kontrol: bileşen toplamı = expm1(fark) her yolda, en büyük sapma {np.abs(a[:, :5].sum(1) - a[:, 5]).max():.1e}")
