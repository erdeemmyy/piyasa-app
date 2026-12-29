"""#21 risk21aw bağımsız tekrarı: yıllık hesaplarda (yillik_hesap_kontrol, 200 hesap) log getiri ayrıştırması, sıralı ve sabit kural − al-tut.
SONRADAN TANI. Ortalama ağırlık GERİYE DÖNÜK: hesap bitince gerçekleşen ağırlıkların ortalaması; kuralın önceden bildiği bir sayı değil.
Gerçekleşen ağırlık hedefin yanında fiyat sürüklenmesini (iki emir arasında payın kayması) ve adet yuvarlamasını da içerir.
Ücretsiz defter (SABIT = ORAN = 0): a[k] = k. işlemden SONRA hisse payı, g[k] = fiyat[k+1]/fiyat[k] − 1 (ertesi işlem fiyatına getiri).
  gerçek = Σ log(1 + a·g), ortalama = Σ log(1 + ā·g), zamanlama = gerçek − ortalama,
  yuvarlama = log(brüt son/500) − gerçek (emir günü kuruş yuvarlaması), maliyet = log(net son/500) − log(brüt son/500) (1,50 $ + %0,1).
Toplam: dört parçanın farkı = log(net kural / net al-tut). Hepsi ×100.
Hizalama denetimi: emir olmayan her günde nav[k+2] = nav[k+1]·(1 + a[k]·g[k]) (eşik 1e-12). Negatif kontrol: aynı bakiyeler ve aynı g[k] ile
  yalnız ağırlık bir gün kaydırılır (a[k-1]), eşik 1e-9. ZAYIF KONTROL: emirsiz günlerin yalnız ~%7,8'inde bozulur (RSP 10567, IWM 10507 /
  134847), çünkü iki emir arasında pay yalnız fiyat sürüklenmesiyle kayar; al-tutta nakit birkaç kuruş olduğundan hiç bozulmaz (0/45400).
Ölçüt (üçüncü taraf): 2020 hariç 9 yılın ≥6'sında yıl içi medyan zamanlama (sıralı − al-tut) > 0, iki fonda; 0 sayılmaz.
Çalıştır: python3 -I yillik_zamanlama_kontrol.py yahoo.csv > ../sonuc/yillik_zamanlama.txt"""
import os, io, sys, runpy, contextlib
from decimal import Decimal as D
import numpy as np

BURA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURA)

with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    M = runpy.run_path(os.path.join(BURA, "yillik_hesap_kontrol.py"), run_name="yillik")
defter, W, DG, WS, pencere, tarih, veri, L = M["defter"], M["W"], M["DG"], M["WS"], M["pencere"], M["tarih"], M["veri"], M["L"]
G = defter.__globals__
AD = ("ortalama", "zamanlama", "yuvarlama", "maliyet", "net")


def emir_gunleri(w, dg):
    n = len(w); e = np.zeros(n + 1, bool); e[0] = e[n] = True
    e[1:n] |= (w[1:] != w[:-1]) | dg[1:n]
    return e


def parcalar(fiyat, w, dg):
    G["SABIT"], G["ORAN"] = D(0), D(0)
    nav, agr, _, _ = defter(fiyat, w, dg)
    G["SABIT"], G["ORAN"] = D("1.50"), D("0.001")
    net = defter(fiyat, w, dg)[0][-1]
    a = agr[1:-1]; g = fiyat[1:] / fiyat[:-1] - 1                     # a[k] işlem k sonrası, g[k] fiyat k → k+1
    em = emir_gunleri(w, dg)[1:]                                       # em[k]: k+1. fiyatta emir
    tahmin = nav[1:-1] * (1 + a * g); ger = nav[2:]
    sap = np.abs(ger - tahmin) / ger
    kay = np.abs(ger[1:] - nav[2:-1] * (1 + a[:-1] * g[1:])) / ger[1:]   # negatif kontrol, k ≥ 1: nav[k+1] → nav[k+2] ve g[k] aynı, yalnız ağırlık a[k-1]
    hiz = (sap[~em] < 1e-12).all(), int((sap > 1e-12).sum()), int(em.sum()), int((kay[~em[1:]] > 1e-9).sum()), int((~em[1:]).sum())
    gercek = np.log1p(a * g).sum(); ort = np.log1p(a.mean() * g).sum(); brut = np.log(nav[-1] / 500); nt = np.log(net / 500)
    return np.array([ort, gercek - ort, brut - gercek, nt - brut, nt]), net, hiz


for fon in ("RSP", "IWM"):
    s = veri[fon].dropna(); P = {k: [] for k in ("al-tut", "sabit-kural", "sıralı")}; NET = {k: [] for k in P}; HZ = []
    for y, i in pencere:
        fiyat = s.loc[tarih[i:i + L + 2]].to_numpy()[1:]; hic = np.zeros(L + 1, bool)
        for k, w, dg in (("al-tut", np.ones(L), hic), ("sabit-kural", WS[i:i + L], hic), ("sıralı", W[i:i + L], np.r_[DG[i:i + L], False])):
            p, n, h = parcalar(fiyat, w, dg); P[k].append(p); NET[k].append(n); HZ.append(h)
    HZ = np.array(HZ)
    print(f"\n#### {fon}")
    print(f"hizalama: emirsiz günlerde nav = önceki nav·(1 + a·g) {int(HZ[:, 0].sum())}/{len(HZ)} defter; sapan gün toplamı {int(HZ[:, 1].sum())} "
          f"(hepsi emir günü; emir günü toplamı {int(HZ[:, 2].sum())}); yalnız ağırlık bir gün kaydırılınca (a[k-1]) tutmayan emirsiz gün {int(HZ[:, 3].sum())}/{int(HZ[:, 4].sum())}")
    yil = np.array([y for y, _ in pencere]); dis = yil != 2020
    for k in ("sabit-kural", "sıralı"):
        x = 100 * (np.array(P[k]) - np.array(P["al-tut"]))
        top = x[:, :4].sum(1); hedef = 100 * np.log(np.array(NET[k]) / np.array(NET["al-tut"]))
        print(f"\n{k} − al-tut (log ×100). Toplam = log(net/net al-tut): en büyük sapma {np.abs(top - hedef).max():.2e}; net sütunu aynı {np.abs(x[:, 4] - hedef).max():.2e}")
        print("yıl   yıl içi medyan: " + " / ".join(AD))
        ym = np.array([np.median(x[yil == y], 0) for y in range(2016, 2026)])
        for y, r in zip(range(2016, 2026), ym):
            print(f"{y}  " + " / ".join(f"{v:+9.4f}" for v in r))
        yd = ym[np.arange(2016, 2026) != 2020]
        print("2020 hariç artı medyan yıl (>0, eşit sayılmaz): " + ", ".join(f"{a} {int((yd[:, j] > 1e-10).sum())}/9" for j, a in enumerate(AD))
              + f"; zamanlama tam 0 yıl {int((np.abs(yd[:, 1]) <= 1e-10).sum())}")
        print("2020 hariç 180 hesap ortalaması: " + " / ".join(f"{a} {v:+.5f}" for a, v in zip(AD, x[dis].mean(0))))
        print("2020 20 hesap ortalaması:       " + " / ".join(f"{a} {v:+.5f}" for a, v in zip(AD, x[~dis].mean(0))))
        print(f"yuvarlama: en büyük |fark| {np.abs(x[:, 2]).max():.5f}, ortalama |fark| {np.abs(x[:, 2]).mean():.5f} (log ×100)")
