"""#21 risk21ai bağımsız tekrarı: 'yavaş' RV kuralı — ilk alarm hedeflerinin (1 / 0,5) önceki 252 seanslık ortalamasına her 63 seansta
bir dengele. Isıtılmış hedef yolu (sıcak): ilk alarm kuralı 2013 başından kesintisiz çalışır (başlangıçta sıfırlanmaz).
Hiza: Zj karar günü k (k = 0, 63, 126, …) için hedef = sıcak hedeflerin k'dan ÖNCEKİ 252 seanslık ortalaması (k günü hariç); emir
Zj gün k+1 kapanışında (fiyat[k]); her karar gününde hedef aynı olsa da dengelenir, brüt ≤ ücret ise emir atlanır; son gün tasfiye.
Ek kontroller: (a) ortalama k gününü İÇERİRSE sonuç; (b) defter iki ayrı uygulamayla: rv_sabit_kontrol.defter ve hesap500.py
sabitleri/yuvarlamalarıyla yazılmış genel ağırlıklı döngü (hesap500 yalnız 0,5/1 ve 20 seanslık takvim kabul ettiği için doğrudan çağrılamaz).
Ölçüt (üçüncü taraf ön tanımı): yavaş kural net son bakiye, düşüş ve Sharpe0'da mevcut RV'yi aynı ≥15/20 başlangıçta geçmeli.
Çalıştır: python3 -I yavas_kural_kontrol.py yahoo.csv > ../sonuc/yavas_kural.txt"""
import os, io, sys, runpy, contextlib
import numpy as np
from decimal import Decimal as D, ROUND_DOWN

BURA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURA)
from ilk_alarm_kural import kural_agirlik
import hesap500 as H

with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    M = runpy.run_path(os.path.join(BURA, "rv_sabit_kontrol.py"), run_name="rv_sabit")
spy, R, Zg, defter = M["spy"], M["R"], M["Zg"], M["defter"]
G = defter.__globals__

rvb = R["rv"].loc["2013":"2025"]
sicak = kural_agirlik(rvb.to_numpy())[0]; konum = {t: i for i, t in enumerate(rvb.index)}


def hesap500_genel(fiyat, w, dengele, kurus=True):
    """hesap500.hesap 'sonra' kipinin formülü (SAB, ORAN, PAY, kr), genel ağırlık ve dengeleme günleriyle; brüt ≤ ücret emri atlanır."""
    nakit, q, eski, n = D(500), D(0), None, 0
    for k in range(len(fiyat)):
        f = D(repr(float(fiyat[k]))); son = k == len(w)
        h = D(0) if son else D(repr(float(w[k])))
        if son or h != eski or dengele[k]:
            delta = h * (nakit + q * f - H.SAB) - q * f
            u = (abs(delta) / (f * (1 + (H.ORAN * h if delta > 0 else -H.ORAN * h)))).quantize(H.PAY, rounding=ROUND_DOWN) * (1 if delta > 0 else -1)
            if son:
                u = -q
            u = H.alim_sinirla(nakit, u, f, kurus, H.SAB, H.ORAN)
            brut = H.kr(abs(u) * f, kurus); ucret = H.kr(H.SAB + brut * H.ORAN, kurus)
            if brut > ucret or son:
                nakit -= (brut if u > 0 else -brut) + ucret; q += u; n += 1
            eski = h
    return nakit, n


def olc(Zj, nav, agr):
    r = np.diff(nav) / nav[:-1]
    return [nav[-1], 100 * (nav / np.maximum.accumulate(nav) - 1).min(), np.sqrt(252) * r.mean() / r.std(), 100 * agr[1:-1].mean()]


S = {k: [] for k in ("yavaş", "yavaş(bugün dahil)", "rv", "sıcak rv", "al-tut")}; brut = {k: [] for k in S}; emir = {k: [] for k in S}; esit = 0
for j in range(20):
    Zj = Zg.iloc[j:]; fiyat = spy.loc[Zj.index].to_numpy()[1:]; n = len(fiyat) - 1
    gi = np.array([konum[t] for t in Zj.index[:n]])
    kar = np.zeros(n + 1, bool); kar[0:n:63] = True
    W = {}
    for ad, dahil in (("yavaş", 0), ("yavaş(bugün dahil)", 1)):
        w = np.empty(n); h = None
        for k in range(n):
            if kar[k]:
                g = gi[k]; h = float(sicak[g - 252 + dahil:g + dahil].mean())
            w[k] = h
        W[ad] = (w, kar)
    W["rv"] = (kural_agirlik(R["rv"].loc[Zj.index].to_numpy()[:n])[0], np.zeros(n + 1, bool))
    W["sıcak rv"] = (sicak[gi], np.zeros(n + 1, bool))
    W["al-tut"] = (np.ones(n), np.zeros(n + 1, bool))
    for ad, (w, dg) in W.items():
        nav, agr, em, _ = defter(fiyat, w, dg); S[ad].append(olc(Zj, nav, agr)); emir[ad].append(em)
        G["SABIT"], G["ORAN"] = D(0), D(0)
        try:
            brut[ad].append(defter(fiyat, w, dg)[0][-1])
        finally:
            G["SABIT"], G["ORAN"] = D("1.50"), D("0.001")
        if ad == "yavaş":
            son, en = hesap500_genel(fiyat, w, dg)
            esit += int(abs(float(son) - nav[-1]) < 1e-9 and en == em)
print(f"yavaş defter: rv_sabit_kontrol.defter ile hesap500 sabitli genel döngü son bakiye ve emir sayısı eşit: {esit}/20")
print("20 başlangıç medyanı: net son $ / düşüş % / Sharpe0 / ort. ağırlık % / emir / masrafsız son $")
for ad in S:
    m = np.median(np.array(S[ad]), axis=0)
    print(f"   {ad:19s} {m[0]:9.3f} / {m[1]:8.3f} / {m[2]:6.4f} / {m[3]:7.3f} / {np.median(emir[ad]):3g} / {np.median(brut[ad]):9.3f}")
X = {k: np.array(v) for k, v in S.items()}; B = {k: np.array(v) for k, v in brut.items()}
for ref in ("rv", "sıcak rv", "al-tut"):
    for ad in ("yavaş", "yavaş(bugün dahil)"):
        d = X[ad] - X[ref]; k3 = d[:, :3] > 0
        print(f"   {ad} − {ref}: son {k3[:, 0].sum()}/20, düşüş {k3[:, 1].sum()}/20, Sharpe0 {k3[:, 2].sum()}/20, üçü {k3.all(1).sum()}/20 | "
              f"net fark medyan {np.median(d[:, 0]):+.3f} $, masrafsız {np.median(B[ad] - B[ref]):+.3f} $")
