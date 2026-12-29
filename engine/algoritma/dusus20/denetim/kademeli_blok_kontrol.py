"""#21 risk21aq bağımsız tekrarı: SPY alarmlı ilk-blok kuralında blok ağırlığı sabit %50 yerine RV20 sırasına göre kademeli.
SONRADAN TANI: bağıntılı fonlar (RSP, IWM), aynı 2016-25 dönemi; atlama stresi sonradan seçilir.
Kademe: ilk alarm karar günü t'de v_t = SPY günlük getirisinin 20 günlük std'si; ağırlık = min(1, (#{önceki 252 günde v > v_t} + 0,5) / 51).
Blok 20 karar günü bu ağırlıkta; takvim ve ilk/yenileme ayrımı ilk_blok ile aynı.
Kıyaslar: al-tut, sabit %50 ilk blok, kademeli; her ikisinde en etkili tek blok atlama (blok tam ağırlık, sonraki takvim aynı);
ağırlık eşlemesi (sonradan): kademeli kuralın ortalama karar ağırlığı sabit hedef, yıllık dengeleme ve dokunmadan tutma.
Ölçüt (üçüncü taraf): kademeli en kötü atlama > al-tut, > sabit en kötü atlama, kademeli DD sabitten derin değil; üçü ≥15/20, iki fonda.
Çalıştır: python3 -I kademeli_blok_kontrol.py yahoo.csv > ../sonuc/kademeli_blok.txt"""
import os, io, sys, runpy, contextlib
import numpy as np
import pandas as pd

BURA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURA)
from ilk_alarm_kural import SURE

with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    F = runpy.run_path(os.path.join(BURA, "fon_aktarim_kontrol.py"), run_name="fon_aktarim")
    Y = runpy.run_path(os.path.join(BURA, "yavas_kural_kontrol.py"), run_name="yavas")
R, Zg, defter, olc, ilk_blok, veri = F["R"], F["Zg"], F["defter"], F["olc"], F["ilk_blok"], F["veri"]
h500 = Y["hesap500_genel"]

sp = veri["SPY"].dropna(); v = (sp / sp.shift(1) - 1).rolling(20).std().to_numpy(); konum = {t: i for i, t in enumerate(sp.index)}


def kademe(t):
    i = konum[t]; once = v[i - 252:i]
    if i < 272 or np.isnan(once).any():
        raise RuntimeError("252 günlük geçmiş yok")
    return min(1.0, (int((once > v[i]).sum()) + 0.5) / 51)


ilk_gun = {}
for j in range(20):
    Zj = Zg.iloc[j:]; n = len(Zj) - 2
    ws, bas, yen = ilk_blok(R["rv"].loc[Zj.index].to_numpy()[:n])
    for t in bas:
        if t not in yen:
            ilk_gun[Zj.index[t]] = kademe(Zj.index[t])
sira = pd.Series(ilk_gun).sort_index()
print(f"ilk alarm karar günleri (20 başlangıcın birleşimi) {len(sira)}; kademe ağırlığı min {sira.min():.4f}, medyan {sira.median():.4f}, max {sira.max():.4f}")
print("   " + ", ".join(f"{t:%Y-%m-%d} {100 * w:.2f}" for t, w in sira.items()))
print(f"2020-02-21 kademe ağırlığı: %{100 * ilk_gun[pd.Timestamp('2020-02-21')]:.2f}")


def atla(fiyat, w, ilkler, hic):
    en = None
    for t in ilkler:
        u = w.copy(); u[t:t + SURE] = 1.0; r = defter(fiyat, u, hic)
        if en is None or r[0][-1] < en[0][-1]:
            en = r
    return en


for fon in ("RSP", "IWM"):
    s = veri[fon].dropna(); S = {k: [] for k in ("al-tut", "sabit", "kademeli", "sabit-atlama", "kademeli-atlama", "eş-yıllık", "eş-tut")}; h5 = 0
    for j in range(20):
        Zj = Zg.iloc[j:]; fiyat = s.loc[Zj.index].to_numpy()[1:]; n = len(fiyat) - 1; hic = np.zeros(n + 1, bool)
        yil = Zj.index.year.to_numpy(); yeni = np.r_[False, yil[1:] != yil[:-1]][1:]
        ws, bas, yen = ilk_blok(R["rv"].loc[Zj.index].to_numpy()[:n]); ilkler = [t for t in bas if t not in yen]
        wk = np.ones(n)
        for t in ilkler:
            wk[t:t + SURE] = ilk_gun[Zj.index[t]]
        W = {"al-tut": np.ones(n), "sabit": ws, "kademeli": wk}
        for k, w in W.items():
            r = defter(fiyat, w, hic); nakit, ne = h500(fiyat, w, hic); h5 += abs(float(nakit) - r[0][-1]) < 1e-9 and ne == r[2]
            S[k].append(olc(Zj, r[0], r[1]))
        for k, w in (("sabit-atlama", ws), ("kademeli-atlama", wk)):
            r = atla(fiyat, w, ilkler, hic); S[k].append(olc(Zj, r[0], r[1]))
        for k, dg in (("eş-yıllık", yeni), ("eş-tut", hic)):
            r = defter(fiyat, np.full(n, wk.mean()), dg); S[k].append(olc(Zj, r[0], r[1]))
    A = {k: np.array([[o["son"], o["dd"], o["sh"], o["agr"]] for o in v_]) for k, v_ in S.items()}
    print(f"\n#### {fon}: 60 normal defter hesap500 formülüyle aynı (son nakit + emir) {h5}/60")
    print("                  son $      DD %     Sharpe0  gerçekleşen ağırlık %")
    for k, a in A.items():
        m = np.median(a, 0); print(f"{k:16s} {m[0]:9.3f}  {m[1]:7.3f}  {m[2]:7.4f}  {m[3]:7.3f}")
    ka = A["kademeli-atlama"][:, 0]
    ok = np.c_[ka > A["al-tut"][:, 0], ka > A["sabit-atlama"][:, 0], A["kademeli"][:, 1] >= A["sabit"][:, 1] - 1e-9]
    print(f"kademeli en kötü atlama > al-tut {int(ok[:, 0].sum())}/20, > sabit en kötü atlama {int(ok[:, 1].sum())}/20; kademeli DD sabitten derin değil "
          f"{int(ok[:, 2].sum())}/20; üçü {int(ok.all(1).sum())}/20 → {'GEÇTİ' if ok.all(1).sum() >= 15 else 'geçmedi'}")
    for ref in ("eş-yıllık", "eş-tut"):
        d = A["kademeli"] - A[ref]
        print(f"kademeli − {ref} (tanı): son değer önde {int((d[:, 0] > 0).sum())}/20 (medyan {np.median(d[:, 0]):+.3f} $), DD derin değil {int((d[:, 1] >= -1e-9).sum())}/20, Sharpe0 önde {int((d[:, 2] > 0).sum())}/20")
