"""#21 risk21cj (#94) bağımsız tekrarı: #93 modellerinin eşikten bağımsız sıralama gücü, ortalama kesinlik (AP) ile.
AP kendi tanımımızla: olasılıklar büyükten küçüğe eşit değer grupları halinde sıralanır; her pozitif için kendi grubunun sonundaki
kümülatif kesinlik (pozitif / toplam); AP = pozitiflerin ortalaması. Olasılıklar sektor_cift_stres_kontrol.py'den (kendi eğitimimiz).
Dayanıklılık: #87 kümelerinden her biri tek tek çıkarılarak ve yıl yıl. Ölçüt (üçüncü taraf): aday (VIX + sektör çifti stresi) AP'si VIX
ve RV'den yüksek, 2019-22 ve 2023-25. Ekonomi #93'te (aynı olasılıklar) doğrulandı, burada yinelenmez.
Çalıştır: python3 -I ortalama_kesinlik_kontrol.py yahoo.csv > ../sonuc/ortalama_kesinlik.txt"""
import os, io, sys, runpy, contextlib
import numpy as np, pandas as pd

BURA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURA)
sys.argv = sys.argv[:2]
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    S = runpy.run_path(os.path.join(BURA, "sektor_cift_stres_kontrol.py"), run_name="cift")
T = S["T"]; MOD = ["vix", "rv", "term", "credit", "breadth", "cift"]


def ap(y, p):
    y = np.asarray(y, float); p = np.asarray(p, float)
    if not 0 < y.sum() < len(y): return np.nan
    o = np.argsort(-p, kind="stable"); ys, ps = y[o], p[o]; top = 0; poz = 0; kes = []
    i = 0
    while i < len(ps):
        j = i
        while j + 1 < len(ps) and ps[j + 1] == ps[i]: j += 1
        g = ys[i:j + 1]; top += len(g); poz += g.sum(); kes += [poz / top] * int(g.sum()); i = j + 1
    return float(np.mean(kes))


assert np.isnan(ap([0, 0, 0], [1, 1, 1])) and abs(ap([1, 0, 1], [2, 2, 1]) - 7 / 12) < 1e-12 and abs(ap([1, 0, 0, 1], [4, 3, 2, 1]) - (1 + 0.5) / 2) < 1e-12
gec = []
for a_, b_ in (("2019", "2022"), ("2023", "2025"), ("2026", "2026")):
    t = T.loc[a_:b_]; q = t[t.temiz & t.y.notna()]; yy = q.y.to_numpy()
    konum = np.flatnonzero(t.index.isin(q.index)); pz = np.flatnonzero(yy == 1); K = []
    for i in pz:
        (K[-1].append(i) if K and konum[i] - konum[K[-1][-1]] < 20 else K.append([i]))
    A = {k: ap(yy, q["p" + k]) for k in MOD}
    print(f"{a_}-{b_}: {len(q)} gün, {int(yy.sum())} pozitif, {len(K)} küme")
    for k in MOD: print(f"   {k:8s} AP {A[k]:.7f} | ortalama olasılık {q['p' + k].mean():.7f}")
    gec.append(A["cift"] > A["vix"] and A["cift"] > A["rv"])
    for ref in ("vix", "rv"):
        sil = [ap(np.delete(yy, g), np.delete(q["pcift"].to_numpy(), g)) - ap(np.delete(yy, g), np.delete(q["p" + ref].to_numpy(), g)) for g in K]
        yil = [ap(b.y, b.pcift) - ap(b.y, b["p" + ref]) for _, b in q.groupby(q.index.year)]; yil_ = [x for x in yil if np.isfinite(x)]
        print(f"   cift − {ref}: küme çıkarınca artı {sum(x > 0 for x in sil)}/{len(sil)} {np.round(sil, 5).tolist()}; yıl yıl artı {sum(x > 0 for x in yil_)}/{len(yil_)} {np.round(yil, 5).tolist()}")
print(f"birincil ölçüt (AP VIX ve RV'den yüksek, iki dönem): {'GEÇTİ' if gec[0] and gec[1] else 'GEÇMEDİ'}")
