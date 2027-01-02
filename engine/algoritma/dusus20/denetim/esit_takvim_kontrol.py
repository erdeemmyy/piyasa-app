"""#21 risk21cf (#90) bağımsız tekrarı: vade (VIX/VIX3M) savunma takviminin zamanlaması, aynı savunma süresini taşıyan rastgele takvimlerden iyi mi?
Her başlangıçta gözlenen 20 seanslık yarım pay durumu (kural_agirlik, p_term ≥ 0,20 temiz gün) yıl yıl ele alınır: her yılda savunma
bloklarının uzunlukları ve sırası, yılın ilk/son gününün durumu korunur; tam risk boşlukları rastgele pozitif bileşimle (eşit olasılıklı)
yeniden dağıtılır. Kendi üretecimiz ve tohumumuz (numpy PCG64, 2027) → sayılar üçüncü tarafınkiyle birebir değil, dağılım olarak karşılaştırılır.
Ölçü: #89 kümelerinin ilk %5 ihlal kapanışından önce gerçekleşen pay < %60 olan küme sayısı; sıra = gözlenenden KESİN az koruyan takvim yüzdesi.
Ölçüt (üçüncü taraf): sıra > %95, ≥ 15/20 başlangıçta, iki dönemde. Pay kayan noktalı kendi defterimizle (Decimal defter_pay ile örnek takvimlerde
karşılaştırılır, en büyük fark yazdırılır, sınır 1e-4; fark kuruş ve 6 hane adet yuvarlamasından); net son değer Decimal defter2.
Çalıştır: python3 -I esit_takvim_kontrol.py yahoo.csv > ../sonuc/esit_takvim.txt"""
import os, io, sys, runpy, contextlib
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ihlal_ortak import kumeler, donem_ihlalleri, gecerli_ix

BURA = os.path.dirname(os.path.abspath(__file__))
sys.argv = sys.argv[:2]
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    M = runpy.run_path(os.path.join(BURA, "ilk_ihlal_pay_kontrol.py"), run_name="ihlal")
T, kural_agirlik, DP, defter2 = M["T"], M["kural_agirlik"], M["DP"], M["Y"]["defter2"]
N_ALT = 999; rng = np.random.default_rng(2027)


def pay_float(F, w, sabit=1.5, oran=0.001):
    """defter_pay'in kayan noktalı eşi (yuvarlamasız): hedef değişince nakit/adet hedefe çekilir, pay = q·f/nav."""
    nakit, q, eski, pay = 500.0, 0.0, None, np.empty(len(F) - 1)
    for i in range(len(F) - 1):
        f, h = F[i], w[i]
        if h != eski:
            fk = h * (nakit + q * f - sabit) - q * f; sg = 1 if fk > 0 else -1
            adet = abs(fk) / (f * (1 + sg * oran * h)) * sg; br = abs(adet) * f
            nakit -= sg * br + sabit + oran * br; q += adet; eski = h
        pay[i] = q * f / (nakit + q * f)
    return pay


def yeniden(s, yil):
    u = np.zeros_like(s)
    for y in np.unique(yil):
        yer = np.flatnonzero(yil == y); v = s[yer]
        bl = [len(x) for x in "".join("1" if e else "0" for e in v).split("0") if x]
        bosluk = len(bl) + 1 - int(v[0]) - int(v[-1]); tam = len(v) - int(v.sum())
        if bosluk <= 1: u[yer] = v; continue
        kes = np.sort(rng.choice(np.arange(1, tam), bosluk - 1, replace=False)); parca = np.diff(np.r_[0, kes, tam])
        if v[0]: parca = np.r_[0, parca]
        if v[-1]: parca = np.r_[parca, 0]
        k, yeni = 0, []
        for i, b in enumerate(bl): yeni += [False] * parca[i] + [True] * b
        yeni += [False] * parca[len(bl)]; assert len(yeni) == len(v); u[yer] = yeni
    return u


