"""#21 risk21br bağımsız tekrarı: ilk %5 ihlalinden (önceki 20 seansta ihlal yok) sonra ek %5 düşüş. Olay günü t: kapanış ≤ önceki 20 seans zirvesinin
%95'i ve t−20…t−1 arası ihlal yok. Etiket (her yerde aynı): t+2…t+21 kapanışlarından biri ≤ 0,95 × t+1 kapanışı. Model: yalnız etiketi olay yılından önce
biten geçmiş ilk ihlal olaylarıyla (2008-05-08 sonrası) eğitilen ilk_alarm.fit (VIX, RV tek; vade/kredi/genişlik VIX ile). Taban: eğitim olaylarının sıklığı.
Birincil ölçüt (üçüncü taraf): kredi Brier ve MCB'de hem VIX'ten hem RV'den düşük, 2019-22 VE 2023-25. Ekonomik ölçüt: RV kuralı (temiz & p ≥ 0,20)
+ olay günü olay olasılığı ≥ 0,20 ise ek blok; son, DD, Sharpe0 üçü de mevcut kuraldan iyi ≥ 15/20 (2019-25). 2026 yalnız tanı.
Çalıştır: python3 -I ilk_ihlal_kontrol.py yahoo.csv > ../sonuc/ilk_ihlal.txt"""
import os, io, sys, runpy, contextlib
import numpy as np, pandas as pd

BURA = os.path.dirname(os.path.abspath(__file__))
sys.argv = sys.argv[:2]
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    Y = runpy.run_path(os.path.join(BURA, "yil2026_kontrol.py"), run_name="y26")
X, Xa, Z, H, Th, ph, spy, istat, defter2, kural_agirlik, corp, fit, OZ, ihlal = (
    Y[a] for a in "X Xa Z H Th ph spy istat defter2 kural_agirlik corp fit OZ ihlal".split())
sig = lambda z: 1 / (1 + np.exp(-z)); g = spy.index; c = spy.to_numpy()
ilk = np.array([ihlal[i] and not ihlal[i - 20:i].any() if i >= 20 else False for i in range(len(c))])
E_tum = pd.DatetimeIndex(g[ilk]); E_tum = E_tum[E_tum >= pd.Timestamp("2008-05-08")]
etk = X.y.reindex(E_tum); bit = X.bit.reindex(E_tum)
E = pd.DataFrame(index=E_tum[(E_tum.year >= 2019) & (E_tum <= Z.index[-1])]); E["y"] = etk.reindex(E.index)
pos = {t: i for i, t in enumerate(g)}
E["son20"] = [c[pos[t] + 21] / c[pos[t] + 1] - 1 if pos[t] + 21 < len(c) else np.nan for t in E.index]
for yil in sorted(set(E.index.year)):
    bas = Z.index[0] if yil == 2026 else H.index[H.index.year == yil][0]
    tr = E_tum[(bit < bas).to_numpy() & etk.notna().to_numpy()]; trd = Xa.loc[tr].assign(y=etk.loc[tr])
    assert bit.loc[tr].max() < bas and trd.y.nunique() == 2
    ix = E.index[E.index.year == yil]; E.loc[ix, "ptaban"] = trd.y.mean()
    for k in OZ: E.loc[ix, "p" + k] = sig(fit(trd, k)(Xa.loc[ix]))
    print(f"{yil} eğitim olayı {len(tr)}, pozitif {int(trd.y.sum())}")
print(E.round(5).to_string())
MOD = OZ + ["taban"]; gec = []
for a, b in (("2019", "2022"), ("2023", "2025"), ("2019", "2025"), ("2026", "2026")):
    q = E.loc[a:b].dropna(subset=["y"]); yy = q.y.to_numpy(); S = {k: corp(q["p" + k].to_numpy(), yy)[:2] for k in MOD}
    print(f"{a}-{b}: olay {len(q)}, ek düşüş {int(yy.sum())}, 20. seans artı {int((q.son20 > 0).sum())}; Brier / MCB: " + ", ".join(f"{k} {S[k][0]:.6f}/{S[k][1]:.6f}" for k in MOD))
    gec.append(all(S["credit"][i] < min(S["vix"][i], S["rv"][i]) for i in (0, 1)))
    if (a, b) == ("2019", "2025"):
        kr = q.pcredit.to_numpy() >= 0.2
        print(f"   kredi ≥ 0,20: alarm {int(kr.sum())}, yakalanan ek düşüş {int((kr & (yy == 1)).sum())}/{int(yy.sum())}, yanlış alarm {int((kr & (yy == 0)).sum())}")
print(f"tahmin ölçütü (2019-22 ve 2023-25): {gec[0] and gec[1]}")
for ad, Dn in (("2019-25", pd.DataFrame({"fiyat": spy.loc[H.index], "temiz": Th, "p": ph}, index=H.index)),
               ("2026", pd.DataFrame({"fiyat": Z.fiyat, "temiz": Z.temiz, "p": Z.prv}))):
    taban = Dn.temiz.to_numpy() & (Dn.p.to_numpy() >= 0.2); R = {}
    for k in ["al-tut", "kural"] + OZ:   # kural = mevcut RV kuralı; OZ satırları = kural + o modelin olay alarmı
        bay = np.zeros(len(Dn), bool) if k == "al-tut" else taban if k == "kural" else taban | (E["p" + k].reindex(Dn.index).fillna(0).to_numpy() >= 0.2)
        rows = []
        for j in range(20):
            b = Dn.iloc[j:]; w = kural_agirlik(bay[j:][:len(b) - 2])[0]; nav, emir, ucret = defter2(b.fiyat.to_numpy()[1:], w)
            rows.append(istat(nav, b.index) + [emir, float(ucret)])
        R[k] = np.array(rows); md = np.median(R[k], 0)
        print(f"{ad} {k:8s} medyan son {md[0]:.3f} $, DD {md[1]:.4f}%, Sharpe0 {md[2]:.4f}, emir {md[4]:.0f}, ücret {md[5]:.3f} $; zarar eden başlangıç {int((R[k][:, 0] < 500).sum())}")
    dd = R["credit"][:, :3] - R["kural"][:, :3]; kz = dd > 0
    print(f"{ad} kredi − kural kazanılan: son {int(kz[:, 0].sum())}, DD {int(kz[:, 1].sum())}, Sharpe0 {int(kz[:, 2].sum())}, üçü birden {int(kz.all(1).sum())}/20; "
          f"son farkı medyanı {np.median(dd[:, 0]):+.3f} $")
