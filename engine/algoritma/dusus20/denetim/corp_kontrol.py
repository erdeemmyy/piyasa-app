"""#21 risk21bl bağımsız tekrarı: CORP ayrıştırması (Dimitriadis, Gneiting, Jordan 2021): Brier = MCB − DSC + UNC, kutusuz.
Yeniden kalibre edilmiş olasılık = tahmine göre monoton artan en küçük kareler uyumu (kendi PAV'ımız: önce eşit tahminler tek blok, sonra
ardışık ihlal eden bloklar birleşir; sklearn yok). MCB = BS − BS(iso), DSC = UNC − BS(iso), UNC = ȳ(1−ȳ).
İzotonik uyum yalnız puanı ayrıştırmak için değerlendirme sonuçlarını kullanır; tahmine, seçime ve hesaba girmez.
Olasılıklar ve ortak uygun günler uygun_gun_kontrol.py'den (670 gün). Ölçüt: ek değişken, iki kesitte de MCB (ve ayrıca Brier) VIX ve RV'den düşük.
Çalıştır: python3 -I corp_kontrol.py yahoo.csv > ../sonuc/corp.txt"""
import os, io, sys, runpy, contextlib
import numpy as np

BURA = os.path.dirname(os.path.abspath(__file__))
sys.argv = sys.argv[:2]
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    U = runpy.run_path(os.path.join(BURA, "uygun_gun_kontrol.py"), run_name="uygun_gun")
Z, P, Y, ortak = U["Z"], U["P"], U["Y"], U["ortak"]
MOD = ["vix", "rv", "term", "credit", "breadth", "neg"]; yil = Z.index.year.to_numpy()
assert ortak.sum() == 670 and Y[ortak].sum() == 82


def pav(p, y):
    o = np.argsort(p, kind="stable"); ps, ys = p[o], y[o]
    bl = []                                   # [toplam y, adet]
    i = 0
    while i < len(ps):
        j = i
        while j + 1 < len(ps) and ps[j + 1] == ps[i]: j += 1
        bl.append([ys[i:j + 1].sum(), j - i + 1]); i = j + 1
        while len(bl) > 1 and bl[-2][0] / bl[-2][1] >= bl[-1][0] / bl[-1][1]:
            a = bl.pop(); bl[-1][0] += a[0]; bl[-1][1] += a[1]
    f = np.repeat([s / n for s, n in bl], [n for s, n in bl]); out = np.empty(len(p)); out[o] = f
    assert np.all(np.diff([s / n for s, n in bl]) > 0)
    return out


def corp(p, y):
    iso = pav(p, y); bs = np.mean((p - y) ** 2); bi = np.mean((iso - y) ** 2); unc = y.mean() * (1 - y.mean())
    assert bi <= bs + 1e-12 and bi <= unc + 1e-12 and abs((unc - bi) - np.var(iso)) < 1e-12
    return np.array([bs, bs - bi, unc - bi, unc])


for ad, m in (("ortak", ortak), ("tümü", np.ones(len(Z), bool))):
    R = {}
    for kes, mm in (("birlikte", m), ("2019-21", m & (yil <= 2021)), ("2022-25", m & (yil >= 2022))):
        print(f"{ad} {kes}: n {mm.sum()}, pozitif {int(Y[mm].sum())}; BS / MCB / DSC / UNC")
        for k in MOD:
            R[(kes, k)] = corp(P[k][mm], Y[mm]); print(f"   {k:8s} " + " / ".join(f"{v:.8f}" for v in R[(kes, k)]))
    for k in ("term", "credit", "breadth", "neg"):
        mcb = all(R[(kes, k)][1] < min(R[(kes, 'vix')][1], R[(kes, 'rv')][1]) for kes in ("2019-21", "2022-25"))
        bs = all(R[(kes, k)][0] < min(R[(kes, 'vix')][0], R[(kes, 'rv')][0]) for kes in ("2019-21", "2022-25"))
        dsc = [R[(kes, k)][2] < R[(kes, 'vix')][2] for kes in ("2019-21", "2022-25")]
        print(f"   {k}: MCB iki kesitte ikisinden düşük {mcb}; Brier+MCB {mcb and bs}; DSC < VIX (19-21, 22-25) {[bool(v) for v in dsc]}")
print("ortak günler, bir karar yılı çıkarılınca vade MCB − VIX, − RV:")
for y in range(2019, 2026):
    mm = ortak & (yil != y); a = {k: corp(P[k][mm], Y[mm])[1] for k in ("vix", "rv", "term")}
    print(f"   {y}: {a['term'] - a['vix']:+.8f} {a['term'] - a['rv']:+.8f}")
