"""#21 risk21bx (#82) bağımsız tekrarı: olasılık × büyüklük. Etiket: t+2…t+21 en kötü kapanışın t+1 kapanışına göre kaybı, ≥ %5 ise kayıp, değilse 0.
RV olasılığı (ilk_alarm L) sabit; büyüklük yıllık, yalnız etiketi yıl başından önce biten ve kaybı > 0 olan günlerde en küçük kareler (log VIX;
vade/kredi/genişlik VIX ile), [%5, %100]'e kırpılır. Beklenen kayıp = p_RV × büyüklük; sabit = p_RV × eğitim ortalaması. Birincil (üçüncü taraf): vade
MSE'si sabitten ve VIX'ten düşük, 2019-22 ve 2023-25. Ekonomik: temiz günde beklenen kayıp (vade) ≥ 0,20 × eğitim ortalaması → 20 seans yarım;
son ve Sharpe0 yüksek, DD daha derin değil, RV'ye ve al-tuta ≥ 15/20. 2026 tanı.
Çalıştır: python3 -I kayip_buyukluk_kontrol.py yahoo.csv > ../sonuc/kayip_buyukluk.txt"""
import os, io, sys, runpy, contextlib
import numpy as np, pandas as pd

BURA = os.path.dirname(os.path.abspath(__file__))
sys.argv = sys.argv[:2]
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    Y = runpy.run_path(os.path.join(BURA, "yil2026_kontrol.py"), run_name="y26")
X, Xa, Z, H, Th, spy, istat, defter2, kural_agirlik, OZ, Pt, corp = (Y[a] for a in "X Xa Z H Th spy istat defter2 kural_agirlik OZ Pt corp".split())
c = spy.to_numpy(); g = spy.index; N = len(c)
kay = pd.Series(np.nan, g)
for i in range(N - 21):
    v = 1 - c[i + 2:i + 22].min() / c[i + 1]; kay.iloc[i] = v if v >= 0.05 else 0.0
assert ((kay.reindex(X.index) > 0) == (X.y == 1)).all()
T = pd.concat([pd.DataFrame({"fiyat": spy.loc[H.index], "temiz": Th, "prv": Pt[("L", "rv")].loc[H.index]}, index=H.index), Z[["fiyat", "temiz", "prv"]]])
T["kay"] = kay.reindex(T.index).where(X.y.reindex(T.index).notna())   # olgun etiketi olmayan günler puansız
for yil in range(2019, 2027):
    ix = T.index[T.index.year == yil]; tr = X.index[(X.bit < ix[0]).to_numpy()]; assert X.bit.loc[tr].max() < ix[0]
    poz = tr[(kay.loc[tr] > 0).to_numpy()]; ort = kay.loc[poz].mean(); p = T.loc[ix, "prv"].to_numpy()
    T.loc[ix, "sabit"] = ort * p; T.loc[ix, "esik"] = 0.2 * ort
    for k in OZ:
        kol = [k] if k in ("vix", "rv") else ["vix", k]
        A = np.c_[np.ones(len(poz)), Xa.loc[poz, kol].to_numpy()]; b = np.linalg.lstsq(A, kay.loc[poz].to_numpy(), rcond=None)[0]
        T.loc[ix, "bk_" + k] = p * np.clip(b[0] + Xa.loc[ix, kol].to_numpy() @ b[1:], 0.05, 1)
tol = 1e-9
for a_, b_ in (("2019", "2022"), ("2023", "2025"), ("2026", "2026")):
    t = T.loc[a_:b_].copy(); q = t[t.temiz & t.kay.notna()]
    E = {k: float(((100 * (q[k] - q.kay)) ** 2).mean()) for k in ["sabit"] + ["bk_" + k for k in OZ]}
    print(f"{a_}-{b_}: uygun gün {len(q)}, kayıp günü {int((q.kay > 0).sum())}; beklenen kayıp MSE (yüzde puan²) / ortalama sapma: "
          + ", ".join(f"{k} {E[k]:.6f}/{float((100 * (q[k] - q.kay)).mean()):+.6f}" for k in E))
    t["tetik"] = t.temiz & (t.bk_term >= t.esik); print(f"   aday günü değişen (temiz günlerde) {int((t.temiz & ((t.prv >= 0.2) != (t.bk_term >= t.esik))).sum())}")
    R = {}
    for j in range(20):
        b = t.iloc[j:]; m = len(b) - 2
        for k in ("al-tut", "rv", "büyüklük"):
            f = np.zeros(m, bool) if k == "al-tut" else ((b.temiz & (b.prv >= 0.2)) if k == "rv" else b.tetik).to_numpy()[:m]
            s = kural_agirlik(f)[0] == 0.5; nav = defter2(b.fiyat.to_numpy()[1:], 1 - 0.5 * s)[0]; R.setdefault(k, []).append(istat(nav, b.index))
            if j == 0 and k != "al-tut":
                for bs, bt in np.flatnonzero(np.diff(np.r_[False, s, False])).reshape(-1, 2):
                    al = s.copy(); al[bs:bt] = False
                    print(f"   {k} {b.index[bs + 1].date()} → {b.index[bt + 1].date()}: sonda etki {nav[-1] - defter2(b.fiyat.to_numpy()[1:], 1 - 0.5 * al)[0][-1]:+.2f} $")
    R = {k: np.array(v) for k, v in R.items()}
    for k, v in R.items():
        md = np.median(v, 0); print(f"   {k:9s} son {md[0]:.3f}, DD {md[1]:.4f}, Sharpe0 {md[2]:.5f}")
    ok = np.ones(20, bool)
    for ref in ("rv", "al-tut"):
        dl = R["büyüklük"] - R[ref]; gg = (dl[:, 0] > tol) & (dl[:, 1] >= -tol) & (dl[:, 2] > tol); ok &= gg; print(f"   büyüklük − {ref}: {int(gg.sum())}/20")
    print(f"   birincil (vade MSE < sabit ve VIX): {E['bk_term'] < min(E['sabit'], E['bk_vix'])}; ekonomik birlikte {int(ok.sum())}/20")