FARK = []; SINIR = 1e-4   # float/Decimal pay farkı sınırı (eşik 0,60; kuruş ve 6 hane adet yuvarlaması)
for a_, b_ in (("2019", "2022"), ("2023", "2025"), ("2026", "2026")):
    t = T.loc[a_:b_]; F = t.fiyat.to_numpy(); ok = (t.temiz & t.y.notna()).to_numpy()
    K = kumeler(np.flatnonzero(ok & (t.y.to_numpy() == 1)))
    ihl, ic, dis = donem_ihlalleri(T.fiyat.to_numpy(), T.index.get_loc(t.index[0]), len(t), K); K = [K[k] for k in ic]
    S, NS = [], []; YET = 0
    for j in range(20):
        b = t.iloc[j:]; n = len(b) - 2; Fb = b.fiyat.to_numpy(); yil = b.index[1:n + 1].year.to_numpy()
        s = kural_agirlik((b.temiz & (b.pterm >= 0.2)).to_numpy()[:n])[0] == 0.5; ix, gec = gecerli_ix(ihl, j); ix = ix[gec]
        if len(ix) == 0: S.append([s.sum(), 0, np.nan, np.nan, np.nan, 0]); YET += 1; continue   # ihlalden önce pozisyon yok → yetersiz
        p0 = pay_float(Fb[1:], 1 - 0.5 * s); pd0 = DP(Fb[1:], 1 - 0.5 * s)[1]; FARK.append((np.abs(p0 - pd0).max(), a_, j, "gözlenen"))
        gozlenen = int((pd0[ix] < 0.6).sum()); alt = []
        for r in range(N_ALT):
            u = yeniden(s, yil); assert u.sum() == s.sum()
            pu = pay_float(Fb[1:], 1 - 0.5 * u)
            if r < 3: FARK.append((np.abs(pu - DP(Fb[1:], 1 - 0.5 * u)[1]).max(), a_, j, f"r={r}"))
            alt.append(int((pu[ix] < 0.6).sum()))
        alt = np.array(alt); S.append([s.sum(), gozlenen, alt.mean(), np.median(alt), (alt < gozlenen).mean() * 100, (alt == gozlenen).sum()])
        NS.append([float(defter2(Fb[1:], 1 - 0.5 * s)[0][-1]), float(defter2(Fb[1:], np.ones(n))[0][-1])])
    S = np.array(S, float)
    son, tut = np.median(NS, 0); print(f"{a_}-{b_}: {len(K)} küme (ihlali dönem dışında {dis}); vade net son medyanı {son:.3f} $ (al-tut {tut:.3f})")
    print(f"   savunma günü medyan {np.nanmedian(S[:, 0]):.0f}; korunan küme gözlenen {np.nanmedian(S[:, 1]):.0f}, rastgele takvim ortalaması medyanı {np.nanmedian(S[:, 2]):.3f}")
    print(f"   geride bırakılan takvim yüzdesi medyan {np.nanmedian(S[:, 4]):.2f} (en az {np.nanmin(S[:, 4]):.2f}, en çok {np.nanmax(S[:, 4]):.2f}); eşitlik medyanı {np.nanmedian(S[:, 5]):.0f}/{N_ALT}")
    print(f"   %95'i geçen başlangıç {int((S[:, 4] > 95).sum())}/20" + (f"; değerlendirilecek kümesi olmayan başlangıç {YET} (yetersiz veri)" if YET or len(K) == 0 else ""))
en = max(FARK); print(f"float/Decimal pay farkı: {len(FARK)} yolda (her başlangıçta gözlenen + ilk 3 rastgele) en büyük {en[0]:.6e} ({en[1]}, j={en[2]}, {en[3]}); {sum(f[0] > 7e-6 for f in FARK)} yolda > 7e-6; sınır {SINIR:g}")
assert en[0] < SINIR
