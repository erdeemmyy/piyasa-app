"""#21 risk21az bağımsız tekrarı: "temiz" günlerde (son 20 seansta hiçbir kapanış önceki 20 kapanış zirvesinin %95'ine inmemiş) tahmin ve ilk alarm.
Tahminler, bayraklar (R: eşik geçmiş 252 günün o yılın modeliyle yeniden puanlanmış olasılıklarının 0,8 yüzdeliği), ilk alarm kuralı (20 seans
yarım) ve 500 $ defteri ilk_alarm.py'den (ön kayıtlı uygulamamız). Etiket: t+2…t+21 kapanışlarından biri ≤ 0,95·kapanış(t+1).
Temiz(t) ⇔ her i ∈ [t−19, t] için kapanış(i) > 0,95·max(kapanış(i−20 … i−1)).
Gruplar: 2016-25'teki pozitif etiket günleri, sınama günleri sırasında ardışık iki pozitif arası < 20 gün ise aynı grup (etiket pencereleri örtüşür).
Bir grup silinince (yalnız puanlama) RV − VIX ve ek değişken − VIX Brier farkı aralığı.
Sonradan tanı (keşif): ilk alarm yalnız temiz günlerde başlar (bayrak ∧ temiz), 20 başlangıç; yıl yıl büyüme oranı al-tut ve sınırsız RV'ye göre,
2020 hariç: her başlangıçta 2020 dışı yılların göreli çarpanlarının çarpımı − 1, 20 başlangıcın medyanı.
Çalıştır: python3 -I temiz_gun_kontrol.py yahoo.csv > ../sonuc/temiz_gun.txt"""
import os, io, sys, runpy, contextlib
import numpy as np, pandas as pd

BURA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURA)
from ilk_alarm_kural import kural_agirlik

with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    M = runpy.run_path(os.path.join(BURA, "ilk_alarm.py"), run_name="ilk_alarm")
spy, Pt, R, y, OZ, defter2, Zg = M["spy"], M["Pt"], M["R"], M["y"], M["OZ"], M["defter2"], M["Zg"]
c = spy.to_numpy(); pos = {t: i for i, t in enumerate(spy.index)}

ihlal = np.zeros(len(c), bool)
for i in range(20, len(c)):
    ihlal[i] = c[i] <= 0.95 * c[i - 20:i].max()
temiz = pd.Series([not ihlal[pos[t] - 19:pos[t] + 1].any() for t in y.index], y.index)
assert all(pos[t] >= 39 for t in y.index)
yv = y.to_numpy().astype(int); print(f"sınama günü {len(y)}, pozitif {yv.sum()}; temiz {int(temiz.sum())} (pozitif {int(yv[temiz.to_numpy()].sum())}), temiz değil {int((~temiz).sum())} (pozitif {int(yv[~temiz.to_numpy()].sum())})")

# gruplar
p_ix = np.flatnonzero(yv == 1); gr = [[p_ix[0]]]
for a, b in zip(p_ix, p_ix[1:]):
    (gr[-1].append(b) if b - a < 20 else gr.append([b]))
print(f"pozitif grup {len(gr)}; boyut {sorted(len(g) for g in gr)}")
for g in gr:
    print(f"   {y.index[g[0]]:%Y-%m-%d} … {y.index[g[-1]]:%Y-%m-%d} ({len(g)} gün)")
ara = [b[0] - a[-1] for a, b in zip(gr, gr[1:])]
print(f"gruplar arası en küçük boşluk {min(ara)} sınama günü (≥ 20), grup içi en büyük boşluk {max(max(np.diff(g)) if len(g) > 1 else 0 for g in gr)} (< 20)")


def puan(p, maske):
    p = p.loc[y.index].to_numpy()[maske]; yy = yv[maske]; e = p - yy
    return (e ** 2).mean(), sum(abs(e[np.floor(10 * p) == j].sum()) for j in range(10)) / len(yy), e.mean()


