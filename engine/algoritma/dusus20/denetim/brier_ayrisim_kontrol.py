"""#21 risk21cd (#88) bağımsız tekrarı: RV'nin VIX'e göre Brier kazancını pozitif (düşüş penceresi) ve negatif günlere ayırma; %20 eşiğinde
ham alarm (soğuma öncesi) doğru/yanlış gün sayısı ve en az bir alarm içeren pozitif küme sayısı (#87 kümeleri: etiket pencereleri örtüşen
pozitifler). Olasılıklar dondurulmuş (Pt, yeniden eğitim yok). Ekonomi: p ≥ 0,20 temiz günde 20 seans yarım pay, 500 $, Decimal defter2,
20 başlangıç; al-tuta karşı son, Sharpe0 yüksek ve DD daha derin değil (1e-9 toleransla; toleranssız sayı da yazılır).
Ölçüt (üçüncü taraf, dar): RV'nin toplam BS'si VIX'ten düşük, pozitif günlerdeki kazancı > 0 ve alarmlı küme sayısı VIX'ten az değil; 2019-22 ve 2023-25.
Çalıştır: python3 -I brier_ayrisim_kontrol.py yahoo.csv > ../sonuc/brier_ayrisim.txt"""
import os, io, sys, runpy, contextlib
import numpy as np, pandas as pd

BURA = os.path.dirname(os.path.abspath(__file__))
sys.argv = sys.argv[:2]
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    Y = runpy.run_path(os.path.join(BURA, "yil2026_kontrol.py"), run_name="y26")
    C = runpy.run_path(os.path.join(BURA, "corp_kontrol.py"), run_name="corp")
Z, H, Th, spy, defter2, kural_agirlik, Pt, istat = (Y[a] for a in "Z H Th spy defter2 kural_agirlik Pt istat".split())
corp = C["corp"]
MOD = ["vix", "rv", "term", "credit", "breadth"]
A = pd.DataFrame({"fiyat": spy.loc[H.index], "temiz": Th, "y": H.y, **{"p" + k: Pt[("L", k)].loc[H.index] for k in MOD}}, index=H.index)
T = pd.concat([A, Z[A.columns]])
gec = []
sayi = lambda d, e: int(((d[:, 0] > e) & (d[:, 1] >= -e) & (d[:, 2] > e)).sum())   # DD eşitliği kayan nokta gürültüsüyle ±1e-14 çıkabiliyor
for a_, b_ in (("2019", "2022"), ("2023", "2025"), ("2026", "2026")):
    t = T.loc[a_:b_]; q = t[t.temiz & t.y.notna()]; yy = q.y.to_numpy(); n = len(yy)
    konum = np.flatnonzero(t.index.isin(q.index)); K = []
    for i in np.flatnonzero(yy == 1):
        if K and konum[i] - konum[K[-1][-1]] < 20: K[-1].append(i)
        else: K.append([i])
    print(f"{a_}-{b_}: {n} gün, {int(yy.sum())} pozitif, {len(K)} küme {[len(g) for g in K]}")
    pv = q.pvix.to_numpy(); S = {}
    for k in MOD:
        p = q["p" + k].to_numpy(); bs, mcb = corp(p, yy)[:2]
        kaz_poz = sum(((pv[i] - 1) ** 2 - (p[i] - 1) ** 2) for i in range(n) if yy[i] == 1) / n
        kaz_neg = sum((pv[i] ** 2 - p[i] ** 2) for i in range(n) if yy[i] == 0) / n
        al = p >= 0.2; dg, yn = int((al & (yy == 1)).sum()), int((al & (yy == 0)).sum()); km = sum(al[g].any() for g in K)
        assert abs(kaz_poz + kaz_neg - (corp(pv, yy)[0] - bs)) < 1e-12
        S[k] = (bs, kaz_poz, km)
        print(f"   {k:8s} BS {bs:.8f} MCB {mcb:.8f} | VIX'e kazanç: pozitif günler {kaz_poz:+.8f}, diğer {kaz_neg:+.8f} | alarm doğru {dg}, yanlış {yn} | alarmlı küme {km}/{len(K)}")
    for g in K:
        print(f"      küme {q.index[g[0]].date()} ({len(g)} gün) alarmlı gün: " + " ".join(f"{k} {int((q['p' + k].to_numpy()[g] >= 0.2).sum())}" for k in MOD))
    gec.append(S["rv"][0] < S["vix"][0] and S["rv"][1] > 0 and S["rv"][2] >= S["vix"][2])
    R = {}
    for j in range(20):
        b = t.iloc[j:]; m = len(b) - 2; F = b.fiyat.to_numpy()
        for k in ["al-tut"] + MOD:
            w = np.ones(m) if k == "al-tut" else kural_agirlik((b.temiz & (b["p" + k] >= 0.2)).to_numpy()[:m])[0]
            R.setdefault(k, []).append(istat(defter2(F[1:], w)[0], b.index))
    R = {k: np.array(v) for k, v in R.items()}
    print("   al-tuta karşı (son yüksek, DD derin değil, Sharpe0 yüksek) başlangıç: " + ", ".join(
        f"{k} {sayi(R[k] - R['al-tut'], 1e-9)}/20 (toleranssız {sayi(R[k] - R['al-tut'], 0)})" for k in MOD))
print(f"dar birincil ölçüt: {'GEÇTİ' if gec[0] and gec[1] else 'GEÇMEDİ'}")
