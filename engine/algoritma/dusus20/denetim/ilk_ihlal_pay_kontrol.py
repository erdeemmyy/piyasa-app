"""#21 risk21ce (#89) bağımsız tekrarı: her pozitif kümenin (#87/#88 kümeleri) ilk %5 ihlal kapanışına girerken gerçekleşen SPY payı.
İhlal günü: kümedeki pozitif kararlardan herhangi birinin penceresinde (t+2…t+21) kapanışın o kararın t+1 kapanışının %95'ine ilk
indiği seans (takvim taramasıyla, en erken). Korunmuş = ihlalden önceki kapanışta gerçekleşen pay (q·f/nav, Decimal defter_pay) < %60.
Pay: p ≥ 0,20 temiz günde 20 seans yarım pay (kural_agirlik), 500 $, 1,50 $ + %0,1, 20 başlangıç.
Ölçüt (üçüncü taraf): RV'nin korunmuş küme sayısı ≥ VIX'in ve ≥ küme sayısının yarısı, ≥ 15/20 başlangıçta, 2019-22 ve 2023-25. 2026 tanı.
Çalıştır: python3 -I ilk_ihlal_pay_kontrol.py yahoo.csv > ../sonuc/ilk_ihlal_pay.txt"""
import os, io, sys, runpy, contextlib
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ihlal_ortak import kumeler, donem_ihlalleri

BURA = os.path.dirname(os.path.abspath(__file__))
sys.argv = sys.argv[:2]
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    Y = runpy.run_path(os.path.join(BURA, "yil2026_kontrol.py"), run_name="y26")
Z, H, Th, spy, kural_agirlik, Pt, DP = (Y[a] for a in "Z H Th spy kural_agirlik Pt DP".split())
MOD = ["vix", "rv", "term", "credit", "breadth"]
A = pd.DataFrame({"fiyat": spy.loc[H.index], "temiz": Th, "y": H.y, **{"p" + k: Pt[("L", k)].loc[H.index] for k in MOD}}, index=H.index)
T = pd.concat([A, Z[A.columns]])
gec = []; FT = T.fiyat.to_numpy()   # ihlal tam seride aranır (ihlal_ortak)
for a_, b_ in (("2019", "2022"), ("2023", "2025"), ("2026", "2026")):
    t = T.loc[a_:b_]; F = t.fiyat.to_numpy(); ok = (t.temiz & t.y.notna()).to_numpy()
    K = kumeler(np.flatnonzero(ok & (t.y.to_numpy() == 1)))
    ihl, ic, dis = donem_ihlalleri(FT, T.index.get_loc(t.index[0]), len(t), K); K = [K[k] for k in ic]; assert (ihl >= 21).all()
    print(f"{a_}-{b_}: {len(K)} küme (ihlali dönem dışında kalan {dis}), ilk ihlal günleri {[str(t.index[h].date()) for h in ihl]}")
    say = {k: [] for k in MOD}
    for j in range(20):
        b = t.iloc[j:]; n = len(b) - 2; Fb = b.fiyat.to_numpy()
        for k in MOD:
            w = kural_agirlik((b.temiz & (b["p" + k] >= 0.2)).to_numpy()[:n])[0]
            pay = DP(Fb[1:], w)[1]          # pay[m]: b'nin m+1. seansı kapanışından sonra gerçekleşen pay
            onceki = np.array([pay[h - j - 2] for h in ihl]); say[k].append(onceki < 0.6)
            if j == 0 and k == "rv":
                for g, h, o in zip(K, ihl, onceki):
                    print(f"   RV {t.index[h].date()}: kümede ham alarm {int((b['prv'].to_numpy()[np.array(g) - j] >= 0.2).any() and b['temiz'].to_numpy()[np.array(g) - j].any())}, "
                          f"önceki kapanışta pay %{100 * o:.2f}, ihlal günü SPY %{100 * (F[h] / F[h - 1] - 1):+.2f}")
    c = {k: np.array(v).sum(1) for k, v in say.items()}
    for k in MOD:
        print(f"   {k:8s} korunmuş küme en az {c[k].min()} en çok {c[k].max()} / {len(K)}; ilk başlangıç {np.array(say[k][0], int).tolist()}")
    g_ = (c["rv"] >= c["vix"]) & (2 * c["rv"] >= len(K)); print(f"   ölçütü sağlayan başlangıç {int(g_.sum())}/20"); gec.append(g_.sum() >= 15)
print(f"birincil ölçüt: {'GEÇTİ' if gec[0] and gec[1] else 'GEÇMEDİ'}")
