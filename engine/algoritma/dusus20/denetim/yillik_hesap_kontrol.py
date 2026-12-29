"""#21 risk21au bağımsız tekrarı: sıralı 10+10 kuralı, her yıl ayrı açılan 500 $ hesaplarla (SPY alarmı, RSP / IWM işlem).
SONRADAN TANI: başlangıçlar örtüşüyor (her yılın ilk 20 karar günü, aynı 230 seanslık pencerenin kaydırılmışları); fonlar bağıntılı,
2016-25 aynı dönem.
Taşınan durum: SPY RV bayrağı (R["rv"], 2013'ten) üzerinde ilk-blok takvimi ve geçmiş ilk alarm listesi BÜTÜN seride kurulur
(geçmiş boş başlar); hesap penceresi o planın dilimini kullanır, hesap açılışında süren blok sürer.
Sıfırlama: takvim yalnız pencerede yeniden kurulur, geçmiş = pencereden önceki ilk alarmların RV'si (aynı sıra bilgisi).
Pencere: karar günü i … i+228 (229 karar), işlem i+1 … i+230 kapanışı (230 fiyat, 229 getiri); hepsi aynı takvim yılında.
Ölçüt (üçüncü taraf): yıl içi 20 hesabın eşli medyanı: sıralı − sabit son > 0, sıralı − al-tut son > 0, DD al-tuttan sığ (> 0); üçü ≥7/10 yıl, iki fonda.
Çalıştır: python3 -I yillik_hesap_kontrol.py yahoo.csv > ../sonuc/yillik_hesap.txt"""
import os, io, sys, runpy, contextlib
import numpy as np
import pandas as pd

BURA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURA)
from ilk_alarm_kural import SURE

with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    F = runpy.run_path(os.path.join(BURA, "fon_aktarim_kontrol.py"), run_name="fon_aktarim")
    Y = runpy.run_path(os.path.join(BURA, "yavas_kural_kontrol.py"), run_name="yavas")
R, defter, olc, ilk_blok, veri = F["R"], F["defter"], F["olc"], F["ilk_blok"], F["veri"]
h500 = Y["hesap500_genel"]
B = R["rv"]; tarih = B.index; N = len(B); L = 229
sp = veri["SPY"].dropna(); v = (sp / sp.shift(1) - 1).rolling(20).std().loc[tarih].to_numpy()


def plan(bayrak, rv, gecmis):
    ws, bas, yen = ilk_blok(bayrak); n = len(bayrak); w = np.ones(n); dg = np.zeros(n + 1, bool); gec = list(gecmis); ilk = []
    for t in bas:
        if t in yen:
            continue
        g = np.array(gec); x = rv[t]
        a = (int((g > x).sum()) + 0.5 * int((g == x).sum()) + 0.5) / (len(g) + 1); gec.append(x); ilk.append(t)
        w[t:t + 10] = a; w[t + 10:t + SURE] = 1 - a
        if t + 10 < n:
            dg[t + 10] = True
    return w, dg, ws, ilk


W, DG, WS, ILK = plan(B.to_numpy(), v, [])
print(f"SPY bayrağı {tarih[0]:%Y-%m-%d} – {tarih[-1]:%Y-%m-%d}; bütün seride ilk alarm {len(ILK)}, ilki {tarih[ILK[0]]:%Y-%m-%d}")
pencere = []
for y in range(2016, 2026):
    ix = np.flatnonzero(tarih.year == y)[:20]
    for i in ix:
        if i + L + 1 >= N or tarih[i + L + 1].year != y:
            raise RuntimeError(f"pencere yıl dışına taşıyor {tarih[i]:%Y-%m-%d}")
        pencere.append((y, i))
# taşınan blok: hesap açılışında süren blok ve kalan karar günü
kalan = []
for y, i in pencere:
    sure = [t for t in ILK if t < i <= t + SURE - 1]
    if sure:
        kalan.append((y, i, tarih[sure[0]], sure[0] + SURE - i))
