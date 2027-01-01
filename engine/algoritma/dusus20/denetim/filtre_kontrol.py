"""#21 risk21bq bağımsız tekrarı: temiz gün filtresi RV korumasını düşüş sırasında bastırıyor mu? Filtre: son 20 seansta önceki 20 seans zirvesinin
≤ %95'i kapanış varsa yeni yarım blok açılmaz. 'ham' = filtre yok (p ≥ 0,20). Dönemler: 2019-25 (yıllık yeniden eğitilen L tahminleri, ilk_alarm)
ve 2026 (eğitim dışı, araştırmada kısmen kullanılmış; yil2026_kontrol ile aynı tahmin). 500 $, 1,50 $ + %0,1, Decimal defter2, 20 başlangıç.
Ölçüt (üçüncü taraf): ham, RV'ye göre hem düşüş hem Sharpe0 daha iyi ≥ 15/20, iki dönemde de. 5 Kasım satırı yalnız sonradan tanı.
Çalıştır: python3 -I filtre_kontrol.py yahoo.csv > ../sonuc/filtre.txt"""
import os, io, sys, runpy, contextlib
import numpy as np, pandas as pd

BURA = os.path.dirname(os.path.abspath(__file__))
sys.argv = sys.argv[:2]
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    Y = runpy.run_path(os.path.join(BURA, "yil2026_kontrol.py"), run_name="y26")
Z, H, Th, ph, spy, istat, defter2, kural_agirlik = (Y[a] for a in "Z H Th ph spy istat defter2 kural_agirlik".split())
D26 = pd.DataFrame({"fiyat": Z.fiyat, "temiz": Z.temiz, "p": Z.prv})
D19 = pd.DataFrame({"fiyat": spy.loc[H.index], "temiz": Th, "p": ph}, index=H.index)


def kos(b, tur):
    m = len(b) - 2
    bay = np.zeros(len(b), bool) if tur == "al-tut" else (b.p.to_numpy() >= 0.2) & (b.temiz.to_numpy() if tur == "rv" else True)
    w, bas = kural_agirlik(bay[:m]); nav, emir, ucret = defter2(b.fiyat.to_numpy()[1:], w)
    return nav, w, bas, emir, float(ucret)


def tepe_dip(nav):
    dd = nav / np.maximum.accumulate(nav) - 1; t = int(dd.argmin()); return int(nav[:t + 1].argmax()), t


for ad, Dn in (("2019-25", D19), ("2026", D26)):
    R = {}
    for tur in ("al-tut", "rv", "ham"):
        rows = []
        for j in range(20):
            b = Dn.iloc[j:]; nav, w, bas, emir, ucret = kos(b, tur); rows.append(istat(nav, b.index) + [emir, ucret])
            if j == 0 and ad == "2026":
                h, t = tepe_dip(nav)
                print(f"{ad} {tur} j=0: kendi düşüşü {b.index[h].date()} → {b.index[t].date()} ({100 * (nav[t] / nav[h] - 1):.4f}%), blok başları {[str(b.index[i].date()) for i in bas]}")
                if tur == "al-tut":
                    H0, T0 = h, t; ix = np.arange(max(h - 1, 0), t - 1)   # nav[i] = gün i (i ≥ 1); gün i−1 kararı gün i+1 getirisini etkiler
                    ust = b.p.to_numpy()[ix] >= 0.2; eng = ust & ~b.temiz.to_numpy()[ix]
                    print(f"   al-tut düşüşüne etki edebilecek karar {len(ix)}, p ≥ 0,20 {int(ust.sum())}, filtreyle engellenen {int(eng.sum())}; "
                          f"ilk eşik üstü {b.index[ix][ust][0].date()} (p {b.p.to_numpy()[ix][ust][0]:.5f}); en kötü SPY günü {b.fiyat.pct_change().idxmin().date()}")
        R[tur] = np.array(rows); md = np.median(R[tur], 0)
        print(f"{ad} {tur:7s} medyan son {md[0]:.3f} $, DD {md[1]:.3f}%, Sharpe0 {md[2]:.5f}, emir {md[4]:.0f}, ücret {md[5]:.3f} $; zarar eden başlangıç {int((R[tur][:, 0] < 500).sum())}")
    d = R["ham"] - R["rv"]
    print(f"{ad} ham − RV kazanılan: son {int((d[:, 0] > 0).sum())}, DD {int((d[:, 1] > 0).sum())}, Sharpe0 {int((d[:, 2] > 0).sum())}, birlikte {int(((d[:, 1] > 0) & (d[:, 2] > 0)).sum())}/20")
# sonradan tanı: filtreli RV + yalnız 5 Kasım bloğu (seçim için kullanılamaz)
rows = []; i5 = Z.index.get_loc(pd.Timestamp("2026-11-05"))
for j in range(20):
    b = D26.iloc[j:]; m = len(b) - 2; bay = (b.p.to_numpy() >= 0.2) & b.temiz.to_numpy(); k = i5 - j
    assert b.p.iloc[k] >= 0.2 and not b.temiz.iloc[k]; bay[k] = True
    w, bas = kural_agirlik(bay[:m]); assert k in bas; nav = defter2(b.fiyat.to_numpy()[1:], w)[0]; rows.append(istat(nav, b.index))
rows = np.array(rows); rv = np.array([istat(kos(D26.iloc[j:], "rv")[0], D26.iloc[j:].index) for j in range(20)])
print(f"sonradan tanı (RV + 5 Kas): medyan son {np.median(rows[:, 0]):.3f} $, DD {np.median(rows[:, 1]):.5f}%, Sharpe0 {np.median(rows[:, 2]):.5f}; son farkı medyanı {np.median(rows[:, 0] - rv[:, 0]):+.4f} $")
print(f"SPY tepe ({Z.index[H0].date()}) → 6 Kas dolum: {100 * (Z.fiyat.loc['2026-11-06'] / Z.fiyat.iloc[H0] - 1):.5f}%")
