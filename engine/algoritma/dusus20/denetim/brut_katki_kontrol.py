"""#21 risk21cg (#91) bağımsız tekrarı: savunmanın masrafsız (brüt) getirisi ve katkı ayrışımı.
Gölge hesap (ücretsiz, sürekli adet): savunma başlarken (yarım payın ilk günü t+1 kapanışı) hisse değerinin yarısı nakde geçer, nakit savunma
boyunca sabit kalır, savunma bitince (son yarım gün getirisinin kapanışı) nakdin tamamıyla yeniden alınır; arada pay kayar. Brüt fark = gölge
son değer − al-tut. Ayrışım (dönem sonu SPY doları): nakit C ile geçen her seans katkısı C·P_son·(1/P_gün − 1/P_önceki); artılar
"önlenen düşüş", eksiler "kaçırılan yükseliş". Eşleşen savunma = #89 ilk ihlal seansını (satıştan sonraki ilk seanstan geri alım kapanışına kadar)
kapsayan savunma (duyarlılık: her pozitif pencerenin kendi ilk ihlalini kapsayan savunma da yazılır; "diğer" = ihlalsiz değil, yalnız tanımdaki ihlali kapsamayan). Net: 500 $, 1,50 $ + %0,1, Decimal defter2; uygulama farkı = net fark − brüt fark.
Ölçüt (üçüncü taraf): vade (VIX/VIX3M) modelinin brüt farkı ≥ 15/20 başlangıçta artı, 2019-22 ve 2023-25. 2026 tanı.
Çalıştır: python3 -I brut_katki_kontrol.py yahoo.csv > ../sonuc/brut_katki.txt"""
import os, io, sys, runpy, contextlib
import numpy as np, pandas as pd

BURA = os.path.dirname(os.path.abspath(__file__))
sys.argv = sys.argv[:2]
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    M = runpy.run_path(os.path.join(BURA, "ilk_ihlal_pay_kontrol.py"), run_name="ihlal")
T, kural_agirlik, defter2 = M["T"], M["kural_agirlik"], M["Y"]["defter2"]
MOD = ["vix", "rv", "term", "credit", "breadth"]


def golge(F, yarim, ihl):
    """F: b fiyatları; yarim[m]: r[m]=F[m+2]/F[m+1]−1 getirisinde yarım pay. Döner: son, katkılar, eşleşen maske."""
    adet, nakit = 500 / F[1], 0.0; kat = np.zeros(len(F)); es = np.zeros(len(F), bool); m = 0; n = len(yarim)
    while m < n:
        if not yarim[m]: m += 1; continue
        e = m
        while e + 1 < n and yarim[e + 1]: e += 1
        sat, al = m + 1, e + 2                       # satış kapanışı, geri alım kapanışı (b konumları)
        C = 0.5 * adet * F[sat]; adet *= 0.5; nakit = C
        for d in range(sat + 1, al + 1): kat[d] = C * F[-1] * (1 / F[d] - 1 / F[d - 1])
        if any(sat < h <= al for h in ihl): es[sat + 1:al + 1] = True
        adet += nakit / F[al]; nakit = 0.0; m = e + 1
    son = adet * F[-1] + nakit
    assert abs(son - (500 * F[-1] / F[1] + kat.sum())) < 1e-8
    return son, kat, es


def ilk_ihlal(Ft, o, n, pencereler):
    """Ft: tam fiyat serisi; o: dönemin tam serideki ilk konumu; n: dönem uzunluğu; pencereler: dönem içi karar konumları.
    İhlal tam seride aranır (etiket de tam seriden: t+2…t+21, kapanış ≤ %95·P[t+1]); döner: (dönem içi ilk ihlal konumu ya da None, dönem dışı mı)."""
    js = [next((j for j in range(o + i + 2, min(o + i + 22, len(Ft))) if Ft[j] <= 0.95 * Ft[o + i + 1]), None) for i in pencereler]
    js = [j for j in js if j is not None]
    if not js: return None, False
    h = min(js) - o; return (h, False) if h < n else (None, True)


# sınır testi: dönem 0…23, pencereler 3 ve 22; ilk ihlaller 5 (içeride) ve 24 (dışarıda)
_F = np.full(30, 100.0); _F[5] = 94.0; _F[23] = 110.0; _F[24] = 100.0
assert ilk_ihlal(_F, 0, 24, [3]) == (5, False) and ilk_ihlal(_F, 0, 24, [22]) == (None, True) and ilk_ihlal(_F, 0, 24, [3, 22]) == (5, False)
FT = T.fiyat.to_numpy()

for a_, b_ in (("2019", "2022"), ("2023", "2025"), ("2026", "2026")):
    t = T.loc[a_:b_]; F = t.fiyat.to_numpy(); ok = (t.temiz & t.y.notna()).to_numpy(); K = []
    for i in np.flatnonzero(ok & (t.y.to_numpy() == 1)):
        (K[-1].append(i) if K and i - K[-1][-1] < 20 else K.append([i]))
    o = T.index.get_loc(t.index[0]); R1 = [ilk_ihlal(FT, o, len(F), g) for g in K]
    ihl = np.array([h for h, _ in R1 if h is not None])
    pz = np.flatnonzero(ok & (t.y.to_numpy() == 1)); R2 = [ilk_ihlal(FT, o, len(F), [i]) for i in pz]
    ihl2 = np.unique([h for h, _ in R2 if h is not None])   # her pozitif pencerenin kendi ilk ihlali
    assert all(h is not None or d for h, d in R1 + R2)      # pozitif etiketli her pencerenin ihlali vardır (içeride ya da dönem dışında)
    print(f"   ihlali dönem dışında kalan: küme {sum(d for _, d in R1)}, pencere {sum(d for _, d in R2)} (dönem içi katkıya girmez)")
    print(f"{a_}-{b_}: {len(K)} küme; pencere başına ayrı ilk ihlal günü {len(ihl2)}")
    R = {}
    for j in range(20):
        b = t.iloc[j:]; n = len(b) - 2; Fb = b.fiyat.to_numpy(); tut_net = float(defter2(Fb[1:], np.ones(n))[0][-1]); tut = 500 * Fb[-1] / Fb[1]
        for k in MOD:
            w = kural_agirlik((b.temiz & (b["p" + k] >= 0.2)).to_numpy()[:n])[0]
            son, kat, es = golge(Fb, w == 0.5, ihl - j); net = float(defter2(Fb[1:], w)[0][-1]) - tut_net
            es2 = golge(Fb, w == 0.5, ihl2 - j)[2]
            R.setdefault(k, []).append([kat[kat > 0].sum(), kat[kat < 0].sum(), kat[es].sum(), kat[~es].sum(), son - tut, net - (son - tut), net, kat[es2].sum(), kat[~es2].sum()])
    print("   medyanlar: önlenen düşüş / kaçırılan yükseliş / eşleşen savunma / diğer savunma / brüt fark / uygulama farkı / net fark / pencere tanımıyla eşleşen / pencere tanımıyla diğer ($); brüt ve net artı başlangıç")
    for k in MOD:
        v = np.array(R[k]); md = np.median(v, 0)
        print(f"   {k:8s} " + " / ".join(f"{x:+.3f}" for x in md) + f" | brüt {int((v[:, 4] > 1e-8).sum())}/20, net {int((v[:, 6] > 1e-8).sum())}/20 | pencere tanımıyla eşleşen {md[7]:+.3f} / diğer {md[8]:+.3f}")
print("ölçüt: vade brüt farkı ≥ 15/20 iki dönemde (yukarıdaki term satırları)")
