"""#21 denetimi · üçüncü taraf risk21o (maliyet ayrıştırma, çoğunluk kuralı) bağımsız tekrarı.
python3 -I maliyet_kontrol.py yahoo.csv
Tahminler dagilim_kontrol'den; sıra bayrağı p_t ≥ önceki 252 tahminin %80'i (np.quantile).
Çoğunluk: karar günü dahil son 20 seansın ≥11'inde sıra bayrağı → %50 (10/10 eşitlikte tam SPY).
Dört maliyet senaryosu: (0,0), (1,50 $, 0), (0, %0,1), (1,50 $, %0,1); kendi Decimal defterimiz (hedef ücret sonrası, pay 1e-6 aşağı, kuruş).
Ayrıştırma: sabit = [(0,0)−(1,5,0) + (0,%0,1)−(1,5,%0,1)]/2, oransal = [(0,0)−(0,%0,1) + (1,5,0)−(1,5,%0,1)]/2 (iki ekleme sırası ortalaması).
"""
import os, sys, runpy, contextlib, io
import numpy as np, pandas as pd
from decimal import Decimal as D, ROUND_DOWN, ROUND_HALF_EVEN
sys.argv = [sys.argv[0], sys.argv[1]]
with contextlib.redirect_stdout(io.StringIO()):
    G = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "dagilim_kontrol.py"))
P, d = G["P"], G["d"]
pv = P.p_vix.to_numpy(); bay = np.zeros(len(pv), bool)
for i in range(252, len(pv)):
    bay[i] = pv[i] >= np.quantile(pv[i - 252:i], 0.8)
oy = np.array([bay[max(0, i - 19):i + 1].sum() >= 11 if i >= 19 else False for i in range(len(bay))])
BAY = {"rank": pd.Series(bay, index=P.index), "vote": pd.Series(oy, index=P.index)}
K = lambda v: v.quantize(D("0.01"), rounding=ROUND_HALF_EVEN)


def defter(fiyat, w, sabit, oran):
    nakit, q = D(500), D(0); nav = [500.]; emir = 0; eski = None
    for i in range(len(fiyat)):
        f = D(repr(float(fiyat[i]))); hedef = D(repr(float(w[i]))) if i < len(w) else D(0)
        if hedef != eski:
            fark = hedef * (nakit + q * f - sabit) - q * f; sg = 1 if fark > 0 else -1
            u = (abs(fark) / (f * (1 + sg * oran * hedef))).quantize(D("0.000001"), rounding=ROUND_DOWN) * sg
            br = K(abs(u) * f); nakit -= sg * br + K(sabit + oran * br); q += u; emir += 1; eski = hedef
            if nakit < 0 or q < 0:
                raise RuntimeError("eksi")
        nav.append(float(nakit + q * f))
    if q != 0:
        raise RuntimeError("tasfiye")
    return np.array(nav), emir


SEN = [(D(0), D(0)), (D("1.50"), D(0)), (D(0), D("0.001")), (D("1.50"), D("0.001"))]
R = {k: [] for k in ("hold", "rank", "vote")}
for j in range(20):
    Z = P.loc["2016":].iloc[j:]; fiyat = d.SPY.loc[Z.index].to_numpy()[1:]; n = len(fiyat) - 1
    for k in R:
        bl = np.zeros(-(-n // 20), bool) if k == "hold" else BAY[k].loc[Z.index].to_numpy()[:n:20]
        w = np.repeat(np.where(bl, 0.5, 1.0), 20)[:n]
        sonuc = [defter(fiyat, w, *c) for c in SEN]
        a, b, c, dd_ = [v[0][-1] for v in sonuc]; nav = sonuc[3][0]
        R[k].append(dict(net=dd_, bedava=a, sabit_yalniz=b, oran_yalniz=c, emir=sonuc[3][1],
                         dus=100 * (nav / np.maximum.accumulate(nav) - 1).min(),
                         sabit=((a - b) + (c - dd_)) / 2, oransal=((a - c) + (b - dd_)) / 2))
R = {k: pd.DataFrame(v) for k, v in R.items()}
print("ilk başlangıç net:", {k: (round(v.net[0], 2), round(v.dus[0], 2), int(v.emir[0])) for k, v in R.items()})
for k in ("rank", "vote"):
    for sut in ("bedava", "sabit_yalniz", "oran_yalniz", "net"):
        g = R[k][sut] - R["hold"][sut]
        print(f"{k} − SPY [{sut}]: geçtiği {int((g > 0).sum())}/20, medyan fark {np.median(g):+.3f} $")
print("rank ortalama sürtünme: sabit", round(R["rank"].sabit.mean(), 4), "oransal", round(R["rank"].oransal.mean(), 4),
      "toplam", round((R["rank"].bedava - R["rank"].net).mean(), 4))
az = R["vote"].emir < R["rank"].emir; yuk = R["vote"].net > R["rank"].net; sig = R["vote"].dus > R["rank"].dus
print(f"çoğunluk vs sıra: daha az emir {az.sum()}/20, daha yüksek son {yuk.sum()}/20, daha sığ düşüş {sig.sum()}/20, üçü birden {(az & yuk & sig).sum()}/20")
print("medyan net son / düşüş:", {k: (round(np.median(v.net), 3), round(np.median(v.dus), 2)) for k, v in R.items()})
ek = (R["rank"].bedava - R["rank"].net) - (R["hold"].bedava - R["hold"].net)
acik = R["hold"].net - R["rank"].net
print(f"SPY sürtünmesi ort. {(R['hold'].bedava - R['hold'].net).mean():.4f} $, ek sürtünme ort. {ek.mean():.4f} $, "
      f"ort. net açık {acik.mean():.4f} $, ek sürtünme payı {ek.mean() / acik.mean():.4f}")
