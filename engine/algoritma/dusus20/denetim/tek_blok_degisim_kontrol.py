"""#21 risk21at bağımsız tekrarı: sıralı 10+10 kuralında (sirali_blok_kontrol) TEK bir ilk alarm bloğunu kıyas kuralına çevir.
SONRADAN TANI: en kötü değişim sonradan seçilir; bağıntılı fonlar (RSP, IWM), aynı 2016-25 dönemi.
Kıyaslar (koruma kaldırılmaz, planlı ağırlık aynı = 10 blok-günü):
- sabit: bloğun 20 günü %50, 11. gün dengelemesi yok (sabit ilk blok kuralı gibi);
- geç: bloğun ilk 10 günü %75, son 10 günü %25, 11. gün dengelemesi var.
Her başlangıç × blok için yalnız o blok değişir; geçmiş ilk alarm listesi ve diğer blokların ağırlıkları aynı kalır.
Fark = en kötü değişimin son değeri − kıyas kuralının (bütün bloklar kıyas) son değeri, ve 24 Şub 2020 (karar 21 Şub) bloğu değişince aynı fark.
Ölçüt (üçüncü taraf): iki kıyasta da en kötü değişim farkı > 0, aynı başlangıçta, ≥15/20, iki fonda.
En kötü yollar ayrıca hesap500_genel ile (son nakit + emir) karşılaştırılır.
Çalıştır: python3 -I tek_blok_degisim_kontrol.py yahoo.csv > ../sonuc/tek_blok_degisim.txt"""
import os, io, sys, runpy, contextlib
from collections import Counter
import numpy as np
import pandas as pd

BURA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURA)
from ilk_alarm_kural import SURE

with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    F = runpy.run_path(os.path.join(BURA, "fon_aktarim_kontrol.py"), run_name="fon_aktarim")
    Y = runpy.run_path(os.path.join(BURA, "yavas_kural_kontrol.py"), run_name="yavas")
R, Zg, defter, ilk_blok, fon_bayrak, veri = F["R"], F["Zg"], F["defter"], F["ilk_blok"], F["fon_bayrak"], F["veri"]
h500 = Y["hesap500_genel"]
sp = veri["SPY"].dropna(); v = pd.Series((sp / sp.shift(1) - 1).rolling(20).std().to_numpy(), sp.index)
bs = fon_bayrak(sp).loc["2012-01-01":"2015-12-31"]; _, b0, y0 = ilk_blok(bs.to_numpy())
GECMIS = [float(v.loc[bs.index[t]]) for t in b0 if t not in y0]
assert len(GECMIS) == 7
SUBAT = pd.Timestamp("2020-02-21")

for fon in ("RSP", "IWM"):
    s = veri[fon].dropna(); sat = []; enk = {"sabit": Counter(), "geç": Counter()}; senaryo = 0; h5 = 0; son = {k: [] for k in ("sabit", "geç", "sıralı")}
    for j in range(20):
        Zj = Zg.iloc[j:]; fiyat = s.loc[Zj.index].to_numpy()[1:]; n = len(fiyat) - 1; hic = np.zeros(n + 1, bool)
        ws, bas, yen = ilk_blok(R["rv"].loc[Zj.index].to_numpy()[:n]); ilkler = [t for t in bas if t not in yen]
        gec = list(GECMIS); wr = np.ones(n); dg = np.zeros(n + 1, bool); wg = np.ones(n)
        for t in ilkler:
            x = float(v.loc[Zj.index[t]]); g = np.array(gec)
            a = (int((g > x).sum()) + 0.5 * int((g == x).sum()) + 0.5) / (len(g) + 1); gec.append(x)
            wr[t:t + 10] = a; wr[t + 10:t + SURE] = 1 - a; dg[t + 10] = True; wg[t:t + 10] = 0.75; wg[t + 10:t + SURE] = 0.25
        nav0 = defter(fiyat, wr, dg)[0]
        kiyas = {"sabit": (ws, hic), "geç": (wg, dg)}
        ref = {k: defter(fiyat, w, d_)[0][-1] for k, (w, d_) in kiyas.items()}
        son["sabit"].append(ref["sabit"]); son["geç"].append(ref["geç"]); son["sıralı"].append(nav0[-1])
        sat_j = dict(j=j)
        for k, (wk, dk) in kiyas.items():
            en = None; sb = None
            for t in ilkler:
                u = wr.copy(); u[t:t + SURE] = wk[t:t + SURE]; z = dg.copy(); z[t:t + SURE] = dk[t:t + SURE]
                if abs(u.sum() - wr.sum()) > 1e-9:
                    raise RuntimeError("planlı ağırlık değişti")
                nav, _, em, _ = defter(fiyat, u, z); senaryo += 1
                if not np.array_equal(nav[:t + 1], nav0[:t + 1]):
                    raise RuntimeError("değişimden önceki bakiye değişti")
                if Zj.index[t] == SUBAT:
                    sb = nav[-1]
                if en is None or nav[-1] < en[0]:
                    en = (nav[-1], t, u, z, em)
            if sb is None:
                raise RuntimeError("Şubat 2020 bloğu yok")
            nk, ne = h500(fiyat, en[2], en[3]); h5 += abs(float(nk) - en[0]) < 1e-9 and ne == en[4]
            enk[k][f"{Zj.index[en[1] + 1]:%Y-%m-%d}"] += 1
            sat_j[k + "_enk"] = en[0] - ref[k]; sat_j[k + "_subat"] = sb - ref[k]; sat_j[k + "_kural"] = nav0[-1] - ref[k]
        sat.append(sat_j)
    T = pd.DataFrame(sat)
    print(f"\n#### {fon}: değişim senaryosu {senaryo}; en kötü yol hesap500_genel ile aynı {h5}/40")
    print(f"son değer medyanı: sıralı {np.median(son['sıralı']):.3f} $, sabit {np.median(son['sabit']):.3f}, geç {np.median(son['geç']):.3f}")
    for k in ("sabit", "geç"):
        print(f"sıralı − {k} (eşli medyan, $; artı olan başlangıç): en kötü tek değişim {T[k + '_enk'].median():+.3f} ({int((T[k + '_enk'] > 0).sum())}/20), "
              f"Şubat 2020 bloğu değişince {T[k + '_subat'].median():+.3f} ({int((T[k + '_subat'] > 0).sum())}/20), değişimsiz {T[k + '_kural'].median():+.3f} ({int((T[k + '_kural'] > 0).sum())}/20)")
        print(f"   en kötü değişimin işlem başlangıcı: {dict(enk[k].most_common())}")
    ortak = int(((T["sabit_enk"] > 0) & (T["geç_enk"] > 0)).sum())
    print(f"iki kıyasta birlikte en kötü değişim > 0: {ortak}/20 → {'GEÇTİ' if ortak >= 15 else 'geçmedi'}")
