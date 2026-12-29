"""#21 risk21as bağımsız tekrarı: sıralı 10+10 kuralında (sirali_blok_kontrol) sıra bilgisi, genel 'geç koruma'dan fazlasını veriyor mu?
SONRADAN TANI, p DEĞERİ YOK: kaydırmalar gelecekteki blokların ağırlığını kullanır, işlem yapılabilir aday değildir; başlangıçlar bağımlı,
ayrı blok sayısı az; bağıntılı fonlar, aynı 2016-25 dönemi.
Her başlangıçta alarm tarihleri ve 11. gün dengelemeleri sabit; blok ağırlık dizisi a (her blok a / 1 − a):
- dairesel kaydırma: a blok sırasında 1 … m−1 kaydırılır (m = blok sayısı); gerçek dizinin son değerinin geçtiği kaydırma payı.
- geç koruma: her blokta 0,75 / 0,25 (nedensel, sabit).
- komşu kaydırma: uç bloklar sabit, iç bloklar bir önceki / bir sonraki bloğun ağırlığını alır (sarma yok).
Ölçüt (üçüncü taraf): kaydırma payı ≥ %75 VE gerçek > geç koruma, aynı başlangıçta, ≥15/20, iki fonda.
Çalıştır: python3 -I sira_kaydirma_kontrol.py yahoo.csv > ../sonuc/sira_kaydirma.txt"""
import os, io, sys, runpy, contextlib
import numpy as np
import pandas as pd

BURA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURA)
from ilk_alarm_kural import SURE

with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    F = runpy.run_path(os.path.join(BURA, "fon_aktarim_kontrol.py"), run_name="fon_aktarim")
R, Zg, defter, olc, ilk_blok, fon_bayrak, veri = F["R"], F["Zg"], F["defter"], F["olc"], F["ilk_blok"], F["fon_bayrak"], F["veri"]
sp = veri["SPY"].dropna(); v = pd.Series((sp / sp.shift(1) - 1).rolling(20).std().to_numpy(), sp.index)
bs = fon_bayrak(sp).loc["2012-01-01":"2015-12-31"]; _, b0, y0 = ilk_blok(bs.to_numpy())
GECMIS = [float(v.loc[bs.index[t]]) for t in b0 if t not in y0]
assert len(GECMIS) == 7


def yerlestir(n, ilkler, a):
    w = np.ones(n)
    for t, x in zip(ilkler, a):
        w[t:t + 10] = x; w[t + 10:t + SURE] = 1 - x
    return w


for fon in ("RSP", "IWM"):
    s = veri[fon].dropna(); sat = []; son = {k: [] for k in ("al-tut", "sabit", "geç", "sıralı")}; toplam = 0
    for j in range(20):
        Zj = Zg.iloc[j:]; fiyat = s.loc[Zj.index].to_numpy()[1:]; n = len(fiyat) - 1; hic = np.zeros(n + 1, bool)
        ws, bas, yen = ilk_blok(R["rv"].loc[Zj.index].to_numpy()[:n]); ilkler = [t for t in bas if t not in yen]
        if ilkler[-1] + SURE > n:
            raise RuntimeError("son blok tamamlanmıyor")
        gec = list(GECMIS); a = []
        for t in ilkler:
            x = float(v.loc[Zj.index[t]]); g = np.array(gec)
            a.append((int((g > x).sum()) + 0.5 * int((g == x).sum()) + 0.5) / (len(g) + 1)); gec.append(x)
        a = np.array(a); dg = np.zeros(n + 1, bool)
        for t in ilkler:
            dg[t + 10] = True
        kos = lambda b: defter(fiyat, yerlestir(n, ilkler, b), dg)[0][-1]
        gercek = kos(a); gecK = kos(np.full(len(a), 0.75))
        son["al-tut"].append(defter(fiyat, np.ones(n), hic)[0][-1]); son["sabit"].append(defter(fiyat, ws, hic)[0][-1])
        son["geç"].append(gecK); son["sıralı"].append(gercek)
        kay = np.array([kos(np.roll(a, k)) for k in range(1, len(a))]); toplam += len(kay)
        kom = []
        for o in (-1, 1):
            b = a.copy(); b[1:-1] = a[np.arange(1, len(a) - 1) + o]; kom.append(kos(b))
        pay = float((gercek > kay).mean())
        sat.append(dict(j=j, bas=Zj.index[0], blok=len(a), pay=pay, yenen=int((gercek > kay).sum()), med=float(np.median(kay)), gercek=gercek, gec=gecK,
                        kom=gercek > max(kom), esik=pay >= 0.75, gecti=gercek > gecK))
    T = pd.DataFrame(sat)
    print(f"\n#### {fon}: kaydırma toplamı {toplam}; son değer medyanı al-tut {np.median(son['al-tut']):.3f}, sabit {np.median(son['sabit']):.3f}, "
          f"geç koruma {np.median(son['geç']):.3f}, sıralı {np.median(son['sıralı']):.3f} $")
    print(f"kaydırma payı medyanı {T.pay.median():.4f} (en az {T.pay.min():.4f}, en çok {T.pay.max():.4f}); kaydırma son değeri medyanı {T.med.median():.2f} $")
    print(f"pay ≥ %75: {int(T.esik.sum())}/20; gerçek > geç koruma: {int(T.gecti.sum())}/20; gerçek > iki komşu kaydırma: {int(T.kom.sum())}/20; "
          f"ikisi birlikte {int((T.esik & T.gecti).sum())}/20 → {'GEÇTİ' if (T.esik & T.gecti).sum() >= 15 else 'geçmedi'}")
    alt = T[~T.esik]
    if len(alt):
        print("eşiğin altındaki başlangıçlar: " + "; ".join(f"j={r.j} ({r.bas:%Y-%m-%d}) {r.yenen}/{r.blok - 1} = {r.pay:.4f}" for r in alt.itertuples()))
