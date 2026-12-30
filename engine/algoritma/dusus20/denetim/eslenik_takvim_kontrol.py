"""#21 risk21bd bağımsız tekrarı: temiz RV takviminin IWM'de zamanlama değeri, eşlenmiş rastgele takvimlere karşı (plasebo, sonradan tanı).
Hesaplar donem_fon/donem_tek_koruma ile aynı (2016-19 ve 2021-25 ayrı, 20 başlangıç, taze 500 $, 1,50 $ + %0,1).
Defter: rv_sabit_kontrol.defter (Decimal, hesap500.alim_sinirla kuruş sınırı: alım brüt + ücret ≤ nakit, en büyük sığan 1e-6 adet).
Eşlenmiş takvim: aynı yarım dönem uzunlukları AYNI SIRADA, açılış durumu aynı (açılışta yarımsa ilk dönem 0. günde), son karar günü tam;
tam günler dönemler arasına (ve başa/sona) her parça ≥1 gün olacak biçimde düzgün rastgele bölünür. Emir sayısı aynı çıkar (denetlenir).
DD karşılaştırması toleranslı (TOL). İki takvim kümesi: (A) KENDİ üreticimiz (numpy permütasyonu, tohum 20261230), 999 takvim; (B) üçüncü tarafın aynı takvimleri (onun tohum ve
çekim kuralı yeniden kurularak) — yalnız defter karşılaştırması için.
Sıra: takvimlerin yüzde kaçı gözlenenden KESİN düşük (son, Sharpe0). Ölçüt: ikisi de > %95 ve DD ≥ al-tut, aynı ≥15/20, iki dönemde.
Çalıştır: python3 -I eslenik_takvim_kontrol.py yahoo.csv > ../sonuc/eslenik_takvim.txt"""
import os, io, sys, runpy, contextlib
import numpy as np, pandas as pd
from decimal import Decimal as D

BURA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURA)
from ilk_alarm_kural import kural_agirlik
import hesap500 as H5

TOL = 1e-9    # DD (yüzde puanı) eşitlik toleransı: float yuvarlaması (ör. −1,11e-16) "daha derin" sayılmaz (risk21p dersi)


def dd_derin_degil(a, b, tol=TOL):
    """a (kural DD) b'den (al-tut DD) derin değil mi; ikisi de ≤ 0, tolerans içinde eşit = derin değil."""
    return a >= b - tol


def dd_satiri(ob_dd, al_dd):
    """L85'teki DD karşılaştırması: (toleranslı derin değil, toleranssız float, fark)."""
    return dd_derin_degil(ob_dd, al_dd), ob_dd >= al_dd, ob_dd - al_dd


def olc(p, w):
    nav = defter(p[1:], w, np.zeros(len(w) + 1, bool))[0]; r = nav[1:] / nav[:-1] - 1
    return nav[-1], 100 * (nav / np.maximum.accumulate(nav) - 1).min(), np.sqrt(252) * r.mean() / r.std(ddof=1), nav


def donemler(h):
    x = np.r_[False, h, False].astype(int); k = np.flatnonzero(np.diff(x)); return list(zip(k[::2], k[1::2]))


def kendi(n, boy, acik, rng):
    F = n - sum(boy); m = len(boy) + 1 - int(acik)          # tam gün parçaları (her biri ≥1); açılış yarımsa baş parçası yok
    kes = np.sort(rng.permutation(np.arange(1, F))[:m - 1]); parca = np.diff(np.r_[0, kes, F])
    h = np.zeros(n, bool); i = 0; pi = 0
    if not acik:
        i += parca[0]; pi = 1
    for b in boy:
        h[i:i + b] = True; i += b
        i += parca[pi]; pi += 1
    assert i == n and not h[-1] and h[0] == acik and [e - a for a, e in donemler(h)] == list(boy)
    return h


def onlarinki(n2, boy, acik, rng):
    """Üçüncü tarafın çekimi (yalnız aynı takvimleri yeniden üretmek için): n2 = durum uzunluğu (karar + 2)."""
    full = n2 - 2 - sum(boy); cuts = np.sort(rng.choice(full - 1, len(boy) - int(acik), replace=False)) + 1
    if acik: cuts = np.r_[0, cuts]
    alt = np.zeros(n2, bool)
    for st, sz in zip(cuts + np.cumsum(boy) - boy, boy): alt[st:st + sz] = True
    return alt