tm = temiz.to_numpy()
for ad, mk in (("tüm", np.ones(len(y), bool)), ("temiz", tm), ("temiz değil", ~tm)):
    print(f"\n{ad} ({mk.sum()} gün, {yv[mk].sum()} pozitif) Brier / ECE10 / sapma:")
    for k in OZ:
        b, e, s_ = puan(Pt[("L", k)], mk); print(f"   {k:8s} {b:.6f} / {e:.6f} / {s_:+.6f}")
bt = {k: puan(Pt[("L", k)], tm) for k in OZ}
for k in ("term", "credit", "breadth"):
    ok = all(bt[k][0] < bt[r][0] and bt[k][1] <= bt[r][1] for r in ("vix", "rv"))
    print(f"   temiz günlerde {k} hem VIX hem RV'den düşük Brier ve ECE10 ≤: {'EVET' if ok else 'hayır'}")
print("\ntek grup silinince Brier farkı (değişken − VIX), en küçük … en büyük:")
for k in ("rv", "term", "credit", "breadth"):
    g_ = ((Pt[("L", k)].loc[y.index].to_numpy() - yv) ** 2 - (Pt[("L", "vix")].loc[y.index].to_numpy() - yv) ** 2)
    dr = [(g_.sum() - g_[g].sum()) / (len(g_) - len(g)) for g in gr]
    print(f"   {k:8s} {min(dr):+.6f} … {max(dr):+.6f} (tam {g_.mean():+.6f})")

# keşif simülasyonu
print("\nsonradan tanı: ilk alarm yalnız temiz günlerde, SPY 500 $, 20 başlangıç; medyan son / DD")
Y = {}
for k in OZ + ["al-tut"]:
    for sinir in ((False, True) if k != "al-tut" else (False,)):
        son, dd, yl = [], [], []
        for j in range(20):
            Zj = Zg.iloc[j:]; fiyat = spy.loc[Zj.index].to_numpy()[1:]; n = len(fiyat) - 1
            if k == "al-tut":
                w = np.ones(n)
            else:
                b = R[k].loc[Zj.index].to_numpy()[:n]
                if sinir:
                    b = b & temiz.loc[Zj.index].to_numpy()[:n]
                w = kural_agirlik(b)[0]
            v = defter2(fiyat, w)[0]
            son.append(v[-1]); dd.append(100 * (v / np.maximum.accumulate(v) - 1).min())
            r = pd.Series(v[1:] / v[:-1], Zj.index[1:]); yl.append(r.groupby(r.index.year).prod().to_numpy())
        Y[(k, sinir)] = np.array(yl)
        print(f"   {k:8s} {'yalnız temiz' if sinir else 'sınırsız    '} {np.median(son):10.3f} / {np.median(dd):.4f}")
for ref in (("al-tut", False), ("rv", False)):
    rel = Y[("rv", True)] / Y[ref]
    print(f"RV yalnız temiz / {ref[0]}{'' if ref[0] == 'al-tut' else ' sınırsız'}: yıl medyanı göreli % "
          + " ".join(f"{v:+.2f}" for v in 100 * (np.median(rel, 0) - 1))
          + f"; 2020 hariç çarpım medyanı {100 * (np.median(np.delete(rel, 4, 1).prod(1)) - 1):+.4f} %; 2020 dahil {100 * (np.median(rel.prod(1)) - 1):+.4f} %")
rel = Y[("rv", True)] / Y[("al-tut", False)]; tam = rel.prod(1); dis = np.delete(rel, 4, 1).prod(1)
print(f"başlangıç başına (RV yalnız temiz / al-tut): tam dönem artı {int((tam > 1).sum())}/20 (medyan {100 * (np.median(tam) - 1):+.2f} %); "
      f"2020 çarpanı çıkarılınca artı {int((dis > 1).sum())}/20 (en iyi {100 * (dis.max() - 1):+.2f} %, medyan {100 * (np.median(dis) - 1):+.2f} %). "
      "Not: 2020 boyunca taşınan pozisyonlar korunur; 2020 atlanıp işlemler yeniden benzetilmez.")
