"""#21 risk21bh bağımsız tekrarı: tek bir eyleme dönük bildirimin kaçırılması (fiyat kesintisi yok).
Bayrak: temiz gün VE havuz olasılığı (ilk_alarm.py Pt[("L", k)]) ≥ 0,20; 2019-25; kural_agirlik (20 seans yarım, günlük tarama).
Senaryo günleri: 20 başlangıçtan herhangi birinde gerçek blok başlangıcı olan günler (birleşim). Her senaryo bayrak dizisine bir kez uygulanır,
sonra 20 başlangıç yeniden koşar:
  düşür: o günün bayrağı kapatılır;  telafi: o günün bayrağı kapatılır, ertesi seansın bayrağı açılır (kapı kapalı olsa da;
  son iki gün hariç). Telafide blok ertesi seans başlar ve 20 seans oradan yeniden sayılır (denetlenir).
Defter ilk_alarm.defter2 (Decimal, kuruş ROUND_HALF_EVEN). Medyan son ve medyan DD; senaryolar arası en kötü.
Kazanç/eşit/kayıp telafi−düşür medyan son farkıyla; eşitlik hem tam hem 1e-9 $ toleransla sayılır.
Çalıştır: python3 -I kacan_bildirim_kontrol.py yahoo.csv > ../sonuc/kacan_bildirim.txt"""
import os, io, sys, runpy, contextlib
import numpy as np, pandas as pd

BURA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURA)
from ilk_alarm_kural import kural_agirlik

with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    M = runpy.run_path(os.path.join(BURA, "ilk_alarm.py"), run_name="ilk_alarm")
Pt, X, OZ, spy, defter2 = M["Pt"], M["X"], M["OZ"], M["spy"], M["defter2"]
c = spy.to_numpy(); pos = {t: i for i, t in enumerate(spy.index)}
ihlal = np.zeros(len(c), bool)
for i in range(20, len(c)): ihlal[i] = c[i] <= 0.95 * c[i - 20:i].max()
Z = pd.DataFrame(index=X.loc["2019":"2025"].index)
Z["temiz"] = [not ihlal[pos[t] - 19:pos[t] + 1].any() for t in Z.index]; Z["fiyat"] = spy.loc[Z.index]
assert Z.temiz.sum() == 1100
N = len(Z); FY = Z.fiyat.to_numpy(); TOL = 1e-9


def kos(g, w_don=False):
    S = []; W = []
    for j in range(20):
        n = N - j - 2; w = kural_agirlik(g[j:][:n])[0]; W.append(w)
        nav = defter2(FY[j:][1:], w)[0]; S.append([nav[-1], 100 * (nav / np.maximum.accumulate(nav) - 1).min()])
    m = np.median(np.array(S), 0)
    return (m, W) if w_don else m


def senaryo(f, s, telafi):
    g = f.copy(); g[s] = False
    if telafi and s + 1 < N - 2: g[s + 1] = True
    return g


med = lambda a: f"{a[0]:.3f} $ / {a[1]:.4f}"
print(f"al-tut {med(kos(np.zeros(N, bool)))}")
TEL = [0]; TOP = np.zeros(3, int); TOPt = np.zeros(3, int)
for k in OZ:
    f = (Z.temiz.to_numpy() & (Pt[("L", k)].loc[Z.index].to_numpy() >= 0.2))
    gunler = sorted({j + b for j in range(20) for b in kural_agirlik(f[j:][:N - j - 2])[1]})
    taban = kos(f)
    R = {}
    for tel in (False, True):
        R[tel] = []
        for s in gunler:
            g = senaryo(f, s, tel); m, W = kos(g, True)
            if tel:      # 20 seans yeniden sayılıyor mu: s'nin blok başı olduğu başlangıçlarda blok s+1…s+20
                for j in range(20):
                    if s in [j + b for b in kural_agirlik(f[j:][:N - j - 2])[1]] and s + 1 - j < N - j - 2:
                        w = W[j]; a = s + 1 - j
                        bas = kural_agirlik(g[j:][:N - j - 2])[1]; sonraki = [b for b in bas if b > a]
                        assert w[s - j] == 1.0 and (w[a:a + 20] == 0.5).all() and a in bas and (not sonraki or sonraki[0] >= a + 20)
                        TEL[0] += 1
            R[tel].append(m)
        R[tel] = np.array(R[tel])
    fark = R[True][:, 0] - R[False][:, 0]
    sayi = np.array([(fark > 0).sum(), (fark == 0).sum(), (fark < 0).sum()]); sayit = np.array([(fark > TOL).sum(), (np.abs(fark) <= TOL).sum(), (fark < -TOL).sum()])
    TOP += sayi; TOPt += sayit
    kd, kt = R[False].min(0), R[True].min(0)
    print(f"## {k}: senaryo günü {len(gunler)}; kesintisiz {med(taban)}")
    print(f"   en kötü medyan son / DD — düşür {kd[0]:.3f} ({Z.index[gunler[R[False][:, 0].argmin()]].date()}) / {kd[1]:.4f} ({Z.index[gunler[R[False][:, 1].argmin()]].date()}); "
          f"telafi {kt[0]:.3f} ({Z.index[gunler[R[True][:, 0].argmin()]].date()}) / {kt[1]:.4f} ({Z.index[gunler[R[True][:, 1].argmin()]].date()}); "
          f"geçer (ikisi de kesin iyi) {bool(kt[0] > kd[0] and kt[1] > kd[1])}")
    print(f"   telafi−düşür son: kazanç/eşit/kayıp tam {sayi.tolist()}, tolerans {sayit.tolist()}")
    if "2020-02-24" in [str(Z.index[s].date()) for s in gunler]:
        i = [str(Z.index[s].date()) for s in gunler].index("2020-02-24")
        print(f"   2020-02-24 senaryosu: düşür {med(R[False][i])}, telafi {med(R[True][i])}")
        ke = [x for x in range(len(gunler)) if x != i]; a, b = R[False][ke].min(0), R[True][ke].min(0)
        print(f"   2020-02-24 hariç en kötü: düşür {med(a)}, telafi {med(b)}; kesin iyi {bool(b[0] > a[0] and b[1] > a[1])}; "
              f"son eşit mi {abs(b[0] - a[0]) <= TOL}, DD eşit mi {abs(b[1] - a[1]) <= TOL}")
print(f"telafi 20 seans yeniden sayım denetimi: {TEL[0]} (senaryo × başlangıç) geçti")
print(f"toplam {TOP.sum()} senaryo: kazanç/eşit/kayıp tam {TOP.tolist()}, tolerans {TOPt.tolist()}")