if __name__ == "__main__":
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        T = runpy.run_path(os.path.join(BURA, "donem_fon_kontrol.py"), run_name="donem")
        Rv = runpy.run_path(os.path.join(BURA, "rv_sabit_kontrol.py"), run_name="rv_sabit")
    BT, gun, d, donem_defter2 = T["BT"], T["gun"], T["d"], T["defter2"]
    defter = Rv["defter"]; G = defter.__globals__; G["SABIT"], G["ORAN"] = D("1.50"), D("0.001")

    # kuruş örneği (üçüncü taraf): nakit 256,75 $, fiyat 254,995 $, 1 adet
    u = H5.alim_sinirla(D("256.75"), D("1"), D("254.995"), True, D("1.50"), D("0.001"))
    br = H5.kr(u * D("254.995"), True); uc = H5.kr(D("1.50") + D("0.001") * br, True)
    print(f"kuruş örneği: 1 adet → brüt {H5.kr(D('254.995'), True)} + ücret {H5.kr(D('1.50') + D('0.001') * H5.kr(D('254.995'), True), True)} = 256,76 > 256,75; "
          f"alim_sinirla → {u} adet, brüt {br} + ücret {uc} = {br + uc} ≤ 256,75; kalan nakit {D('256.75') - br - uc}")


    for lo, hi in (("2016", "2019"), ("2021", "2025")):
        Zp = gun[(gun >= pd.Timestamp(lo)) & (gun <= pd.Timestamp(hi + "-12-31"))]; R = []; esit = 0; esit_n = 0
        for j in range(20):
            idx = Zp[j:]; n = len(idx) - 2; p = d["IWM"].loc[idx].to_numpy()
            h = kural_agirlik(BT.loc[idx].to_numpy()[:n])[0] == 0.5; boy = [e - a for a, e in donemler(h)]
            al, ob = olc(p, np.ones(n)), olc(p, 1 - 0.5 * h)
            assert np.array_equal(ob[3], donem_defter2(p[1:], 1 - 0.5 * h)[0])
            rg = np.random.default_rng([20261230, int(lo), j]); A = np.array([olc(p, 1 - 0.5 * kendi(n, boy, h[0], rg))[:3] for _ in range(999)])
            rb = np.random.default_rng([62, int(lo), j]); Bn = []
            for _ in range(999):
                hb = onlarinki(n + 2, boy, h[0], rb)[:n]; assert [e - a for a, e in donemler(hb)] == boy
                Bn.append(olc(p, 1 - 0.5 * hb)[:3])
            Bn = np.array(Bn)
            sA = [(A[:, k] < ob[k]).mean() * 100 for k in (0, 2)]; sB = [(Bn[:, k] < ob[k]).mean() * 100 for k in (0, 2)]
            dt, df, fk = dd_satiri(ob[1], al[1])
            R.append([*sA, *sB, dt, np.median(A[:, 0]), np.median(Bn[:, 0]), ob[0], al[0], df, fk])
        R = np.array(R, dtype=float)
        gA = ((R[:, 0] > 95) & (R[:, 1] > 95) & (R[:, 4] > 0)).sum(); gB = ((R[:, 2] > 95) & (R[:, 3] > 95) & (R[:, 4] > 0)).sum()
        print(f"\n#### {lo}-{hi} IWM, 20 başlangıç × 999 takvim; medyan son al-tut {np.median(R[:, 8]):.3f}, temiz RV {np.median(R[:, 7]):.3f}, "
              f"rastgele (kendi) {np.median(R[:, 5]):.3f}, rastgele (üçüncü taraf takvimleri) {np.median(R[:, 6]):.3f}")
        print(f"   kendi takvimlerimiz: son yüzdeliği min/medyan/maks {R[:, 0].min():.3f}/{np.median(R[:, 0]):.3f}/{R[:, 0].max():.3f}, "
              f"Sharpe0 {R[:, 1].min():.3f}/{np.median(R[:, 1]):.3f}/{R[:, 1].max():.3f}; geçen {gA}/20")
        print(f"   üçüncü taraf takvimleri, bizim defter: son {R[:, 2].min():.3f}/{np.median(R[:, 2]):.3f}/{R[:, 2].max():.3f}, "
              f"Sharpe0 {R[:, 3].min():.3f}/{np.median(R[:, 3]):.3f}/{R[:, 3].max():.3f}; geçen {gB}/20")
        print(f"   DD al-tuttan derin değil (tolerans {TOL:g}) {int(R[:, 4].sum())}/20; toleranssız float {int(R[:, 9].sum())}/20; "
              f"eşit sayılan farklar: " + ", ".join(f"j={j} {R[j, 10]:+.2e}" for j in range(20) if R[j, 4] and not R[j, 9]))
