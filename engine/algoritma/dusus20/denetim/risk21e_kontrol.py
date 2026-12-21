"""#21 denetimi · ChatGPT risk21e (ca2a4f0d) ilk başlangıç rakamlarının bağımsız tekrarı.
Çalıştır: python3 -I risk21e_kontrol.py yahoo.csv risk21d.py   (risk21d.py = d5202af:engine/risk21d.py; yalnız tahminleri (z) almak için)
Ayrı Decimal defter: sinyal t kapanışı → işlem t+1 kapanışı; hedef ücret sonrası; brüt/ücret kuruşa; son gün tasfiye.
Ölçülen: son değer, gerçekleşen ortalama SPY payı (işlem sonrası kapanış ağırlığı, son gün hariç),
brüt zamanlama kovaryansı (Grinblatt–Titman) = 252·100·ort[(w_t − w̄)·r_{t→t+1}].
"""
import contextlib, io, runpy, sys
import numpy as np, pandas as pd
from decimal import Decimal as D, ROUND_DOWN, ROUND_HALF_EVEN

c2 = lambda v: v.quantize(D("0.01"), rounding=ROUND_HALF_EVEN)
yahoo, r21d = sys.argv[1], sys.argv[2]
sys.argv = ["risk21d.py", yahoo]
with contextlib.redirect_stdout(io.StringIO()):
    z = runpy.run_path(r21d)["z"]
s = pd.read_csv(yahoo, index_col=0, parse_dates=True).sort_index().loc["2006":].dropna(subset=["SPY"]).round(6).SPY


import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hesap500 import takvim_denetle, olasilik_denetle
takvim_denetle(z, s)
for _k in ("pvix", "prv"):
    olasilik_denetle(z, _k)   # tahmin takvimi = fiyat takvimi (eksik satır sinyali kaydırır)


def kos(k):
    gun = z.index; nakit, q, eski = D(500), D(0), None; W = []
    for j in range(1, len(gun)):
        f = D(repr(float(s.loc[gun[j]]))); i = j - 1
        if i % 20 == 0 and j < len(gun) - 1:
            w = D(1) if z.at[gun[i], "p" + k] < .2 else D("0.5")
            if w != eski:
                delta = w * (nakit + q * f - D("1.5")) - q * f; sg = 1 if delta > 0 else -1
                u = (abs(delta) / (f * (1 + sg * w * D("0.001")))).quantize(D("0.000001"), rounding=ROUND_DOWN) * sg
                br = c2(abs(u) * f); nakit -= sg * br + c2(D("1.5") + br * D("0.001")); q += u; eski = w
                if nakit < 0 or q < 0:
                    raise RuntimeError("eksi bakiye")
        if j < len(gun) - 1:
            W.append(float(q * f / (nakit + q * f)))
    br = c2(q * f); son = nakit + br - c2(D("1.5") + br * D("0.001"))
    W = np.array(W); p = s.loc[gun[1:]].to_numpy(); r = np.diff(p) / p[:-1]
    print(k, "son", son, "ort. SPY payı", round(W.mean(), 5), "GT yıllık puan", round(25200 * np.mean((W - W.mean()) * r), 3))


for k in ("vix", "rv"):
    kos(k)
