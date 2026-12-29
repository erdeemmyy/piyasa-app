"""#21 risk21ar bağımsız tekrarı: SPY alarmlı ilk blokta 10 + 10 tamamlayıcı ağırlık; ağırlık, ilk alarm günündeki RV20'nin
GEÇMİŞ ilk alarm günlerine göre sırası. SONRADAN TANI: bağıntılı fonlar (RSP, IWM), aynı 2016-25 dönemi.
Sıra: a = (#{geçmiş > x} + 0,5·#{geçmiş = x} + 0,5) / (len(geçmiş) + 1); x = SPY günlük getirisinin 20 günlük std'si.
Geçmiş = 2012-15 SPY bayrağında ilk-blok kuralının ilk alarm günleri, sonra her yeni ilk alarm eklenir (yol başına).
Blok: ilk 10 karar günü a, sonraki 10 karar günü 1 − a (toplam 10 = sabit %50 ile aynı planlı ağırlık); 11. günde zorunlu dengeleme.
Kıyaslar: al-tut; sabit %50; 'orta' = sabit + 11. günde zorunlu dengeleme (yalnız masraf etkisi); sıralı; en etkili tek blok atlama.
Defter rv_sabit_kontrol.defter (kuruş sınırlı alım); her normal defter hesap500_genel ile ayrıca karşılaştırılır.
Ölçüt (üçüncü taraf): sıralı − sabit: son > 0, Sharpe0 > 0, DD derin değil, ve sıralı en kötü atlama > al-tut; dördü ≥15/20, iki fonda.
Çalıştır: python3 -I sirali_blok_kontrol.py yahoo.csv > ../sonuc/sirali_blok.txt"""
import os, io, sys, runpy, contextlib
import numpy as np
import pandas as pd

BURA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURA)
from ilk_alarm_kural import SURE

with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    F = runpy.run_path(os.path.join(BURA, "fon_aktarim_kontrol.py"), run_name="fon_aktarim")
    Y = runpy.run_path(os.path.join(BURA, "yavas_kural_kontrol.py"), run_name="yavas")
R, Zg, olc, ilk_blok, fon_bayrak, veri = F["R"], F["Zg"], F["olc"], F["ilk_blok"], F["fon_bayrak"], F["veri"]
defter = F["defter"]; h500 = Y["hesap500_genel"]; G = defter.__globals__
sp = veri["SPY"].dropna(); v = pd.Series((sp / sp.shift(1) - 1).rolling(20).std().to_numpy(), sp.index)

# geçmiş: 2012-15 bayrağı (ham RV bayrağı; 2016-25'te model bayrağıyla aynı olduğu fon_aktarim'de denetlendi)
bs = fon_bayrak(sp).loc["2012-01-01":"2015-12-31"]
if bs.iloc[:5].any():
    raise RuntimeError("geçmiş dönem bayrakla başlıyor; ilk alarm belirsiz")
_, bas0, yen0 = ilk_blok(bs.to_numpy())
GECMIS = [float(v.loc[bs.index[t]]) for t in bas0 if t not in yen0]
print(f"geçmiş ilk alarm günü {len(GECMIS)}: " + ", ".join(f"{bs.index[t]:%Y-%m-%d}" for t in bas0 if t not in yen0))


def sira(x, gecmis):
    g = np.array(gecmis); return (int((g > x).sum()) + 0.5 * int((g == x).sum()) + 0.5) / (len(g) + 1)


kurus_acik = []; BAGLAM = {}
_eski = G["alim_sinirla"]


def _izle(nakit, u, f, kurus=True, sab=None, oran=None):
    """Kuruş sınırı olayını bağlamıyla kaydeder: fon, başlangıç, senaryo, atlanan blok, işlem günü (defterin k'sı → Zj gün k+1)."""
    r = _eski(nakit, u, f, kurus, sab, oran)
    if r != u:
        k = sys._getframe(1).f_locals["k"]; Zj = BAGLAM["Zj"]
        kurus_acik.append(dict(fon=BAGLAM["fon"], j=BAGLAM["j"], senaryo=BAGLAM["senaryo"], atlanan=BAGLAM.get("atlanan"),
                               gun=Zj.index[k + 1], k=k, fiyat=f, nakit=nakit, adet=u, yeni=r))
    return r


