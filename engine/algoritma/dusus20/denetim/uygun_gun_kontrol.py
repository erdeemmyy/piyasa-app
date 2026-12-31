"""#21 risk21bk bağımsız tekrarı: yalnız "karar verilebilir" günlerde puanlama (Giacomini-White: karar anındaki bilgiye koşullama; betimsel).
Olasılıklar negatif_pay_kontrol.py'den (#67 dondurulmuş). p = temizse olasılık, değilse 0; bayrak p ≥ 0,20.
Uygun gün (başlangıç 0): kural_agirlik bloğu içinde değil (blok başlangıç günü uygun, sonraki 19 gün kilitli) ve son iki gün değil.
Kendi tanımımız bloklardan; ayrıca "sonraki uygun gün" sayacıyla denetlenir. Ortak = temiz ∧ altı yöntemin hepsinde uygun; ikili = temiz ∧ RV ve aday uygun.
RV − aday Brier katkısı dört ayrık grupta (ortak / temiz ama kilitli / temiz değil / son iki gün).
Ek: vade avantajının kalibrasyon kutularına duyarlılığı: eşit genişlikli 5…25 kutu ve eşit sayılı (çeyreklik/ondalık/yirmilik) kutularla ECE.
Çalıştır: python3 -I uygun_gun_kontrol.py yahoo.csv > ../sonuc/uygun_gun.txt"""
import os, io, sys, runpy, contextlib
import numpy as np, pandas as pd

BURA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURA)
from ilk_alarm_kural import kural_agirlik

sys.argv = sys.argv[:2]
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    N_ = runpy.run_path(os.path.join(BURA, "negatif_pay_kontrol.py"), run_name="negatif_pay")
Z = N_["Z"]; N = len(Z); assert N == 1760
MOD = ["vix", "rv", "term", "credit", "breadth", "neg"]; Y = Z.y.to_numpy().astype(float); T = Z.temiz.to_numpy()
P = {k: Z["p" + k].to_numpy() for k in MOD}


def uygun(bayrak):
    n = N - 2; w, bas = kural_agirlik(bayrak[:n]); ok = np.zeros(N, bool); ok[:n] = w == 1.0; ok[bas] = True
    sira = 0
    for i in range(N):
        assert ok[i] == (sira <= i < N - 2)
        if ok[i] and bayrak[i]: sira = i + 20
    return ok


OK = {k: uygun(np.where(T, P[k], 0.0) >= 0.2) for k in MOD}
ortak = T & np.logical_and.reduce([OK[k] for k in MOD]); ikili = T & OK["rv"] & OK["neg"]
erken = Z.index.year.to_numpy() <= 2021; canli = np.arange(N) < N - 2
gr = {"ortak": ortak, "temiz-kilitli": canli & T & ~ortak, "temiz değil": canli & ~T, "son iki gün": ~canli}
assert (sum(m.astype(int) for m in gr.values()) == 1).all()
kaz = (P["rv"] - Y) ** 2 - (P["neg"] - Y) ** 2
print("grup: n, pozitif, (RV − aday) Brier katkısı ×1e6 / 1760")
for ad, m in list(gr.items()) + [("ikili", ikili), ("tümü", np.ones(N, bool))]:
    print(f"   {ad}: {m.sum()}, {int(Y[m].sum())}, {kaz[m].sum() * 1e6 / N:+.3f}")


def ece_g(p, y, B): e = p - y; k = np.minimum(np.floor(B * p).astype(int), B - 1); return sum(abs(e[k == j].sum()) for j in range(B)) / len(y)
def ece_q(p, y, B):
    e = p - y; o = np.argsort(p, kind="stable"); parca = np.array_split(o, B); return sum(abs(e[i].sum()) for i in parca) / len(y)
def puan(m, k): p, y = P[k][m], Y[m]; return np.mean((p - y) ** 2), ece_g(p, y, 10)


for ad, m in (("ortak", ortak), ("ikili", ikili)):
    S = {}
    for kes, mm in (("tümü", m), ("2019-21", m & erken), ("2022-25", m & ~erken)):
        print(f"{ad} {kes}: n {mm.sum()}, pozitif {int(Y[mm].sum())}; Brier / ECE10")
        for k in MOD:
            S[(kes, k)] = puan(mm, k); print(f"   {k:8s} {S[(kes, k)][0]:.7f} / {S[(kes, k)][1]:.7f}")
    gec = [all(S[(kes, k)][i] < min(S[(kes, 'vix')][i], S[(kes, 'rv')][i]) for kes in ("2019-21", "2022-25") for i in (0, 1)) for k in ("term", "credit", "breadth", "neg")]
    print(f"   ölçüt (vade, kredi, genişlik, aday): {gec} → {sum(gec)}/4")
print("vade kutu duyarlılığı (ECE; vade / VIX / RV; ortak günler: tümü, 2019-21, 2022-25):")
for tur, f in (("eşit genişlik", ece_g), ("eşit sayı", ece_q)):
    for B in ((5, 8, 10, 12, 15, 20, 25) if tur == "eşit genişlik" else (4, 5, 10, 20)):
        sat = []
        for mm in (ortak, ortak & erken, ortak & ~erken):
            v = [f(P[k][mm], Y[mm], B) for k in ("term", "vix", "rv")]; sat.append(f"{v[0]:.5f}/{v[1]:.5f}/{v[2]:.5f}{' ✓' if v[0] < min(v[1:]) else ''}")
        print(f"   {tur} {B:2d}: " + "  |  ".join(sat))
print("not: ✓ = vade ECE'si hem VIX hem RV'den düşük")