golge = [(y, i) for y, i in pencere if not any(t < i <= t + SURE - 1 for t in ILK) and WS[i] == 1 and B.to_numpy()[i]]
print(f"açılışta süren ilk alarm bloğu olan hesap: {len(kalan)}/200; açılışta bayrak var ama taşınan durumda yenileme (gölge) bloğu süren hesap: {len(golge)}")
for y, i, t, k in kalan:
    print(f"   {tarih[i]:%Y-%m-%d}: blok {t:%Y-%m-%d}, kalan {k} karar günü")

if __name__ == "__main__":
    for fon in ("RSP", "IWM"):
        s = veri[fon].dropna(); S = {k: [] for k in ("al-tut", "sabit", "sıralı", "sıfırlı")}; esle = 0; degisen = []
        for y, i in pencere:
            fiyat = s.loc[tarih[i:i + L + 2]].to_numpy()[1:]
            assert len(fiyat) == L + 1
            hic = np.zeros(L + 1, bool)
            w, dg = W[i:i + L], np.r_[DG[i:i + L], False]
            gecmis = [v[t] for t in ILK if t < i]
            wc, dc, _, _ = plan(B.to_numpy()[i:i + L], v[i:i + L], gecmis)
            if not (np.array_equal(wc, w) and np.array_equal(dc[:L], dg[:L])):
                degisen.append(tarih[i])
            for k, ww, d_ in (("al-tut", np.ones(L), hic), ("sabit", WS[i:i + L], hic), ("sıralı", w, dg), ("sıfırlı", wc, dc)):
                nav, ag, em, uc = defter(fiyat, ww, d_); nk, ne = h500(fiyat, ww, d_); esle += abs(float(nk) - nav[-1]) < 1e-9 and ne == em
                o = olc(B.iloc[i:i + L + 2], nav, ag); S[k].append([o["son"], o["dd"]])
        A = {k: np.array(x) for k, x in S.items()}
        print(f"\n#### {fon}: hesap500_genel ile aynı {esle}/800; sıfırlamada değişen yol {len(degisen)}/200")
        print("   " + ", ".join(f"{t:%Y-%m-%d}" for t in degisen))
        for k, a in A.items():
            print(f"{k:8s} son medyanı {np.median(a[:, 0]):8.3f} $, DD medyanı {np.median(a[:, 1]):8.3f} %, zararda biten {int((a[:, 0] < 500).sum())}, en kötü son {a[:, 0].min():.2f}, en kötü DD {a[:, 1].min():.3f}")
        d = np.c_[A["sıralı"][:, 0] - A["sabit"][:, 0], A["sıralı"][:, 0] - A["al-tut"][:, 0], A["sıralı"][:, 1] - A["al-tut"][:, 1], A["sıralı"][:, 0] - A["sıfırlı"][:, 0]]
        yil = np.median(d.reshape(10, 20, 4), axis=1)
        print("yıl   sıralı−sabit $  sıralı−al-tut $  DD−al-tut puan  sıralı−sıfırlı $  üçü")
        for y, r in zip(range(2016, 2026), yil):
            print(f"{y}  {r[0]:+12.3f}  {r[1]:+14.3f}  {r[2]:+13.3f}  {r[3]:+14.3f}   {'evet' if (r[:3] > 0).all() else '-'}")
        ok = int((yil[:, :3] > 0).all(1).sum())
        print(f"artı yıl: sabite {int((yil[:, 0] > 0).sum())}/10, al-tuta {int((yil[:, 1] > 0).sum())}/10, DD {int((yil[:, 2] > 0).sum())}/10, üçü {ok}/10 → {'GEÇTİ' if ok >= 7 else 'geçmedi'}; "
              f"sıfırlıya göre düşük/eşit/yüksek {[int((np.sign(d[:, 3]) == a).sum()) for a in (-1, 0, 1)]}")
