"""#21 risk21by (#83) bağımsız tekrarı: sektör teyitli kademeli geri alım. RV alarmı (temiz & p ≥ 0,20) ve 20 seans takvimi aynı; yarım dönem
içinde (ilk karar günü hariç) SPY ve 9 sektör ETF'sinden ≥ 5'i önceki 5 kapanışın en yükseğini aşınca o gün kararla pay %50 → %75 (dönem sonuna
kadar; bitişik dönemler tek dönem). Denetim: yalnız SPY teyidi. 500 $, 1,50 $ + %0,1, Decimal defter2. Ölçüt (üçüncü taraf): son ve Sharpe0 yüksek,
DD daha derin değil, hem RV'ye hem al-tuta ≥ 15/20, 2019-22 ve 2023-25 ayrı ayrı sıfırdan. 2026 tanı.
Çalıştır: python3 -I kademeli_geri_alim_kontrol.py yahoo.csv > ../sonuc/kademeli_geri_alim.txt"""
import os, io, sys, runpy, contextlib
import numpy as np, pandas as pd

BURA = os.path.dirname(os.path.abspath(__file__))
sys.argv = sys.argv[:2]
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    Y = runpy.run_path(os.path.join(BURA, "yil2026_kontrol.py"), run_name="y26")
Z, H, Th, spy, istat, defter2, kural_agirlik, Pt = (Y[a] for a in "Z H Th spy istat defter2 kural_agirlik Pt".split())
d = Y["A"]["d"]; E = d["XLK XLF XLE XLV XLI XLY XLP XLU XLB".split()]
ust = lambda s: s > s.shift().rolling(5).max()
T = pd.concat([pd.DataFrame({"fiyat": spy.loc[H.index], "temiz": Th, "prv": Pt[("L", "rv")].loc[H.index]}, index=H.index), Z[["fiyat", "temiz", "prv"]]])
T["spy"] = ust(d.SPY).reindex(T.index); T["genis"] = T.spy & (ust(E).sum(1) >= 5).reindex(T.index)
assert d.loc["2018":, ["SPY"] + list(E)].notna().all().all()


def kademe(s, tetik):
    w = 1 - 0.5 * s.astype(float)
    for a, b in np.flatnonzero(np.diff(np.r_[False, s, False])).reshape(-1, 2):
        h = np.flatnonzero(tetik[a + 1:b])
        if len(h): w[a + 1 + h[0]:b] = 0.75
    return w


assert np.array_equal(kademe(np.array([1, 1, 1, 0, 1, 1], bool), np.array([1, 0, 1, 0, 1, 0], bool)), [.5, .5, .75, 1, .5, .5])
tol = 1e-9
for a_, b_ in (("2019", "2022"), ("2023", "2025"), ("2026", "2026")):
    t = T.loc[a_:b_]; R = {}; print(f"{a_}-{b_}")
    for j in range(20):
        b = t.iloc[j:]; m = len(b) - 2; F = b.fiyat.to_numpy()[1:]
        s = kural_agirlik((b.temiz & (b.prv >= 0.2)).to_numpy()[:m])[0] == 0.5
        W = {"al-tut": np.ones(m), "rv": 1 - 0.5 * s, "spy": kademe(s, b.spy.to_numpy()[:m]), "geniş": kademe(s, b.genis.to_numpy()[:m])}
        for k, w in W.items():
            nav, emir, ucret = defter2(F, w); ek = np.flatnonzero((w == 0.75) & np.r_[True, w[:-1] != 0.75])
            R.setdefault(k, []).append(istat(nav, b.index) + [emir, float(ucret), len(ek)])
            if j == 0 and k == "geniş":
                for i in ek:
                    al = w.copy(); h = i
                    while h < m and al[h] == 0.75: al[h] = 0.5; h += 1
                    print(f"   ek alım {b.index[i + 1].date()}: tek başına sonda etki {nav[-1] - defter2(F, al)[0][-1]:+.2f} $")
    R = {k: np.array(v) for k, v in R.items()}
    for k, v in R.items():
        md = np.median(v, 0); print(f"   {k:7s} son {md[0]:.3f}, DD {md[1]:.4f}, Sharpe0 {md[2]:.5f}, emir {md[4]:.0f}, ücret {md[5]:.3f}, ek alım {md[6]:.0f}")
    ok = np.ones(20, bool)
    for ref in ("rv", "al-tut"):
        dl = R["geniş"] - R[ref]; g = (dl[:, 0] > tol) & (dl[:, 1] >= -tol) & (dl[:, 2] > tol); ok &= g; print(f"   geniş − {ref}: {int(g.sum())}/20")
    print(f"   ortak {int(ok.sum())}/20")
