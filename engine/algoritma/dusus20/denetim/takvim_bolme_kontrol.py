"""#21 risk21ah bağımsız tekrarı: yıl içi zamanlama katkısının işareti ölçüm yılının nereden başladığına bağlı mı? (SONRADAN TANI)
İşlemler aynı (yil_ici_kontrol'deki masrafsız defter ağırlıkları); yalnız grup sınırları değişir:
  ay bölmesi  : ölçüm yılı m. ayda başlar (m = 1 … 12); grup = yıl, ay < m ise yıl − 1. m ≠ 1'de ilk ve son grup yarım (uç bloklar).
  seans bölmesi: grup = (sıra + i) // 252, i = 0 … 251 (ilk ve son grup genelde eksik).
Her bölmede: RV yıl içi, VIX yıl içi, RV − VIX, en etkili blok çıkınca RV − VIX (min), uç bloklar çıkınca RV yıl içi (iç bloklar).
Ölçüt (üçüncü taraf, ikincil): H1 RV medyanı her ayda eksi; H2 RV − VIX en etkili blok çıkınca > 0, her bölmede ≥15/20 başlangıç.
Çalıştır: python3 -I takvim_bolme_kontrol.py yahoo.csv > ../sonuc/takvim_bolme.txt"""
import os, io, sys, runpy, contextlib
import numpy as np

BURA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURA)
from ilk_alarm_kural import kural_agirlik

with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    M = runpy.run_path(os.path.join(BURA, "yil_ici_kontrol.py"), run_name="yil_ici")
spy, R, Zg, masrafsiz = M["spy"], M["R"], M["Zg"], M["masrafsiz"]


def grup_ici(w, r, g):
    """Grup başına Σ (w − w̄_g) r ve grup boyu (döngüyle)."""
    etiket = []; a = []; n = []
    for e in g:
        if e not in etiket:
            etiket.append(e)
    for e in etiket:
        m = g == e; a.append(((w[m] - w[m].mean()) * r[m]).sum()); n.append(int(m.sum()))
    return np.array(a), np.array(n)


def olc(w, v, r, g):
    a, n = grup_ici(w, r, g); b, _ = grup_ici(v, r, g); d = a - b; N = n.sum()
    loo = 25200 * (d.sum() - d) / (N - n)
    return np.array([25200 * a.sum() / N, 25200 * b.sum() / N, 25200 * d.sum() / N, loo.min(), 25200 * a[1:-1].sum() / n[1:-1].sum(), n[0], n[-1]])


AY, SE = [], []
for j in range(20):
    Zj = Zg.iloc[j:]; fiyat = spy.loc[Zj.index].to_numpy()[1:]; n = len(fiyat) - 1
    p = spy.loc[Zj.index]; r = (p / p.shift(1) - 1).iloc[2:].to_numpy(); t = Zj.index[2:]
    w = {k: masrafsiz(fiyat, kural_agirlik(R[k].loc[Zj.index].to_numpy()[:n])[0])[1][1:-1] for k in ("rv", "vix")}
    yil, ay = t.year.to_numpy(), t.month.to_numpy()
    AY.append([olc(w["rv"], w["vix"], r, np.where(ay >= m, yil, yil - 1)) for m in range(1, 13)])
    SE.append([olc(w["rv"], w["vix"], r, (np.arange(len(r)) + i) // 252) for i in range(252)])
AY, SE = np.array(AY), np.array(SE)
ad = ["oca", "şub", "mar", "nis", "may", "haz", "tem", "ağu", "eyl", "eki", "kas", "ara"]
print("ay bölmesi (20 başlangıç medyanı, puan/yıl): RV yıl içi | VIX yıl içi | RV−VIX | en etkili blok çıkınca RV−VIX (>0 başlangıç) | uç bloklar çıkınca RV | ilk / son blok seans (20 başlangıçta en az–en çok)")
for m in range(12):
    x = np.median(AY[:, m], axis=0); k = int((AY[:, m, 3] > 0).sum())
    print(f"   {ad[m]}  {x[0]:+8.4f} | {x[1]:+8.4f} | {x[2]:+8.4f} | {x[3]:+8.4f} ({k}/20) | {x[4]:+8.4f} | {AY[:, m, 5].min():g}–{AY[:, m, 5].max():g} / {AY[:, m, 6].min():g}–{AY[:, m, 6].max():g}")
mA = np.median(AY, axis=0); mS = np.median(SE, axis=0)
print(f"   RV medyanı eksi olan ay {int((mA[:, 0] < 0).sum())}/12; uç bloklar çıkınca RV artı olan ay {int((mA[:, 4] > 0).sum())}/12; "
      f"en etkili blok çıkınca RV−VIX medyan aralığı {mA[:, 3].min():+.4f} … {mA[:, 3].max():+.4f}; en az başlangıç {int((AY[:, :, 3] > 0).sum(0).min())}/20")
print(f"seans bölmesi (252 kaydırma): RV medyanı eksi {int((mS[:, 0] < 0).sum())}/252 (aralık {mS[:, 0].min():+.4f} … {mS[:, 0].max():+.4f}); "
      f"uç bloklar çıkınca RV eksi {int((mS[:, 4] < 0).sum())}/252; en etkili blok çıkınca RV−VIX medyan aralığı {mS[:, 3].min():+.4f} … {mS[:, 3].max():+.4f}, "
      f"en az başlangıç {int((SE[:, :, 3] > 0).sum(0).min())}/20")
