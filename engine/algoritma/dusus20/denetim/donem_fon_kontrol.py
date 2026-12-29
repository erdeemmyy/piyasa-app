"""#21 risk21ba bağımsız tekrarı: temiz günlü RV ilk alarmının (temiz_gun_kontrol) fon aktarımı, dönem başına ayrı 500 $ hesap.
SPY sinyalleri DONDURULMUŞ (R["rv"] bayrağı ∧ temiz, tam seriden; geçmiş 2020 dahil korunur), yalnız işlem gören fon değişir (SPY/RSP/IWM).
Her dönem (2016-19, 2021-25, 2016-25) ve her başlangıç j (dönem içi ilk 20 gün): pozisyon sıfır açılır; ilk alarm takvimi yalnız hesap içindeki
bayraklarla kurulur (önceki dönemden blok taşınmaz). Kollar: al-tut, sınırsız RV, temiz RV. 1,50 $ + %0,1, Decimal defter (ilk_alarm.defter2).
Ölçüt (üçüncü taraf): temiz RV, aynı başlangıçta hem al-tut hem sınırsız RV'ye karşı son > , Sharpe0 > , DD ≥ (üçü birden), ≥15/20; her fon ve dönemde.
Sıfırlama ve geçmiş denetimi: (1) hesap ağırlıkları = kural_agirlik(hesap içi bayrak), ilk gün tam; tam seri takviminde açılışta süren blok sayısı
raporlanır (bu bloklar hesaba taşınmaz). (2) Hesap içi bayrak = tam seri bayrağı (eşik geçmiş 252 günden, dönem öncesi dahil); geçmiş dönem başında kesilseydi ilk
252 günde eşik olmazdı: o günlerdeki bayrak günleri sayılır.
Çalıştır: python3 -I donem_fon_kontrol.py yahoo.csv > ../sonuc/donem_fon.txt"""
import os, io, sys, runpy, contextlib
import numpy as np, pandas as pd

BURA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURA)
from ilk_alarm_kural import kural_agirlik

with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    T = runpy.run_path(os.path.join(BURA, "temiz_gun_kontrol.py"), run_name="temiz")
R, temiz, defter2, y, d, Pr = T["R"], T["temiz"], T["defter2"], T["y"], T["M"]["d"], T["M"]["Pr"]
gun = y.index; BR = R["rv"].loc[gun]; BT = BR & temiz.loc[gun]
TUM = {"rv": kural_agirlik(BR.to_numpy())[1], "temiz": kural_agirlik(BT.to_numpy())[1]}     # 2016-25 tam takvimin blok başları (yalnız açılış durumu için)


def olc(fon, Zj, w):
    p = d[fon].loc[Zj.index].to_numpy(); assert (p > 0).all()
    v = defter2(p[1:], w)[0]; r = v[1:] / v[:-1] - 1
    return v[-1], 100 * (v / np.maximum.accumulate(v) - 1).min(), np.sqrt(252) * r.mean() / r.std(ddof=1)


