"""#21 risk21ad bağımsız tekrarı: göreli örtük oynaklık (vade), kredi, genişlik var olan düşüşün yankısı mı?
Baz model: log VIX + dd, dd(t) = log(SPY(t) / en yüksek(SPY(t−19 … t))) — zirve BUGÜNÜ İÇERİR (dd ≤ 0, yeni 20 günlük zirvede 0).
Adaylar: baz + vade, baz + kredi, baz + genişlik (ayrı ayrı). Hedef, yıllık eğitim (uzun, 2008-05-08'den, ambargo), R eşik ve ilk alarm
ilk_alarm.py ile aynı; ölçekleme eğitim ortalaması / std (ddof 0), sklearn LogisticRegression varsayılanı.
Ölçüt (üçüncü taraf ön tanımı): aday günlük Brier VE ECE10'da VIX, RV ve bazın üçünden de düşük; 20 ayrık ızgaranın (her 20. gün) ≥15'inde
Brier üçünden düşük; ayrıca 500 $ defterde son bakiye (> +0,005 $) VE düşüş (daha hafif) üçüne karşı aynı başlangıçlarda ≥15/20.
'Baz iki tekli modeli kaç ızgarada geçiyor' sonradan bakılmış tanıdır.
Çalıştır: python3 -I dusus_ekli_kontrol.py yahoo.csv > ../sonuc/dusus_ekli.txt"""
import os, io, sys, runpy, contextlib
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression

BURA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURA)
from ilk_alarm_kural import kural_agirlik

with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    M = runpy.run_path(os.path.join(BURA, "ilk_alarm.py"), run_name="ilk_alarm")
X, spy, Zg, defter2, R0, Pt0 = M["X"].copy(), M["spy"], M["Zg"], M["defter2"], M["R"], M["Pt"]

# dd: bugünü içeren son 20 kapanışın zirvesine göre log uzaklık (döngüyle)
c = spy.to_numpy(); dd = np.full(len(c), np.nan); dd_haric = np.full(len(c), np.nan)
for t in range(20, len(c)):
    dd[t] = np.log(c[t] / c[t - 19:t + 1].max()); dd_haric[t] = np.log(c[t] / c[t - 20:t].max())
X["dd"] = pd.Series(dd, spy.index).reindex(X.index)
if X.dd.isna().any() or (X.dd > 0).any():
    raise RuntimeError("dd")
Zd = X.dd.loc["2016":"2025"]; Zh = pd.Series(dd_haric, spy.index).loc[Zd.index]
fark = ~np.isclose(Zd, Zh)
print(f"dd 2016-25: {len(Zd)} gün, dd = 0 (bugün yeni 20 günlük zirve) {int((Zd == 0).sum())} gün. Bugünü dışlayan tanımla (t−20 … t−1) farklı gün {int(fark.sum())}: "
      f"bugün zirve olduğu için {int((fark & (Zd == 0)).sum())}, pencerenin en eski günü (t−20) düştüğü için {int((fark & (Zd < 0)).sum())}")

MOD = {"baz": ["vix", "dd"], "baz+vade": ["vix", "dd", "term"], "baz+kredi": ["vix", "dd", "credit"], "baz+genişlik": ["vix", "dd", "breadth"]}
P, F = {}, {}
for ad, kol in MOD.items():
    pr, fl = [], []
    for yil in range(2013, 2026):
        te = X[X.index.year == yil]; tr = X[X.bit < te.index.min()]
        if tr.bit.max() >= te.index.min():
            raise RuntimeError("ambargo")
        gec = X[X.index < te.index.min()].iloc[-252:]
        a = tr[kol].to_numpy(); m, s = a.mean(0), a.std(0)
        mod = LogisticRegression().fit((a - m) / s, tr.y.to_numpy())
        pt = mod.predict_proba((te[kol].to_numpy() - m) / s)[:, 1]; pg = mod.predict_proba((gec[kol].to_numpy() - m) / s)[:, 1]
        tum = np.r_[pg, pt]
        pr.append(pd.Series(pt, te.index)); fl.append(pd.Series([pt[i] >= np.quantile(tum[i:i + 252], 0.8) for i in range(len(pt))], te.index))
    P[ad] = pd.concat(pr); F[ad] = pd.concat(fl)
P["vix"], P["rv"] = Pt0[("L", "vix")], Pt0[("L", "rv")]; F["vix"], F["rv"] = R0["vix"], R0["rv"]
y = X.y.loc["2016":"2025"]


def puan(p, yy):
    p = p.loc[yy.index]; e = p - yy
    return float((e ** 2).mean()), float(sum(abs(e[np.floor(10 * p) == j].sum()) for j in range(10)) / len(yy))


print("\nolasılık (2016-25): Brier / ECE10")
for k in ("vix", "rv", *MOD):
    b, e = puan(P[k], y); print(f"   {k:13s} {b:.7f} / {e:.7f}")
iz = lambda k, j: puan(P[k], y.iloc[j::20])[0]
print(f"   [sonradan tanı] baz, VIX ve RV'nin ikisinden de düşük Brier: {sum(iz('baz', j) < min(iz('vix', j), iz('rv', j)) for j in range(20))}/20 ızgara")


def yol(k, j):
    Zj = Zg.iloc[j:]; fiyat = spy.loc[Zj.index].to_numpy()[1:]; n = len(fiyat) - 1
    w = kural_agirlik(F[k].loc[Zj.index].to_numpy()[:n])[0]; nav, emir, uc = defter2(fiyat, w)
    return nav[-1], 100 * (nav / np.maximum.accumulate(nav) - 1).min(), emir, uc, 100 * float((w == .5).mean())


D = {k: np.array([yol(k, j) for j in range(20)]) for k in ("vix", "rv", *MOD)}
print("\n500 $ (20 başlangıç medyanı): son $ / düşüş % / emir / ücret $ / yarım gün %")
for k, v in D.items():
    m = np.median(v, axis=0); print(f"   {k:13s} {m[0]:9.3f} / {m[1]:8.3f} / {m[2]:3g} / {m[3]:8.3f} / {m[4]:6.3f}")

REF = ("vix", "rv", "baz")
print("\naday ölçütleri (kıyas: VIX, RV, baz)")
for k in ("baz+vade", "baz+kredi", "baz+genişlik"):
    bk = puan(P[k], y); gun = all(bk[0] < puan(P[r], y)[0] and bk[1] < puan(P[r], y)[1] for r in REF)
    izg = sum(all(iz(k, j) < iz(r, j) for r in REF) for j in range(20))
    ort = np.ones(20, bool); parca = []
    for r in REF:
        a = D[k][:, 0] - D[r][:, 0] > .005; b = D[k][:, 1] - D[r][:, 1] > 1e-6; ort &= a & b; parca.append(f"{r} son {a.sum()}/düşüş {b.sum()}/ikisi {(a & b).sum()}")
    yak = Zd >= np.log(.98)
    kat = [puan(P[k], y[msk])[0] - puan(P["baz"], y[msk])[0] for msk in (yak, ~yak)]
    print(f"   {k:13s} günlük Brier+ECE üçünden düşük: {'evet' if gun else 'hayır'} | ızgara {izg}/20 | 500 $ ortak {int(ort.sum())}/20 → "
          f"{'GEÇTİ' if gun and izg >= 15 and ort.sum() >= 15 else 'geçmedi'}")
    print(f"      {' ; '.join(parca)}")
    print(f"      tanımlayıcı: Brier farkı bazdan, zirveye %2 yakın ({int(yak.sum())} gün) {kat[0]:+.6f}, daha aşağıda ({int((~yak).sum())} gün) {kat[1]:+.6f}")
