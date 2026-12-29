"""#21 risk21ap bağımsız tekrarı: SPY alarmlı ilk-blok kuralında (ortak_alarm_kontrol) her yarım bloğu TEK TEK atla.
SONRADAN SEÇİLMİŞ STRES, TANI: bağıntılı fonlar, aynı 2016-25 dönemi; işlem kuralı değildir.
Atlama: o bloğun 20 karar günü tam ağırlık; sonraki bloklar ve takvim aynı; adet ve ücretler defterde yeniden hesaplanır.
En etkili blok iki ayrı yolla seçilir: (a) atlanınca son değeri en çok düşüren, (b) blok süresince fonun en çok düştüğü
(t+1 → t+21 kapanış, defterden bağımsız). İkisi aynı bloğu göstermeli.
Denetim: her atlama yolu rv_sabit_kontrol.defter ile; en kötü yol ayrıca hesap500 formülüyle (yavas_kural_kontrol.hesap500_genel)
son nakit ve emir sayısı karşılaştırılır.
Ölçüt (üçüncü taraf): en kötü atlamada bile SPY alarmlı kural son değerde al-tutu ≥15/20 başlangıçta geçmeli, iki fonda.
Çalıştır: python3 -I blok_atlama_kontrol.py yahoo.csv > ../sonuc/blok_atlama.txt"""
import os, io, sys, runpy, contextlib
from collections import Counter
import numpy as np

BURA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURA)
from ilk_alarm_kural import SURE

with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    F = runpy.run_path(os.path.join(BURA, "fon_aktarim_kontrol.py"), run_name="fon_aktarim")
    Y = runpy.run_path(os.path.join(BURA, "yavas_kural_kontrol.py"), run_name="yavas")
R, Zg, defter, olc, ilk_blok, fon_bayrak, veri = F["R"], F["Zg"], F["defter"], F["olc"], F["ilk_blok"], F["fon_bayrak"], F["veri"]
h500 = Y["hesap500_genel"]

for fon in ("RSP", "IWM"):
    s = veri[fon].dropna(); bay = fon_bayrak(s); S = {k: [] for k in ("al-tut", "kendi-ilk", "spy-alarm", "en-kötü-atlama")}
    secA, secB, yol, uyum, h5 = Counter(), Counter(), 0, 0, 0
    for j in range(20):
        Zj = Zg.iloc[j:]; fiyat = s.loc[Zj.index].to_numpy()[1:]; n = len(fiyat) - 1; hic = np.zeros(n + 1, bool)
        ws, bas, yen = ilk_blok(R["rv"].loc[Zj.index].to_numpy()[:n]); ilkler = [t for t in bas if t not in yen]
        nav0, ag0, _, _ = defter(fiyat, ws, hic); enk = enb = None
        for t in ilkler:
            w = ws.copy(); w[t:t + SURE] = 1.0
            nav, ag, em, uc = defter(fiyat, w, hic); yol += 1
            if not np.array_equal(nav[:t + 1], nav0[:t + 1]):
                raise RuntimeError("atlamadan önceki bakiye değişti")
            dus = fiyat[min(t + SURE, n)] / fiyat[t] - 1
            if enk is None or nav[-1] < enk[0][-1]:
                enk = (nav, ag, t, w, em)
            if enb is None or dus < enb[1]:
                enb = (t, dus)
        nav, ag, t, w, em = enk
        tb = enb[0]
        secA[(Zj.index[t + 1].date(), Zj.index[min(t + SURE + 1, n + 1)].date())] += 1
        secB[(Zj.index[tb + 1].date(), Zj.index[min(tb + SURE + 1, n + 1)].date())] += 1
        uyum += t == tb
        nakit, n5 = h500(fiyat, w, hic)
        h5 += abs(float(nakit) - nav[-1]) < 1e-9 and n5 == em
        for k, ww in (("al-tut", np.ones(n)), ("kendi-ilk", ilk_blok(bay.loc[Zj.index].to_numpy()[:n])[0]), ("spy-alarm", ws)):
            v, a_, _, _ = defter(fiyat, ww, hic); o = olc(Zj, v, a_); S[k].append([o["son"], o["dd"], o["sh"]])
        o = olc(Zj, nav, ag); S["en-kötü-atlama"].append([o["son"], o["dd"], o["sh"]])
    print(f"\n#### {fon}: atlama yolu {yol}; en etkili blok (a) son değere göre {dict(secA)}; (b) blok içi fon düşüşüne göre {dict(secB)}; "
          f"aynı blok {uyum}/20; en kötü yol hesap500 formülüyle aynı (son nakit + emir sayısı) {h5}/20")
    hold = np.array(S["al-tut"])[:, 0]
    print("                 son $      DD %     Sharpe0   al-tuta göre % (medyan)  önde")
    for k, v in S.items():
        v = np.array(v); g = 100 * (v[:, 0] / hold - 1); m = np.median(v, 0)
        print(f"{k:15s} {m[0]:9.3f}  {m[1]:7.3f}  {m[2]:7.4f}   {np.median(g):+8.4f}   {int((g > 0).sum())}/20")
