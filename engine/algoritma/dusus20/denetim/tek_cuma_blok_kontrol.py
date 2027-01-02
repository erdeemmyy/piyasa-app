"""#21 risk21cb (#86) bağımsız tekrarı. İki geriye dönük duyarlılık sınaması (kural değişmez, yeniden eğitim yok).
1) Cuma savunması (#85): her başlangıçta cuma yarım günlerinden her biri TEK TEK kapatılır (o gün tam pay), brüt servet doğrudan
   çarpımla ve net servet Decimal defter2 ile yeniden hesaplanır; al-tuta karşı brüt farkı en çok düşüren gün "en yararlı cuma"dır.
   Ölçüt (üçüncü taraf): o gün kapalıyken brüt fark al-tuta karşı ≥ 15/20 başlangıçta artı, 2019-22 ve 2023-25'in ikisinde. 2026 tanı.
2) Her modelde, temiz ve etiketli günlerde VIX'e göre Brier kazancı (Σ (pvix−y)² − (p−y)²) en büyük olan 20 ardışık seanslık pencere
   döngüyle bulunur (eşitlikte ilk), çıkarılır; kalan günlerde VIX ve model BS / MCB (kendi PAV'ımız, corp) yeniden hesaplanır.
Çalıştır: python3 -I tek_cuma_blok_kontrol.py yahoo.csv > ../sonuc/tek_cuma_blok.txt"""
import os, io, sys, runpy, contextlib
import numpy as np, pandas as pd

BURA = os.path.dirname(os.path.abspath(__file__))
sys.argv = sys.argv[:2]
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    Y = runpy.run_path(os.path.join(BURA, "yil2026_kontrol.py"), run_name="y26")
    C = runpy.run_path(os.path.join(BURA, "corp_kontrol.py"), run_name="corp")
Z, H, Th, spy, defter2, kural_agirlik, Pt = (Y[a] for a in "Z H Th spy defter2 kural_agirlik Pt".split())
corp = C["corp"]
MOD = ["vix", "rv", "term", "credit", "breadth"]
A = pd.DataFrame({"fiyat": spy.loc[H.index], "temiz": Th, "y": H.y, **{"p" + k: Pt[("L", k)].loc[H.index] for k in MOD}}, index=H.index)
T = pd.concat([A, Z[A.columns]])
tol = 1e-8
gec = []
for a_, b_ in (("2019", "2022"), ("2023", "2025"), ("2026", "2026")):
    t = T.loc[a_:b_]; print(f"{a_}-{b_}")
    # 2) 20 seanslık en yararlı blok
    ok = (t.temiz & t.y.notna()).to_numpy(); yy = t.y.to_numpy()
    for k in MOD[1:]:
        kaz = np.where(ok, (t.pvix.to_numpy() - yy) ** 2 - (t["p" + k].to_numpy() - yy) ** 2, 0.0)
        top = np.array([kaz[e - 19:e + 1].sum() for e in range(19, len(t))]); e = 19 + int(np.argmax(top))
        kal = ok.copy(); kal[e - 19:e + 1] = False
        v, m = corp(t.pvix.to_numpy()[kal], yy[kal]), corp(t["p" + k].to_numpy()[kal], yy[kal])
        print(f"   {k:8s} çıkan {t.index[e - 19].date()}…{t.index[e].date()} (kazanç {top.max():.6f}), kalan {kal.sum()}/{ok.sum()}: "
              f"VIX BS {v[0]:.7f} MCB {v[1]:.7f} | model BS {m[0]:.7f} MCB {m[1]:.7f} → model {'iyi' if m[0] < v[0] - 1e-12 else 'kötü'}")
    # 1) tek cuma kapatma
    G = []; gunler = set()
    for j in range(20):
        b = t.iloc[j:]; n = len(b) - 2; F = b.fiyat.to_numpy(); r = F[2:] / F[1:-1] - 1
        s = kural_agirlik((b.temiz & (b.pvix.notna()) & (b.prv >= 0.2)).to_numpy()[:n])[0] == 0.5
        cuma = s & (b.index[1:n + 1].weekday == 4); yer = np.flatnonzero(cuma); assert len(yer)
        altut = 500 * np.prod(1 + r)
        brut = []
        for i in yer:
            w = 1 - 0.5 * cuma; w[i] = 1; brut.append(500 * np.prod(1 + r * w) - altut)
        brut = np.array(brut); ii = yer[int(np.argmin(brut))]; gunler.add(str(b.index[ii + 1].date()))
        w = 1 - 0.5 * cuma; w[ii] = 1; nav = defter2(F[1:], w)[0]; hold = defter2(F[1:], np.ones(n))[0]
        G.append([brut.min(), float(nav[-1] - hold[-1])])
        if j == 0:
            print(f"   ilk başlangıç: en yararlı cuma {b.index[ii + 1].date()} → {b.index[ii + 2].date()} SPY {100 * r[ii]:+.4f}%, "
                  f"kapatınca brüt farkı eksiye düşen cuma {int((brut <= 0).sum())}/{len(yer)}")
    G = np.array(G); w_ = (G > tol).sum(0)
    print(f"   en yararlı cumalar {sorted(gunler)}; çıkarılınca medyan fark brüt {np.median(G[:, 0]):+.5f} $, net {np.median(G[:, 1]):+.3f} $; "
          f"artı başlangıç brüt {w_[0]}/20, net {w_[1]}/20")
    gec.append(w_[0] >= 15)
print(f"birincil ölçüt (brüt ≥15/20 iki dönemde): {'GEÇTİ' if gec[0] and gec[1] else 'GEÇMEDİ'}")
