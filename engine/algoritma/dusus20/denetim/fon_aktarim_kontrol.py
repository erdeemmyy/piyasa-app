"""#21 risk21an bağımsız tekrarı: yalnız-ilk-blok kuralı (ilk_blok_kontrol) her fonun KENDİ RV alarmıyla SPY, RSP, IWM'de.
UYARI: fonlar birbiriyle yüksek bağıntılı ve 2016-25 dönemi daha önce defalarca kullanıldı; bu bağımsız bir sınama değildir.
Fon alarmı: x_t = log std(günlük getiri, son 20), bayrak_t = x_t ≥ önceki 252 günün x değerlerinin 0,8 yüzdeliği.
(Tek değişkenli yıllık lojistik modelin yeniden puanlanmış olasılığı x'in tekdüze dönüşümü olduğundan SPY'de R["rv"] ile aynı
olmalı; bu, aşağıda gün gün denetlenir.)
Yıllık taban: 2013-15'te o fonun kendi bayraklarıyla yalnız-ilk-blok kuralının ortalama karar ağırlığı (son iki gün hariç)
sabit hedef, her yılın ilk seansında yeniden dengelenir. Her alt dönem 500 $ ile sıfırdan başlar; takvim (blok başlangıçları)
alt dönemin ilk gününden yeniden kurulur. Defter rv_sabit_kontrol.defter (Decimal, 1,50 $ + 10 bp, ertesi kapanış).
Ölçüt (üçüncü taraf): her fonda yeni − kendi RV: son değer > 0, DD daha derin değil, Sharpe0 > 0, üçü birlikte ≥15/20.
Çalıştır: python3 -I fon_aktarim_kontrol.py yahoo.csv > ../sonuc/fon_aktarim.txt"""
import os, io, sys, runpy, contextlib
import numpy as np
import pandas as pd

BURA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURA)
from ilk_alarm_kural import kural_agirlik

with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    M = runpy.run_path(os.path.join(BURA, "ilk_blok_kontrol.py"), run_name="ilk_blok")
R, Zg, defter, olc, ilk_blok = M["R"], M["Zg"], M["defter"], M["olc"], M["ilk_blok"]
veri = pd.read_csv(sys.argv[1], index_col=0, parse_dates=True).sort_index().dropna(subset=["SPY"]).round(6)


def fon_bayrak(s):
    x = np.log(s.pct_change().rolling(20).std()).to_numpy(); o = np.zeros(len(x), bool)
    for i in range(272, len(x)):
        o[i] = x[i] >= np.quantile(x[i - 252:i], 0.8)
    return pd.Series(o, s.index)


if __name__ == "__main__":
    for fon in ("SPY", "RSP", "IWM"):
        s = veri[fon].dropna(); bay = fon_bayrak(s)
        if not s.index.is_unique or (s <= 0).any() or not Zg.index.isin(s.index).all():
            raise RuntimeError(f"{fon} verisi eksik")
        if fon == "SPY":
            fark = int((bay.loc[R["rv"].index] != R["rv"]).sum())
            print(f"SPY ham RV bayrağı ile model bayrağı (R['rv']) farklı gün sayısı: {fark}/{len(R['rv'])}")
        tr = bay.loc["2013":"2015"].to_numpy(); hedef = float(ilk_blok(tr)[0][:-2].mean())
        print(f"\n#### {fon}: 2013-15 ilk-blok ortalama hedef {hedef:.10f}")
        for bas_, bit in (("2016", "2025"), ("2016", "2020"), ("2021", "2025")):
            Zp = Zg.loc[bas_:bit]; S = {k: [] for k in ("ilk", "rv", "al-tut", "yıllık")}; bl = []
            for j in range(20):
                Zj = Zp.iloc[j:]; fiyat = s.loc[Zj.index].to_numpy()[1:]; n = len(fiyat) - 1
                yil = Zj.index.year.to_numpy(); yeni = np.r_[False, yil[1:] != yil[:-1]][1:]; hic = np.zeros(n + 1, bool)
                b = bay.loc[Zj.index].to_numpy()[:n]
                wr, bas = kural_agirlik(b); wi, _, yen = ilk_blok(b)
                if bas and bas[0] != int(np.argmax(b)):
                    raise RuntimeError("takvim alt dönemin ilk bayrağından başlamıyor")
                bl.append([len(bas), len(yen)])
                for k, w, dg in (("ilk", wi, hic), ("rv", wr, hic), ("al-tut", np.ones(n), hic), ("yıllık", np.full(n, hedef), yeni)):
                    nav, ag, em, uc = defter(fiyat, w, dg); o = olc(Zj, nav, ag)
                    S[k].append([o["son"], o["dd"], o["sh"], o["agr"], em, uc])
            A = {k: np.array(v) for k, v in S.items()}; bm = np.median(np.array(bl), 0)
            print(f"== {bas_} – {bit} (sıfırdan 500 $): blok medyanı {bm[0]:.0f}, kesintisiz yenileme {bm[1]:.0f}")
            print("            son $      DD %     Sharpe0  gerçekleşen ağırlık %  emir  ücret $   | ilk önde: son / DD derin değil / Sharpe0 / üçü")
            for k in S:
                m = np.median(A[k], 0); d = A["ilk"] - A[k]; ok = np.c_[d[:, 0] > 0, d[:, 1] >= -1e-9, d[:, 2] > 0]
                ek = "" if k == "ilk" else f"   | {int(ok[:, 0].sum())} / {int(ok[:, 1].sum())} / {int(ok[:, 2].sum())} / {int(ok.all(1).sum())}"
                print(f"{k:8s} {m[0]:9.3f}  {m[1]:7.3f}  {m[2]:7.4f}  {m[3]:7.3f}  {m[4]:4.0f}  {m[5]:7.3f}{ek}")
