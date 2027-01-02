"""#21 risk21ce (#89) bağımsız tekrarı: her pozitif kümenin (#87/#88 kümeleri) ilk %5 ihlal kapanışına girerken gerçekleşen SPY payı.
İhlal günü: kümedeki pozitif kararlardan herhangi birinin penceresinde (t+2…t+21) kapanışın o kararın t+1 kapanışının %95'ine ilk
indiği seans (takvim taramasıyla, en erken). Korunmuş = ihlalden önceki kapanışta gerçekleşen pay (q·f/nav, Decimal defter_pay) < %60.
Pay: p ≥ 0,20 temiz günde 20 seans yarım pay (kural_agirlik), 500 $, 1,50 $ + %0,1, 20 başlangıç.
Ölçüt (üçüncü taraf): RV'nin korunmuş küme sayısı ≥ VIX'in ve ≥ küme sayısının yarısı, ≥ 15/20 başlangıçta, 2019-22 ve 2023-25. 2026 tanı.
Çalıştır: python3 -I ilk_ihlal_pay_kontrol.py yahoo.csv > ../sonuc/ilk_ihlal_pay.txt"""
import os, io, sys, runpy, contextlib
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ihlal_ortak import donem_kapsama, birincil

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
    t = T.loc[a_:b_]; F = t.fiyat.to_numpy()
    D = donem_kapsama(t, FT, T.index.get_loc(t.index[0]), MOD, kural_agirlik, DP); K, ihl = D["K"], D["ihl"]
    print(f"{a_}-{b_}: {len(K)} küme (ihlali dönem dışında kalan {D['dis']}), ilk ihlal günleri {[str(t.index[h].date()) for h in ihl]}; "
          f"ihlalden önce pozisyon alınamayan küme-başlangıç {int(len(K) * 20 - D['n'].sum())}")
    b = t; al = (b.temiz & (b.prv >= 0.2)).to_numpy()
    for g, h, o in zip(K, ihl, D["ilk"].get("rv_pay", [])):
        print(f"   RV {t.index[h].date()}: kümede ham alarm {int(al[np.array(g)].any())}, önceki kapanışta pay %{100 * o:.2f}, ihlal günü SPY %{100 * (F[h] / F[h - 1] - 1):+.2f}")
    for k in MOD:
        print(f"   {k:8s} korunmuş küme en az {D['c'][k].min()} en çok {D['c'][k].max()} / {len(K)}; ilk başlangıç {D['ilk'][k]}")
    print(f"   ölçütü sağlayan başlangıç {int(D['olc'].sum())}/20 → {D['karar']}"); gec.append(D["karar"])
print(f"birincil ölçüt: {birincil(gec[:2])}")