G["alim_sinirla"] = _izle
uyumsuz = []
for fon in ("RSP", "IWM"):
    s = veri[fon].dropna(); S = {k: [] for k in ("al-tut", "sabit", "orta", "sıralı", "sıralı-atlama")}; esle = 0
    for j in range(20):
        Zj = Zg.iloc[j:]; fiyat = s.loc[Zj.index].to_numpy()[1:]; n = len(fiyat) - 1; hic = np.zeros(n + 1, bool)
        ws, bas, yen = ilk_blok(R["rv"].loc[Zj.index].to_numpy()[:n]); ilkler = [t for t in bas if t not in yen]
        wr = np.ones(n); dg = np.zeros(n + 1, bool); gec = list(GECMIS)
        for t in ilkler:
            x = float(v.loc[Zj.index[t]]); a = sira(x, gec); gec.append(x)
            wr[t:t + 10] = a; wr[t + 10:t + SURE] = 1 - a
            if t + 10 < n:
                dg[t + 10] = True
            if j == 0 and Zj.index[t] == pd.Timestamp("2020-02-21"):
                print(f"2020-02-21: geçmiş {len(gec) - 1} ilk alarm, ağırlık {a:.10f} / {1 - a:.10f}")
        dgo = np.zeros(n + 1, bool)
        for t in ilkler:
            if t + 10 < n:
                dgo[t + 10] = True
        BAGLAM.update(fon=fon, j=j, Zj=Zj, atlanan=None)
        for k, w, d_ in (("al-tut", np.ones(n), hic), ("sabit", ws, hic), ("orta", ws, dgo), ("sıralı", wr, dg)):
            BAGLAM["senaryo"] = k; once = len(kurus_acik); r = defter(fiyat, w, d_); nk, ne = h500(fiyat, w, d_)
            ok = abs(float(nk) - r[0][-1]) < 1e-9 and ne == r[2]; esle += ok
            if not ok or len(kurus_acik) > once:
                uyumsuz.append((fon, j, k, ok, len(kurus_acik) - once))
            S[k].append(olc(Zj, r[0], r[1]))
        en = None
        for t in ilkler:
            u = wr.copy(); u[t:t + SURE] = 1.0; z = dg.copy(); z[t:t + SURE] = False
            BAGLAM.update(senaryo="sıralı-atlama", atlanan=Zj.index[t]); r = defter(fiyat, u, z)
            if en is None or r[0][-1] < en[0][-1]:
                en = r
        S["sıralı-atlama"].append(olc(Zj, en[0], en[1]))
    A = {k: np.array([[o["son"], o["dd"], o["sh"], o["agr"]] for o in x]) for k, x in S.items()}
    print(f"\n#### {fon}: normal defter hesap500_genel ile aynı {esle}/80")
    print("                 son $      DD %     Sharpe0  gerçekleşen ağırlık %")
    for k, a in A.items():
        m = np.median(a, 0); print(f"{k:15s} {m[0]:9.3f}  {m[1]:7.3f}  {m[2]:7.4f}  {m[3]:7.3f}")
    for ref in ("sabit", "orta"):
        d = A["sıralı"] - A[ref]
        ok = np.c_[d[:, 0] > 0, d[:, 2] > 0, d[:, 1] >= -1e-9, A["sıralı-atlama"][:, 0] > A["al-tut"][:, 0]]
        print(f"sıralı − {ref}: son {int(ok[:, 0].sum())}/20, Sharpe0 {int(ok[:, 1].sum())}/20, DD derin değil {int(ok[:, 2].sum())}/20, "
              f"en kötü atlama > al-tut {int(ok[:, 3].sum())}/20; dördü {int(ok.all(1).sum())}/20" + (" → " + ("GEÇTİ" if ok.all(1).sum() >= 15 else "geçmedi") if ref == "sabit" else " (tanı)"))
print(f"\nkuruş sınırı devreye giren alım (normal + atlama yolları): {len(kurus_acik)}")
for e in kurus_acik:
    at = f", atlanan blok {e['atlanan']:%Y-%m-%d}" if e["atlanan"] is not None else ""
    print(f"   {e['fon']} başlangıç {e['j']} {e['senaryo']}{at}: işlem {e['gun']:%Y-%m-%d} (k={e['k']}), fiyat {e['fiyat']}, nakit {e['nakit']} $, adet {e['adet']} → {e['yeni']}")
print("normal yollarda kuruş sınırı ya da hesap500_genel uyumsuzluğu: " + ("; ".join(f"{f} başlangıç {j} {k} (eşleşme {o}, sınır {c})" for f, j, k, o, c in uyumsuz) if uyumsuz else "yok"))
