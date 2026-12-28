"""#21 risk21ao bağımsız tekrarı: yalnız-ilk-blok kuralı, alarm kaynağı SPY (R["rv"]), işlem RSP ya da IWM'nin kendi fiyatıyla.
UYARI: SONRADAN TANI; fonlar SPY ile yüksek bağıntılı, 2016-25 dönemi defalarca kullanıldı, bağımsız sınama değildir.
Hiza: karar günü t = SPY kapanışındaki bayrak; emir fonun t+1 kapanışında (aynı borsa takvimi). Fon tarihleri SPY tarihleriyle
gün gün denetlenir: eksik gün, yalnız birinde olan gün, değişmeyen fiyat günü.
Kıyaslar: fonun kendi alarmıyla ilk blok (fon_aktarim_kontrol), kendi alarmıyla yenilenen RV, al-tut; ağırlık eşlemesi: SPY alarmlı
kuralın o başlangıçtaki ortalama karar ağırlığı sabit hedef, yıllık dengeleme (eş-yıllık) ve dokunmadan tutma (eş-tut).
Ölçüt (üçüncü taraf): SPY alarmlı − kendi ilk blok: son değer > 0, DD daha derin değil, Sharpe0 > 0, üçü birlikte ≥15/20, iki fonda.
Çalıştır: python3 -I ortak_alarm_kontrol.py yahoo.csv > ../sonuc/ortak_alarm.txt"""
import os, io, sys, runpy, contextlib
import numpy as np
import pandas as pd

BURA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURA)
from ilk_alarm_kural import kural_agirlik

with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    F = runpy.run_path(os.path.join(BURA, "fon_aktarim_kontrol.py"), run_name="fon_aktarim")
R, Zg, defter, olc, ilk_blok, fon_bayrak, veri = F["R"], F["Zg"], F["defter"], F["olc"], F["ilk_blok"], F["fon_bayrak"], F["veri"]
ham = pd.read_csv(sys.argv[1], index_col=0, parse_dates=True).sort_index()
spyb = R["rv"]

for fon in ("RSP", "IWM"):
    s = veri[fon].dropna(); bay = fon_bayrak(s)
    a = ham.loc["2015":"2025"]
    yalniz_spy = int((a.SPY.notna() & a[fon].isna()).sum()); yalniz_fon = int((a.SPY.isna() & a[fon].notna()).sum())
    sabit = s.loc["2016":"2025"].diff() == 0; spy_sabit = veri.SPY.loc["2016":"2025"].diff() == 0
    print(f"\n#### {fon}: 2015-25 yalnız SPY'de olan gün {yalniz_spy}, yalnız fonda olan {yalniz_fon}; "
          f"2016-25 fon fiyatı değişmeyen gün {int(sabit.sum())} (SPY ile aynı gün {int((sabit & spy_sabit).sum())}): "
          + ", ".join(f"{t:%Y-%m-%d}" for t in sabit[sabit].index))
    if not Zg.index.isin(s.index).all() or not spyb.loc[Zg.index[0]:].index.equals(Zg.index):
        raise RuntimeError("takvim hizası bozuk")
    for bas_, bit in (("2016", "2025"), ("2016", "2020"), ("2021", "2025")):
        Zp = Zg.loc[bas_:bit]; S = {k: [] for k in ("spy-alarm", "kendi-ilk", "kendi-rv", "al-tut", "eş-yıllık", "eş-tut")}; ort = []
        for j in range(20):
            Zj = Zp.iloc[j:]; fiyat = s.loc[Zj.index].to_numpy()[1:]; n = len(fiyat) - 1
            yil = Zj.index.year.to_numpy(); yeni = np.r_[False, yil[1:] != yil[:-1]][1:]; hic = np.zeros(n + 1, bool)
            bs = spyb.loc[Zj.index].to_numpy()[:n]; bf = bay.loc[Zj.index].to_numpy()[:n]
            ws = ilk_blok(bs)[0]; wf = ilk_blok(bf)[0]; wr = kural_agirlik(bf)[0]
            ort.append(int(((ws == 0.5) & (wf == 0.5)).sum()) / max(int((ws == 0.5).sum()), 1))
            for k, w, dg in (("spy-alarm", ws, hic), ("kendi-ilk", wf, hic), ("kendi-rv", wr, hic), ("al-tut", np.ones(n), hic),
                             ("eş-yıllık", np.full(n, ws.mean()), yeni), ("eş-tut", np.full(n, ws.mean()), hic)):
                nav, ag, em, uc = defter(fiyat, w, dg); o = olc(Zj, nav, ag)
                S[k].append([o["son"], o["dd"], o["sh"], o["agr"], em, uc])
        A = {k: np.array(v) for k, v in S.items()}
        print(f"== {bas_} – {bit} (sıfırdan 500 $): SPY alarmlı yarım günlerin kendi alarmlı yarımla örtüşen payı medyanı %{100 * np.median(ort):.1f}")
        print("            son $      DD %     Sharpe0  gerçekleşen ağırlık %  emir  ücret $   | SPY alarmlı önde: son / DD derin değil / Sharpe0 / üçü")
        for k in S:
            m = np.median(A[k], 0); d = A["spy-alarm"] - A[k]; ok = np.c_[d[:, 0] > 0, d[:, 1] >= -1e-9, d[:, 2] > 0]
            ek = "" if k == "spy-alarm" else f"   | {int(ok[:, 0].sum())} / {int(ok[:, 1].sum())} / {int(ok[:, 2].sum())} / {int(ok.all(1).sum())}"
            print(f"{k:10s} {m[0]:9.3f}  {m[1]:7.3f}  {m[2]:7.4f}  {m[3]:7.3f}  {m[4]:4.0f}  {m[5]:7.3f}{ek}")
