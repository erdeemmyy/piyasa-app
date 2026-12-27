"""#21 risk21ac bağımsız tekrarı: vade alarmının ihlal öncesi kapsaması zaman kaydırmasıyla elde edilebilecek olandan ayrışıyor mu?
TANIMLAYICI karşılaştırma; anlamlılık testi ya da işlem kuralı değildir, yeni işlem yapılmaz.
Yarım pozisyon yolu h[i] (ilk alarm, R eşik, i = karar günü) sabit tutulur; olay yeri = ihlal − 2 (karar, ertesi kapanışta yarım, ihlal günü
getirisi yarım). Kaydırma s için sayım = Σ_olay h[yer − s].
  dairesel : s = 0 … n−1, indeks n modunda sarılır (np.roll ile), 19 olay
  yerel    : s = −63 … +63, sarma yok; yalnız 63 ≤ yer < n − 63 olan olaylar
Fark = özellik sayımı − VIX sayımı, AYNI kaydırmada (eşli). Dilim %95 = sıralı dizide ⌈0,95·(m−1)⌉. sırası (numpy 'higher').
Ölçüt (üçüncü taraf ön tanımı, yalnız vade birincil): gerçek sayım VE fark iki tasarımda da %95 diliminden kesin büyük, ≥15/20 başlangıç.
Çalıştır: python3 -I kaydirma_kapsama_kontrol.py yahoo.csv > ../sonuc/kaydirma_kapsama.txt"""
import os, io, sys, math, runpy, contextlib
import numpy as np

BURA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURA)
from ilk_alarm_kural import kural_agirlik

with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    M = runpy.run_path(os.path.join(BURA, "olay_zamani_kontrol.py"), run_name="olay_zamani")
R, Zg, olay = M["R"], M["Zg"], M["olay"]
OZ = ("vix", "rv", "term", "credit", "breadth")
YAR = 63


def q95(x):
    s = np.sort(x); return s[math.ceil(0.95 * (len(s) - 1))]


sonuc = {}
for j in range(20):
    Zj = Zg.iloc[j:]; n = len(Zj) - 2
    h = {k: (kural_agirlik(R[k].loc[Zj.index].to_numpy()[:n])[0] == 0.5).astype(int) for k in OZ}
    yer = olay[:, 1] - j - 2
    if yer.min() < 0 or yer.max() >= n:
        raise RuntimeError("olay yeri dışarıda")
    # dairesel: s kaydırmasında h'yi s kadar ileri döndür, olay yerlerinde say
    dai = {k: np.array([np.roll(v, s)[yer].sum() for s in range(n)]) for k, v in h.items()}
    ic = yer[(yer >= YAR) & (yer < n - YAR)]
    yrl = {k: np.array([v[ic - s].sum() for s in range(-YAR, YAR + 1)]) for k, v in h.items()}
    for tas, C, s0, m in (("dairesel", dai, 0, len(yer)), ("yerel ±63", yrl, YAR, len(ic))):
        for k in OZ:
            c = C[k]; d = c - C["vix"]; g, gd = c[s0], d[s0]
            sonuc.setdefault((tas, k), []).append([m, g, c.mean(), q95(c), (c >= g).mean(), gd, d.mean(), q95(d), (d >= gd).mean(),
                                                   int(g > q95(c) and gd > q95(d))])
print("medyanlar (20 başlangıç): olay sayısı, gerçek, kaydırma ort., %95 dilim, ≥gerçek payı | fark(−VIX) gerçek, ort., %95, ≥ payı | geçen")
for (tas, k), v in sonuc.items():
    a = np.median(np.array(v, float), axis=0)
    print(f"   {tas:9s} {k:8s} olay {a[0]:3g}  gerçek {a[1]:4g}  ort {a[2]:7.4f}  q95 {a[3]:3g}  pay {100 * a[4]:6.3f}%  | fark {a[5]:+3g}  ort {a[6]:+7.4f}  q95 {a[7]:+3g}  pay {100 * a[8]:6.3f}%  | {int(np.sum([x[-1] for x in v]))}/20")
ort = sum(a[-1] * b[-1] for a, b in zip(sonuc[("dairesel", "term")], sonuc[("yerel ±63", "term")]))
print(f"vade ortak (iki tasarımda düzey ve fark %95 üstü): {ort}/20 → {'GEÇTİ' if ort >= 15 else 'geçmedi'}")
