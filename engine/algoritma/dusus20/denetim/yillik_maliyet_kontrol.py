"""#21 risk21av bağımsız tekrarı: yıllık hesaplarda (yillik_hesap_kontrol) sıralı − al-tut farkını dört maliyet durumunda ölç.
SONRADAN TANI: yıllar ve başlangıçlar örtüşüyor (yıl başına 20 kaydırılmış pencere); fonlar bağıntılı, aynı 2016-25 dönemi.
Durumlar: brüt (0 $ + 0), yalnız oransal (0 $ + 10 bp), yalnız sabit (1,50 $ + 0), net (1,50 $ + 10 bp). Her durumda bütün emirler
yeniden boyutlanır (rv_sabit_kontrol.defter, Decimal; ücret parametresi deftere ait, kuruş sınırı aynı ücretle).
Ayrıştırma (iki ekleme sırasının ortalaması): sabit ücret etkisi = [(brüt − sabit) + (oransal − net)] / 2,
oransal etki = [(brüt − oransal) + (sabit − net)] / 2; toplam brüt − net'e eşit.
Ölçüt (üçüncü taraf): net yıl medyanı < 0 olan yılların (eşitlik hariç) yarısından FAZLASINDA brüt medyan > 0, iki fonda.
Çalıştır: python3 -I yillik_maliyet_kontrol.py yahoo.csv > ../sonuc/yillik_maliyet.txt"""
import os, io, sys, runpy, contextlib
from decimal import Decimal as D
import numpy as np

BURA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURA)

with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    M = runpy.run_path(os.path.join(BURA, "yillik_hesap_kontrol.py"), run_name="yillik")
    Y = runpy.run_path(os.path.join(BURA, "yavas_kural_kontrol.py"), run_name="yavas")
defter, W, DG, WS, pencere, tarih, veri, L = M["defter"], M["W"], M["DG"], M["WS"], M["pencere"], M["tarih"], M["veri"], M["L"]
G = defter.__globals__; H = Y["H"]; h500 = Y["hesap500_genel"]
DURUM = (("brüt", D(0), D(0)), ("oransal", D(0), D("0.001")), ("sabit", D("1.50"), D(0)), ("net", D("1.50"), D("0.001")))

for fon in ("RSP", "IWM"):
    s = veri[fon].dropna(); son = {k: np.zeros((200, 4)) for k in ("al-tut", "sabit-kural", "sıralı")}; esle = 0
    for d_, (ad, sab, oran) in enumerate(DURUM):
        G["SABIT"], G["ORAN"] = sab, oran; H.SAB, H.ORAN = sab, oran
        for r, (y, i) in enumerate(pencere):
            fiyat = s.loc[tarih[i:i + L + 2]].to_numpy()[1:]; hic = np.zeros(L + 1, bool)
            for k, w, dg in (("al-tut", np.ones(L), hic), ("sabit-kural", WS[i:i + L], hic), ("sıralı", W[i:i + L], np.r_[DG[i:i + L], False])):
                nav, _, em, _ = defter(fiyat, w, dg); son[k][r, d_] = nav[-1]
                nk, ne = h500(fiyat, w, dg); esle += abs(float(nk) - nav[-1]) < 1e-9 and ne == em
    G["SABIT"], G["ORAN"] = D("1.50"), D("0.001"); H.SAB, H.ORAN = D("1.50"), D("0.001")
    print(f"\n#### {fon}: hesap500_genel ile aynı {esle}/2400 (4 durum × 3 kural × 200 hesap)")
    for k, a in son.items():
        print(f"{k:12s} son medyanı brüt / oransal / sabit / net: " + " / ".join(f"{x:.3f}" for x in np.median(a, 0)))
    x = np.round(son["sıralı"] - son["al-tut"], 2)
    sabit_et = (x[:, 0] - x[:, 2] + x[:, 1] - x[:, 3]) / 2; oran_et = (x[:, 0] - x[:, 1] + x[:, 2] - x[:, 3]) / 2
    assert np.allclose(x[:, 0] - sabit_et - oran_et, x[:, 3])
    yil = np.round(np.median(x.reshape(10, 20, 4), axis=1), 3)
    print("yıl   sıralı − al-tut (yıl medyanı $): brüt / oransal / sabit / net")
    for y, r in zip(range(2016, 2026), yil):
        yon = "net eksi → brüt artı" if r[3] < 0 and r[0] > 0 else ("net eksi" if r[3] < 0 else ("eşit" if r[3] == 0 else "net artı"))
        print(f"{y}  " + " / ".join(f"{v:+9.3f}" for v in r) + f"   {yon}")
    kot = yil[:, 3] < 0; don = int((kot & (yil[:, 0] > 0)).sum())
    print(f"al-tutu geçen yıl brüt / oransal / sabit / net: {(yil > 0).sum(0).tolist()}; net eksi yıl {int(kot.sum())}, brütte artıya dönen {don}, eşit (net 0) {int((yil[:, 3] == 0).sum())} "
          f"→ {'yarıdan fazla' if don * 2 > kot.sum() else 'yarıdan fazla DEĞİL'}")
    print(f"ortalama (200 hesap): brüt fark {x[:, 0].mean():+.5f} $, sabit ücret etkisi {sabit_et.mean():.5f}, oransal etki {oran_et.mean():.5f}, net {x[:, 3].mean():+.5f}; "
          f"net eksi hesap {int((x[:, 3] < 0).sum())}, bunlardan brütte artı {int(((x[:, 3] < 0) & (x[:, 0] > 0)).sum())}")
