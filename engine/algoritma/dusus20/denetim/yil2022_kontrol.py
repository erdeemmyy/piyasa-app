"""#21 risk21bv (#80) bağımsız tekrarı: #79'un 2021-25 RV üstünlüğü 2022 dışında da var mı? Al-tuta göre göreli servet log oranı
ln(nav/al-tut) günlük farklarla yıllara bölünür (tam bağlanır); ek olarak 2022'ye değen yarım dönemler (çıkış getirisi dahil) tamamen kaldırılıp
defter ücretleriyle yeniden hesaplanır. Ölçüt (üçüncü taraf): RV'nin dört gecikme birleşiminin hepsinde hem 2022 dışı göreli büyüme hem kaldırılmış
dönemli göreli sonuç > 0, aynı başlangıçta ≥ 15/20. 2023-25 sıfırdan başlangıç betimsel. Sinyaller dondurulmuş, 500 $, 1,50 $ + %0,1, Decimal defter2.
Çalıştır: python3 -I yil2022_kontrol.py yahoo.csv > ../sonuc/yil2022.txt"""
import os, io, sys, runpy, contextlib
import numpy as np, pandas as pd

BURA = os.path.dirname(os.path.abspath(__file__))
sys.argv = sys.argv[:2]
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    Y = runpy.run_path(os.path.join(BURA, "yil2026_kontrol.py"), run_name="y26")
X, H, Th, spy, istat, defter2, kural_agirlik, OZ, Pt, corp = (Y[a] for a in "X H Th spy istat defter2 kural_agirlik OZ Pt corp".split())
D = pd.DataFrame({"fiyat": spy.loc[H.index], "temiz": Th, "y": X.y.reindex(H.index), **{"p" + k: Pt[("L", k)].loc[H.index] for k in OZ}}, index=H.index)
onceki = lambda s: np.r_[False, s[:-1]]
GEC = {"00": lambda s: s, "10": lambda s: s & onceki(s), "01": lambda s: s | onceki(s), "11": onceki}


def donemler(s): return np.flatnonzero(np.diff(np.r_[False, s, False])).reshape(-1, 2)


def kaldir(s, yil):
    """s[i]: i. karar günü yarım; etkisi nav[i+1] → nav[i+2] getirisinde, yani gün i+1…b (çıkış getirisi b+1) yılları."""
    a = s.copy()
    for bs, bt in donemler(s):
        if (yil[bs + 1:bt + 2] == 2022).any(): a[bs:bt] = False
    assert not a[yil[1:len(a) + 1] == 2022].any(); return a


assert np.array_equal(kaldir(np.array([1, 1, 0, 0, 1], bool), np.array([2021] * 3 + [2022] + [2023] * 3)), [0, 0, 0, 0, 1])


def hesap(b, s):
    nav = defter2(b.fiyat.to_numpy()[1:], 1 - 0.5 * s.astype(float))[0]; return nav, istat(nav, b.index)


for bas in ("2021", "2023"):
    t = D.loc[bas:"2025"]; q = t[t.temiz & t.y.notna()]
    print(f"{bas}-25 uygun gün {len(q)}; Brier / MCB: " + ", ".join(f"{k} {corp(q['p' + k].to_numpy(), q.y.to_numpy())[0]:.6f}/{corp(q['p' + k].to_numpy(), q.y.to_numpy())[1]:.6f}" for k in OZ))
    R = {}; yillar = sorted(set(t.index.year))
    for j in range(20):
        b = t.iloc[j:]; m = len(b) - 2; yil = b.index.year.to_numpy()
        hn, hs = hesap(b, np.zeros(m, bool)); R.setdefault("al-tut", []).append(hs)
        for k in OZ:
            s0 = kural_agirlik((b.temiz.to_numpy() & (b["p" + k].to_numpy() >= 0.2))[:m])[0] == 0.5
            for g, f in (GEC.items() if k == "rv" else [("00", GEC["00"])]):
                s = f(s0); nav, st = hesap(b, s); ks = kaldir(s, yil); an, ast = hesap(b, ks)
                if bas == "2023": assert np.array_equal(an, nav)
                lg = np.diff(np.log(nav / hn)); ry = yil[1:]
                yl = [lg[ry == y].sum() for y in yillar]; assert abs(sum(yl) - np.log(nav[-1] / hn[-1])) < 1e-10
                v = 100 * np.expm1(yl + [lg[ry == 2022].sum(), lg[ry != 2022].sum(), lg.sum()])
                R.setdefault(k + g, []).append(st + list(v) + [100 * (an[-1] / hn[-1] - 1)])
                if k == "rv":
                    if bas == "2021": R.setdefault("rv" + g + " 2022 dönemleri yok", []).append(ast)
    print("   satır: son, DD, Sharpe0 | göreli % yıl yıl " + " ".join(map(str, yillar)) + ", 2022, 2022 dışı, tüm, 2022 dönemleri kaldırılmış")
    for k, v in R.items():
        a = np.array(v); md = np.median(a, 0)
        print(f"   {k:24s} {md[0]:.3f} / {md[1]:.4f} / {md[2]:.4f}" + ("" if a.shape[1] == 4 else " | " + " ".join(f"{x:+.4f}" for x in md[4:])))
    gec = np.all([np.all(np.array(R["rv" + g])[:, [-3, -1]] > 1e-9, axis=1) for g in GEC], axis=0)
    print(f"   RV dört gecikmede 2022 dışı ve kaldırılmış > 0 aynı başlangıçta: {int(gec.sum())}/20")
