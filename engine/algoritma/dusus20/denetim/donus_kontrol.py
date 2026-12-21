"""#21 denetimi · üçüncü taraf risk21f erken dönüş kuralının bağımsız tekrarı (Decimal defter).
Kural: 20 karar seansında bir p≥0,20 → %50, değilse %100. %50'deyken:
  zaman  : karar döngüsünün 5. seansında %100'e dön (koşulsuz).
  kirilim: kapanış önceki 5 kapanışın en yükseğini aşarsa %100'e dön. `i >= 5` yalnız serinin başında 5 seans
           bekletir; döngü içinde bekleme yok, karardan bir seans sonra da dönülebilir. Sentetik örnek (risk21f
           schedule ile doğrulandı): 45 seans fiyat 1, 21. seans 2, olasılık hep 0,3 → {0: %50, 21: %100, 40: %50};
           20. seansta %50 kararı, 21. seansta kırılımla dönüş.
Sinyal t kapanışı → işlem t+1 kapanışı; hedef ücret sonrası; brüt/ücret kuruşa; son gün tasfiye.
python3 -I donus_kontrol.py yahoo.csv risk21d.py
"""
import contextlib, io, os, runpy, sys
import numpy as np, pandas as pd
from decimal import Decimal as D, ROUND_DOWN, ROUND_HALF_EVEN
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hesap500 import takvim_denetle, olasilik_denetle

c2 = lambda v: v.quantize(D("0.01"), rounding=ROUND_HALF_EVEN)
yahoo, r21d = sys.argv[1], sys.argv[2]
sys.argv = ["risk21d.py", yahoo]
with contextlib.redirect_stdout(io.StringIO()):
    z = runpy.run_path(r21d)["z"]
s = pd.read_csv(yahoo, index_col=0, parse_dates=True).sort_index().loc["2006":].dropna(subset=["SPY"]).round(6).SPY
takvim_denetle(z, s)
for _k in ("pvix", "prv"):
    olasilik_denetle(z, _k)


def hedefler(gun, k, kural):
    """Karar günü → hedef ağırlık (yalnız değişimler)."""
    px = s.loc[gun]; h = {}; durum = None
    for i in range(len(gun) - 1):                       # son günde karar yok (işlem günü kalmıyor)
        hedef = durum
        if i % 20 == 0:
            hedef = 0.5 if z.at[gun[i], "p" + k] >= 0.20 else 1.0
        elif durum == 0.5:
            if kural == "zaman" and i % 20 == 5:
                hedef = 1.0
            if kural == "kirilim" and i >= 5 and px.iloc[i] > px.iloc[i - 5:i].max():
                hedef = 1.0
        if hedef != durum:
            h[gun[i]] = durum = hedef
    return h


def defter(gun, h):
    nakit, q = D(500), D(0); V = []; emir = 0
    for j in range(1, len(gun)):
        f = D(repr(float(s.loc[gun[j]])))
        w = h.get(gun[j - 1])
        if w is not None and j < len(gun) - 1:
            w = D(repr(w))
            delta = w * (nakit + q * f - D("1.5")) - q * f; sg = 1 if delta > 0 else -1
            u = (abs(delta) / (f * (1 + sg * w * D("0.001")))).quantize(D("0.000001"), rounding=ROUND_DOWN) * sg
            br = c2(abs(u) * f); nakit -= sg * br + c2(D("1.5") + br * D("0.001")); q += u; emir += 1
            if nakit < 0 or q < 0:
                raise RuntimeError("eksi bakiye")
        if j == len(gun) - 1:
            br = c2(q * f); nakit = nakit + br - c2(D("1.5") + br * D("0.001")); q = D(0); emir += 1
        V.append(float(nakit + q * f))
    a = np.r_[500., V]
    return V[-1], emir, 100 * (a / np.maximum.accumulate(a) - 1).min()


for k in ("vix", "rv"):
    son = {}
    for j in range(20):
        gun = z.index[j:]
        son[j] = {kr: defter(gun, hedefler(gun, k, kr)) for kr in ("eski", "zaman", "kirilim")}
    r0 = son[0]
    print(k, "ilk başlangıç:", {kr: (round(v[0], 2), v[1], round(v[2], 1)) for kr, v in r0.items()})
    kz = sum(son[j]["kirilim"][0] > son[j]["zaman"][0] for j in range(20))
    ke = sum(son[j]["kirilim"][0] > son[j]["eski"][0] for j in range(20))
    ortak = sum(son[j]["kirilim"][0] > son[j]["zaman"][0] and son[j]["kirilim"][0] > son[j]["eski"][0]
                and son[j]["kirilim"][2] >= son[j]["eski"][2] for j in range(20))
    print(k, f"20 başlangıç: kırılım > eski {ke}/20, kırılım > zaman {kz}/20, ortak (ikisini de geç + düşüş eskiden kötü değil) {ortak}/20")
