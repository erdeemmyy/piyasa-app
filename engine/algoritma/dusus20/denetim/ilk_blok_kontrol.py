"""#21 risk21am bağımsız tekrarı: yalnız İLK alarm bloğunda yarım ağırlık, kesintisiz yenilenen bloklarda tam SPY.
Takvim (kural_agirlik, değişmedi): bayrak günü 20 seanslık blok açılır, blok içindeki bayraklar uzatmaz; blok bitince ilk bayrak
gününde yeni blok açılır. Yeni blok önceki bitişin HEMEN ertesi günü (bas[m] = bas[m−1] + 20) açılıyorsa "kesintisiz yenileme"
sayılır ve tam SPY tutulur (gölge blok; takvim yine sürer, bu yüzden ilk alarm tarihleri RV ile aynı). Arada bayraksız en az bir
karar günü varsa sonraki blok yeniden İLK alarm olur.
Ağırlık eşlemesi (SONRADAN TANI): her başlangıçta yeni kuralın ortalama karar ağırlığı sabit hedef yapılır; yıllık dengeleme ve
dokunmadan tutma ile ölçülür. Hedef kuralın kendi sonucundan alındığı için işlem yapılabilir kıyas değildir.
Ölçüt (üçüncü taraf): yeni − RV son değer > 0, DD daha derin değil, Sharpe0 > 0, üçü birlikte ≥15/20.
Çalıştır: python3 -I ilk_blok_kontrol.py yahoo.csv > ../sonuc/ilk_blok.txt"""
import os, io, sys, runpy, contextlib
import numpy as np

BURA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURA)
from ilk_alarm_kural import kural_agirlik, SURE

with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    M = runpy.run_path(os.path.join(BURA, "rv_sabit_kontrol.py"), run_name="rv_sabit")
spy, R, Zg, defter, olc = M["spy"], M["R"], M["Zg"], M["defter"], M["olc"]


def ilk_blok(bayrak):
    w, bas = kural_agirlik(bayrak)
    w2 = np.ones(len(w)); yen = []
    for m, t in enumerate(bas):
        if m and t == bas[m - 1] + SURE:
            yen.append(t)
        else:
            w2[t:t + SURE] = 0.5
    return w2, bas, yen


def test():
    b = np.ones(82, bool); b[40] = False
    w2, bas, yen = ilk_blok(b)
    bek = np.ones(82); bek[:20] = bek[41:61] = 0.5
    assert bas == [0, 20, 41, 61, 81] and yen == [20, 61, 81] and np.array_equal(w2, bek)
    for i in range(1, 82):                                               # geriye dönük değişmez
        assert np.array_equal(ilk_blok(b[:i])[0], bek[:i])
    b = np.zeros(60, bool); b[[0, 21, 45]] = True                        # bayrak 20'de değil 21'de → yeni İLK
    assert ilk_blok(b)[2] == [] and (ilk_blok(b)[0] == 0.5).sum() == 55   # 0-19, 21-40, 45-59


test()


def kos(bas, bit):
    Zp = Zg.loc[bas:bit]; S = {k: [] for k in ("rv", "ilk", "al-tut", "eş-yıllık", "eş-tut")}; blk = []; agr = {k: [] for k in S}
    for j in range(20):
        Zj = Zp.iloc[j:]; fiyat = spy.loc[Zj.index].to_numpy()[1:]; n = len(fiyat) - 1
        yil = Zj.index.year.to_numpy(); yeni = np.r_[False, yil[1:] != yil[:-1]][1:]; hic = np.zeros(n + 1, bool)
        bay = R["rv"].loc[Zj.index].to_numpy()[:n]
        wr, b_ = kural_agirlik(bay); wi, b2, yen = ilk_blok(bay)
        if b_ != b2 or not np.array_equal(wr[wi == 0.5], wi[wi == 0.5]):
            raise RuntimeError("ilk alarm tarihleri RV'den farklı")
        tam = [t for t in b_ if t + SURE + 1 <= n]                       # getirisi tam ölçülebilen bloklar
        g = {t: fiyat[t + SURE] / fiyat[t] - 1 for t in tam}             # blok getiri: karar t+1 … t+21 kapanışı
        ilk_ = [t for t in tam if t not in yen]; ye_ = [t for t in tam if t in yen]
        blk.append([len(ilk_), len(ye_), sum(g[t] > 0 for t in ye_), 100 * np.median([g[t] for t in ilk_]), 100 * np.median([g[t] for t in ye_]) if ye_ else np.nan])
        hedef = wi.mean()
        for k, w, dg in (("rv", wr, hic), ("ilk", wi, hic), ("al-tut", np.ones(n), hic), ("eş-yıllık", np.full(n, hedef), yeni), ("eş-tut", np.full(n, hedef), hic)):
            nav, ag, em, uc = defter(fiyat, w, dg); o = olc(Zj, nav, ag)
            S[k].append([o["son"], o["dd"], o["sh"], o["agr"], em, uc])
    print(f"\n== {bas} – {bit} (sıfırdan 500 $, 20 başlangıç) ==")
    b = np.median(np.array(blk, float), axis=0)
    print(f"tam blok medyanı: ilk {b[0]:.0f}, kesintisiz yenileme {b[1]:.0f} (artı {b[2]:.0f}); SPY blok getirisi medyanı ilk {b[3]:+.3f} %, yenileme {b[4]:+.3f} %")
    print("            son $      DD %     Sharpe0  ağırlık %  emir  ücret $")
    for k in S:
        m = np.median(np.array(S[k]), axis=0)
        print(f"{k:10s} {m[0]:9.3f}  {m[1]:7.3f}  {m[2]:7.4f}  {m[3]:7.3f}  {m[4]:4.0f}  {m[5]:7.3f}")
    A = {k: np.array(v) for k, v in S.items()}
    for ref in ("rv", "eş-yıllık", "eş-tut"):
        d = A["ilk"] - A[ref]; ok = np.c_[d[:, 0] > 0, d[:, 1] >= -1e-9, d[:, 2] > 0]
        print(f"ilk − {ref}: son değer önde {int(ok[:, 0].sum())}/20 (medyan {np.median(d[:, 0]):+.3f} $), DD derin değil {int(ok[:, 1].sum())}/20, "
              f"Sharpe0 önde {int(ok[:, 2].sum())}/20, üçü birlikte {int(ok.all(1).sum())}/20" + (" → " + ("GEÇTİ" if ok.all(1).sum() >= 15 else "geçmedi") if ref == "rv" else " (tanı)"))
    return A


if __name__ == "__main__":
    A = kos("2016", "2025")
    kos("2016", "2020")
    kos("2021", "2025")
