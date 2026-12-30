"""#21 risk21bb bağımsız tekrarı: #59'un IWM 2021-25 geçişi (temiz RV, 20/20) tek bir koruma dönemine mi dayanıyor?
Her başlangıç j (2021-25 içinde ilk 20 gün, taze 500 $) için temiz RV ağırlığındaki her kesintisiz yarım dönem (w = 0,5 ardışık günler; art arda
bloklar tek dönem sayılır) ayrı ayrı kaldırılır (w = 1); diğer dönemler ve tarihleri aynen kalır, emir/ücret/adet defterde yeniden hesaplanır.
Satış tarihi = dönemin ilk ağırlık gününün işlem kapanışı, alım = dönemden sonraki ilk tam gün işlem kapanışı.
Ölçüt (#59): son > , DD ≥ , Sharpe0 > hem al-tut hem sınırsız RV'ye (aynı başlangıç). Her kaldırmada geçen başlangıç ≥15/20 aranır.
SPY farkı (beta düzeltmesi YOK): log(IWM kural / IWM al-tut) − log(SPY aynı ağırlık / SPY al-tut), ×100.
Çalıştır: python3 -I donem_tek_koruma_kontrol.py yahoo.csv > ../sonuc/donem_tek_koruma.txt"""
import os, io, sys, runpy, contextlib
import numpy as np, pandas as pd

BURA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURA)
from ilk_alarm_kural import kural_agirlik

with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    D = runpy.run_path(os.path.join(BURA, "donem_fon_kontrol.py"), run_name="donem")
BR, BT, gun, defter2, d = D["BR"], D["BT"], D["gun"], D["defter2"], D["d"]
Zp = gun[gun >= pd.Timestamp("2021")]


def calis(fon, idx, w):
    p = d[fon].loc[idx].to_numpy(); v, emir, uc = defter2(p[1:], w); r = v[1:] / v[:-1] - 1
    return dict(son=v[-1], dd=100 * (v / np.maximum.accumulate(v) - 1).min(), sh=np.sqrt(252) * r.mean() / r.std(ddof=1), ucret=uc, emir=emir)


def donemler(w):
    h = np.r_[False, w == 0.5, False]; k = np.flatnonzero(np.diff(h.astype(int)))
    return list(zip(k[::2], k[1::2]))


assert donemler(np.array([.5, .5, 1, .5, .5, .5])) == [(0, 2), (3, 6)]
S = []
for j in range(20):
    idx = Zp[j:]; n = len(idx) - 2
    wt = kural_agirlik(BT.loc[idx].to_numpy()[:n])[0]; wr = kural_agirlik(BR.loc[idx].to_numpy()[:n])[0]; w1 = np.ones(n)
    h, r, f = calis("IWM", idx, w1), calis("IWM", idx, wr), calis("IWM", idx, wt)
    gec = lambda x: all(x["son"] > k["son"] and x["dd"] >= k["dd"] and x["sh"] > k["sh"] for k in (h, r))
    assert gec(f)
    sh_ = calis("SPY", idx, w1); sf = calis("SPY", idx, wt)
    for a, e in donemler(wt):
        w = wt.copy(); w[a:e] = 1.0; x = calis("IWM", idx, w); sx = calis("SPY", idx, w)
        S.append(dict(j=j, satis=idx[a + 1].date(), alim=idx[e + 1].date(), gun=e - a, son=x["son"], fark=x["son"] - h["son"], dd=x["dd"], sh=x["sh"], ucret=x["ucret"],
                      gecer=gec(x), dd_rv=x["dd"] >= r["dd"], spy_fark=100 * (np.log(x["son"] / h["son"]) - np.log(sx["son"] / sh_["son"])),
                      taban=f["son"], altut=h["son"], taban_spy=100 * (np.log(f["son"] / h["son"]) - np.log(sf["son"] / sh_["son"]))))
T = pd.DataFrame(S)
print(f"IWM 2021-25, 20 başlangıç; temiz RV medyan son {T.groupby('j').taban.first().median():.3f}, al-tut {T.groupby('j').altut.first().median():.3f}; "
      f"SPY farkı (kaldırmasız) medyan {T.groupby('j').taban_spy.first().median():+.4f} log puan")
print("dönem başına: başlangıç sayısı, gün (medyan), medyan son / al-tut farkı / DD / Sharpe0 / ücret, geçen başlangıç, DD ≥ RV, al-tutun üstünde, SPY farkı medyan / en küçük")
for (s_, a_), g in T.groupby(["satis", "alim"]):
    print(f"  {s_} → {a_}: {len(g)}, {g.gun.median():.0f} gün; {g.son.median():.3f} / {g.fark.median():+.3f} / {g.dd.median():.4f} / {g.sh.median():.4f} / {g.ucret.median():.3f}; "
          f"geçen {int(g.gecer.sum())}/20, DD ≥ RV {int(g.dd_rv.sum())}/20, al-tut üstü {int((g.fark > 0).sum())}/20; SPY farkı {g.spy_fark.median():+.4f} / {g.spy_fark.min():+.4f}")
print(f"toplam yol {len(T)}, geçen {int(T.gecer.sum())}; her kaldırmayı geçen başlangıç {int(T.groupby('j').gecer.all().sum())}/20; "
      f"her kaldırmada al-tutun üstünde {int((T.groupby('j').fark.min() > 0).sum())}/20; her kaldırmada SPY farkı artı {int((T.groupby('j').spy_fark.min() > 0).sum())}/20; "
      f"dönem medyanları içinde en küçük SPY farkı {T.groupby(['satis', 'alim']).spy_fark.median().min():+.4f}")
