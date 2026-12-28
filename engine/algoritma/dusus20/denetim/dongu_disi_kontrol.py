"""#21 risk21ak bağımsız tekrarı: döngü içi / döngü dışı göreli servet ve iki pasif taban (SONRADAN SEÇİLMİŞ TARİH, TANI).
Tabanlar (rv_sabit_kontrol ile aynı defter): yıllık = 2013-15'te dondurulmuş %88,9257'ye her yılın ilk kapanışında dengele; sabit-tut = ilk
alımdan sonra dokunma; ayrıca al-tut ve VIX. Döngüler dongu_kontrol'den.
Gün kümeleri: r(k) = nav(k+1)/nav(k) − 1 (gün k kapanışından k+1 kapanışına). İÇ = zirve ≤ k < dönüş, yani zirve gününden sonraki ilk getiri
içeride, dönüş gününe gelen getiri içeride, dönüş gününden sonraki getiri dışarıda; sonraki döngünün zirvesi kendi döngüsüne aittir.
Masraf: emir gün k+1 kapanışında yazılır, yani r(k)'ye düşer. Sınır duyarlılığı: İÇ'i bir gün kaydırarak (zirve < k ≤ dönüş) yeniden hesapla.
Göreli servet = exp(Σ_küme log(1+r_RV) − Σ_küme log(1+r_taban)) − 1 (%; iç ve dış çarpılır, toplanmaz).
Ölçüt (üçüncü taraf): en derin döngü çıkınca RV her iki tabanı dipte ve dönüşte (eşli medyan) ≥3/4 döngüde geçmeli.
Çalıştır: python3 -I dongu_disi_kontrol.py yahoo.csv > ../sonuc/dongu_disi.txt"""
import os, io, sys, runpy, contextlib
import numpy as np

BURA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURA)
from ilk_alarm_kural import kural_agirlik

with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    M = runpy.run_path(os.path.join(BURA, "dongu_kontrol.py"), run_name="dongu")
spy, R, Zg, dongu, derin, defter = M["spy"], M["R"], M["Zg"], M["dongu"], M["derin"], M["defter"]
HEDEF = M["M"]["HEDEF"]
tarih = spy.index; g0 = tarih.get_loc(Zg.index[0])
print(f"dondurulmuş ağırlık {HEDEF:.10f}; döngüler {len(dongu)}, en derin {tarih[dongu[derin][0]]:%Y-%m}")

TAB = ("yıllık", "sabit-tut", "al-tut", "vix")
B = {k: [] for k in ("rv", *TAB)}; S = {k: [] for k in B}; L = {k: {0: [], 1: []} for k in B}; sinir = []
for j in range(20):
    Zj = Zg.iloc[j:]; fiyat = spy.loc[Zj.index].to_numpy()[1:]; n = len(fiyat) - 1
    yil = Zj.index.year.to_numpy(); yeni = np.r_[False, yil[1:] != yil[:-1]][1:]; hic = np.zeros(n + 1, bool)
    W = {"rv": (kural_agirlik(R["rv"].loc[Zj.index].to_numpy()[:n])[0], hic), "vix": (kural_agirlik(R["vix"].loc[Zj.index].to_numpy()[:n])[0], hic),
         "yıllık": (np.full(n, HEDEF), yeni), "sabit-tut": (np.full(n, HEDEF), hic), "al-tut": (np.ones(n), hic)}
    yer = [(a - g0 - j, d - g0 - j, b - g0 - j) for a, d, b in dongu]
    ic = {0: np.zeros(n + 1, bool), 1: np.zeros(n + 1, bool)}           # r(i) = nav[i+1]/nav[i]; nav[i] = Zj gün i kapanışı
    for a, d, b in yer:
        if ic[0][a:b].any():
            raise RuntimeError("döngüler örtüşüyor")
        ic[0][a:b] = True; ic[1][a + 1:b + 1] = True
    for k, (w, dg) in W.items():
        nav, _, em_, uc_ = defter(fiyat, w, dg); S[k].append([nav[-1], em_, uc_]); lr = np.log(nav[1:] / nav[:-1])
        B[k].append([[100 * (nav[d] / nav[a] - 1), 100 * (nav[b] / nav[a] - 1)] for a, d, b in yer])
        for s_ in (0, 1):
            L[k][s_].append([lr[ic[s_]].sum(), lr[~ic[s_]].sum()])
        if not np.isclose(lr.sum(), np.log(nav[-1] / 500)):
            raise RuntimeError("log toplamı")
    for kk in ("rv", "vix"):
        w = W[kk][0]; em = [0] + [k for k in range(1, n) if w[k] != w[k - 1]]       # fiyat[k] emri nav[k+1]'e, yani r(k)'ye yazılır
        for a, d, b in yer:
            for k in em:
                if k + 1 in (a, a + 1, b, b + 1):
                    sinir.append(f"{kk} {Zj.index[k + 1]:%Y-%m-%d} ({'zirve' if k + 1 in (a, a + 1) else 'dönüş'}{'' if k + 1 in (a, b) else '+1'}; masraf r({k}) → {'iç' if ic[0][k] else 'dış'})")
for k in B:
    m = np.median(np.array(S[k]), axis=0); print(f"{k}: son değer medyanı {m[0]:.3f} $, emir {m[1]:.0f}, ücret {m[2]:.3f} $")
print(f"iç küme getiri sayısı (başlangıç 0): {int(ic[0].sum())}")
print(f"RV/VIX emirlerinden döngü sınırına (zirve/dönüş günü ya da ertesi) düşenler, 20 başlangıç: {len(sinir)} emir; " + ("; ".join(sorted(set(sinir))) if sinir else "yok"))
ok = np.ones((len(dongu), 2), bool)
for k in TAB:
    g = np.median(np.array(B["rv"]) - np.array(B[k]), axis=0)
    if k in ("yıllık", "sabit-tut"):
        ok &= g > 0
    sat = []
    for s_ in (0, 1):
        rel = 100 * np.expm1(np.array(L["rv"][s_]) - np.array(L[k][s_])); m = np.median(rel, axis=0)
        sat.append(f"{'ana sınır' if s_ == 0 else 'bir gün kaydırılmış'}: iç {m[0]:+.4f} % ({int((rel[:, 0] > 0).sum())}/20), dış {m[1]:+.4f} % ({int((rel[:, 1] > 0).sum())}/20)")
    print(f"\nRV − {k}: dipte / dönüşte (puan) " + " | ".join(f"{tarih[e[0]]:%Y-%m} {v[0]:+.4f}/{v[1]:+.4f}" for e, v in zip(dongu, g)))
    print("   göreli servet " + " ; ".join(sat))
kal = np.delete(ok, derin, axis=0)
print(f"\nen derin döngü çıkınca iki tabanı birden geçen: dipte {int(kal[:, 0].sum())}/4, dönüşte {int(kal[:, 1].sum())}/4, ikisi {int(kal.all(1).sum())}/4 → "
      f"{'GEÇTİ' if kal.all(1).sum() >= 3 else 'geçmedi'}")