for lo, hi in (("2016", "2019"), ("2021", "2025"), ("2016", "2025")):
    Zp = gun[(gun >= pd.Timestamp(lo)) & (gun <= pd.Timestamp(hi + "-12-31"))]
    fark = int(BR.loc[Zp].to_numpy()[:252].sum()); fark_t = int(BT.loc[Zp].to_numpy()[:252].sum())   # geçmiş kesilseydi ilk 252 günde eşik olmazdı
    tas = {a: sum(1 for j in range(20) if any(b < gun.get_loc(Zp[j]) <= b + 19 for b in TUM[a])) for a in TUM}
    print(f"\n#### {lo}-{hi}: hesap içi bayrak = tam seri bayrağı (geçmiş korunur); geçmiş dönem başında kesilseydi ilk 252 günde eşik olmaz, kaybolacak bayrak günü RV {fark}, temiz {fark_t}. "
          f"2016-25 tam takviminde hesap açılışından ÖNCE başlamış ve süren blok (hesaba taşınmaz): RV {tas['rv']}/20, temiz {tas['temiz']}/20")
    for fon in ("SPY", "RSP", "IWM"):
        S = {a: [] for a in ("al-tut", "rv", "temiz")}; sif = 0
        for j in range(20):
            Zj = pd.DataFrame(index=Zp[j:]); n = len(Zj) - 2
            for a in S:
                w = np.ones(n) if a == "al-tut" else kural_agirlik((BR if a == "rv" else BT).loc[Zj.index].to_numpy()[:n])[0]
                if a != "al-tut":
                    b = (BR if a == "rv" else BT).loc[Zj.index].to_numpy()[:n]
                    sif += (w[0] == (0.5 if b[0] else 1.0))
                S[a].append(olc(fon, Zj, w))
        A = {a: np.array(v) for a, v in S.items()}; t = A["temiz"]
        gec = np.ones(20, bool)
        for ref in ("al-tut", "rv"):
            gec &= (t[:, 0] > A[ref][:, 0]) & (t[:, 2] > A[ref][:, 2]) & (t[:, 1] >= A[ref][:, 1])
        print(f"{fon}: medyan son al-tut / RV / temiz {np.median(A['al-tut'][:, 0]):.3f} / {np.median(A['rv'][:, 0]):.3f} / {np.median(t[:, 0]):.3f}; "
              f"DD {np.median(A['al-tut'][:, 1]):.4f} / {np.median(A['rv'][:, 1]):.4f} / {np.median(t[:, 1]):.4f}; "
              f"Sharpe0 {np.median(A['al-tut'][:, 2]):.4f} / {np.median(A['rv'][:, 2]):.4f} / {np.median(t[:, 2]):.4f}; "
              f"son > al-tut {int((t[:, 0] > A['al-tut'][:, 0]).sum())}/20, > RV {int((t[:, 0] > A['rv'][:, 0]).sum())}/20; ortak {int(gec.sum())}/20; "
              f"ilk gün ağırlığı hesap içi bayrağa göre {sif}/40")

# Geçmişin geçme sonucuna etkisi (2021-25, yalnız yeniden hesap): (a) iki RV kolunda dönemin ilk 252 seansında bayrak kapalı;
# (b) SPY 20 günlük RV ve 252 günlük eşik yalnız 2021 verisinden (log RV ≥ önceki 252 günün 0,8 yüzdeliği; temiz koşulu tam seriden).
def gecis(BRx, BTx, lo, hi, fon):
    Zp = gun[(gun >= pd.Timestamp(lo)) & (gun <= pd.Timestamp(hi + "-12-31"))]; S = {a: [] for a in ("al-tut", "rv", "temiz")}
    for j in range(20):
        Zj = pd.DataFrame(index=Zp[j:]); n = len(Zj) - 2
        for a in S:
            w = np.ones(n) if a == "al-tut" else kural_agirlik((BRx if a == "rv" else BTx).loc[Zj.index].to_numpy()[:n])[0]
            S[a].append(olc(fon, Zj, w))
    A = {a: np.array(v) for a, v in S.items()}; t = A["temiz"]; g = np.ones(20, bool)
    for ref in ("al-tut", "rv"):
        g &= (t[:, 0] > A[ref][:, 0]) & (t[:, 2] > A[ref][:, 2]) & (t[:, 1] >= A[ref][:, 1])
    return int(g.sum()), np.median(t, 0), np.median(A["rv"][:, 0])


Zp = gun[gun >= pd.Timestamp("2021")]
kapa = pd.Series(np.r_[np.zeros(252, bool), np.ones(len(Zp) - 252, bool)], Zp)
a_rv, a_t = BR.loc[Zp] & kapa, BT.loc[Zp] & kapa
s21 = d.SPY.loc["2021":]; lr = np.log(s21.pct_change().rolling(20).std())
b_rv = (lr >= lr.shift().rolling(252).quantile(0.8)).reindex(Zp).fillna(False).astype(bool); b_t = b_rv & temiz.loc[Zp]
print("\n#### 2021-25 geçmiş duyarlılığı (temiz RV vs al-tut ve RV, ortak /20; temiz medyan son / DD / Sharpe0; RV medyan son)")
for ad, x, z_ in (("tam geçmiş", BR, BT), ("(a) ilk 252 seans bayrak kapalı", a_rv, a_t), ("(b) RV ve eşik yalnız 2021'den", b_rv, b_t)):
    for fon in ("RSP", "IWM"):
        k, m, mr = gecis(x, z_, "2021", "2025", fon)
        print(f"{ad:34s} {fon}: ortak {k}/20; temiz {m[0]:.3f} / {m[1]:.4f} / {m[2]:.4f}; RV {mr:.3f}")
print(f"(b) bayrak günleri 2021-25: {int(b_rv.sum())} (tam geçmiş {int(BR.loc[Zp].sum())}); ilk bayrak {b_rv.idxmax():%Y-%m-%d}")
