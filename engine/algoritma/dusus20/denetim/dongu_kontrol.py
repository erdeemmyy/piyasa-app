"""#21 risk21aj bağımsız tekrarı: tamamlanmış zirve → dip → eski zirveye dönüş döngülerinde RV / VIX ilk alarm kuralı al-tut'a göre ne yapıyor?
SONRADAN SEÇİLMİŞ TARİHLER, TANI: döngüler sonuç bilinerek seçilir; kurala hiçbir bilgi girmez.
Döngü (kapanışa göre): SPY'nin tüm geçmişteki zirve günleri (kapanış ≥ o güne kadarki en yüksek) arasında; iki ardışık zirve günü arasındaki
en düşük kapanış zirvenin ≤ %90'ı ise döngü = (zirve, dip, kapanışın zirveyi ilk yeniden geçtiği/eşitlediği gün). Zirve 2016-25 penceresinin
21. gününden (tüm başlangıçlarda defter açık) sonra, dönüş 2025 sonundan önce.
Her başlangıçta defter değerleri zirveye göre: düşüş = dip/zirve − 1, toparlanma = dönüş/dip − 1, döngü = dönüş/zirve − 1 (%).
Ölçüt (üçüncü taraf ön tanımı): en derin döngü çıkınca kalan döngülerin çoğunluğunda (medyan eşli fark) hem dipte hem tam döngüde al-tut'tan iyi.
Çalıştır: python3 -I dongu_kontrol.py yahoo.csv > ../sonuc/dongu.txt"""
import os, io, sys, runpy, contextlib
import numpy as np

BURA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURA)
from ilk_alarm_kural import kural_agirlik

with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    M = runpy.run_path(os.path.join(BURA, "rv_sabit_kontrol.py"), run_name="rv_sabit")
spy, R, Zg, defter = M["spy"], M["R"], M["Zg"], M["defter"]

c = spy.to_numpy(); tarih = spy.index; enyuksek = -np.inf; zirve = []
for i in range(len(c)):
    if c[i] >= enyuksek:
        enyuksek = c[i]; zirve.append(i)
ilk, son = tarih.get_loc(Zg.index[20]), tarih.get_loc(Zg.index[-1])
dongu = []
for a, b in zip(zirve, zirve[1:]):
    if b == a + 1 or a < ilk or b > son:
        continue
    d = a + int(np.argmin(c[a:b]))
    if c[d] <= 0.9 * c[a]:
        dongu.append((a, d, b))
print("döngüler (zirve → dip → dönüş, SPY düşüşü %):")
for a, d, b in dongu:
    print(f"   {tarih[a]:%Y-%m-%d} → {tarih[d]:%Y-%m-%d} → {tarih[b]:%Y-%m-%d}  ({100 * (c[d] / c[a] - 1):.2f}, {b - a} seans)")
derin = int(np.argmin([c[d] / c[a] for a, d, b in dongu]))
g0 = tarih.get_loc(Zg.index[0])

P = {}
for k in ("al-tut", "rv", "vix"):
    sat = []
    for j in range(20):
        Zj = Zg.iloc[j:]; fiyat = spy.loc[Zj.index].to_numpy()[1:]; n = len(fiyat) - 1
        w = np.ones(n) if k == "al-tut" else kural_agirlik(R[k].loc[Zj.index].to_numpy()[:n])[0]
        nav = defter(fiyat, w, np.zeros(n + 1, bool))[0]                 # nav[i] = Zj gün i kapanışı
        sat.append([[100 * (nav[d - g0 - j] / nav[a - g0 - j] - 1), 100 * (nav[b - g0 - j] / nav[d - g0 - j] - 1), 100 * (nav[b - g0 - j] / nav[a - g0 - j] - 1)]
                    for a, d, b in dongu])
    P[k] = np.array(sat)
    print(f"\n{k}: düşüş / toparlanma / döngü (%, 20 başlangıç medyanı)")
    for e, v in zip(dongu, np.median(P[k], axis=0)):
        print(f"   {tarih[e[0]]:%Y-%m}  {v[0]:+9.4f} {v[1]:+9.4f} {v[2]:+9.4f}")
for k in ("rv", "vix"):
    f = P[k] - P["al-tut"]; m = np.median(f, axis=0); kal = np.delete(m, derin, axis=0)
    print(f"\n{k} − al-tut (puan, eşli medyan): " + " | ".join(f"{tarih[e[0]]:%Y-%m} {v[0]:+.4f}/{v[1]:+.4f}/{v[2]:+.4f}" for e, v in zip(dongu, m)))
    print(f"   en derin ({tarih[dongu[derin][0]]:%Y-%m}) çıkınca {len(kal)} döngü: dipte önde {(kal[:, 0] > 0).sum()}, tam döngüde önde {(kal[:, 2] > 0).sum()}, ikisi {((kal[:, 0] > 0) & (kal[:, 2] > 0)).sum()} "
          f"→ {'GEÇTİ' if ((kal[:, 0] > 0) & (kal[:, 2] > 0)).sum() * 2 > len(kal) else 'geçmedi'} | tam döngüde önde başlangıç sayısı: {(f[:, :, 2] > 0).sum(0).tolist()}")
