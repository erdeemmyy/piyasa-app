"""#21 risk21ax bağımsız tekrarı: ilk alarm bloğunun ortasındaki ara emir (a → 1 − a, karar günü t+10) geçmişe göre öğrenilerek verilsin mi.
Örnek tablosu (bütün seri, 2013'ten): her ilk alarm t için 23 fiyatlık parça p[t … t+22], 500 $, 1,50 $ + %0,1:
  evet = sıralı ağırlık, t+10'da zorunlu dengeleme, t+20'de tam pay, t+22'de satış; hayır = ikinci yarı da a (ara emir yok).
  kazanç = kuruş((evet − hayır) × 100) (banker yuvarlaması); etiket ancak t+22 kapanışında bilinir.
Karar (m = t+10): yön = işaret(W[m] − W[t]); örnekler = etiket günü < m ve aynı yöndeki kazançlar; tut ⇔ örnek var ve toplam > 0.
Tutulmayan blokta W[m:m+10] = a ve m'de dengeleme yok. "Hep atla" = her blokta aynısı. Hesaplar yillik_hesap_kontrol ile aynı (200, örtüşen).
Sızıntı denetimi: kararlar yalnız m'den önceki fiyatlarla (p[:m]) ve m'den sonrası bozulmuş fiyatlarla yeniden kurulur, aynı çıkmalı.
Ölçüt (üçüncü taraf): 2020 hariç 9 yılın ≥6'sında yıl içi medyan: kapılı son > sıralı VE > al-tut VE DD ≥ sıralı DD (aynı yıl üçü birden).
Çalıştır: python3 -I ara_emir_kontrol.py yahoo.csv > ../sonuc/ara_emir.txt"""
import os, io, sys, runpy, contextlib
import numpy as np

BURA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURA)

with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    M = runpy.run_path(os.path.join(BURA, "yillik_hesap_kontrol.py"), run_name="yillik")
    Y = runpy.run_path(os.path.join(BURA, "yavas_kural_kontrol.py"), run_name="yavas")
defter, olc, W, DG, WS, ILK, pencere, tarih, veri, L, B = (M[k] for k in ("defter", "olc", "W", "DG", "WS", "ILK", "pencere", "tarih", "veri", "L", "B"))
h500 = Y["hesap500_genel"]; N = len(tarih)


def ornekler(p):
    """(etiket günü, yön, kazanç kuruş) — p tam ya da kesilmiş fiyat dizisi."""
    out = []
    for t in ILK:
        if t + 22 >= len(p):
            continue
        x = p[t:t + 23]; u = W[t:t + 21].copy(); u[20] = 1.0
        reb = np.zeros(22, bool); reb[10] = True
        evet = defter(x[1:], u, reb)[0][-1]
        u2 = u.copy(); u2[10:20] = u[0]
        hayir = defter(x[1:], u2, np.zeros(22, bool))[0][-1]
        out.append((t + 22, int(np.sign(W[t + 10] - W[t])), int(round(100 * (evet - hayir)))))
    return out


def kararlar(p):
    tablo = ornekler(p); out = []
    for t in ILK:
        m = t + 10
        if m >= N - 1:
            break
        yon = int(np.sign(W[m] - W[t])); ok = [g for e, y, g in tablo if e < m and y == yon]
        out.append((m, yon, len(ok), bool(ok) and sum(ok) > 0))
    return out


def uygula(karar, hepsi=False):
    w, dg = W.copy(), DG.copy()
    for m, _, _, tut in karar:
        if hepsi or not tut:
            w[m:m + 10] = W[m - 10]; dg[m] = False
    return w, dg


for fon in ("RSP", "IWM"):
    p = veri[fon].loc[tarih].to_numpy()
    assert np.isfinite(p).all() and (p > 0).all()
    K = kararlar(p); sz = 0
    for j, (m, yon, n, tut) in enumerate(K):
        k1 = [k for k in kararlar(p[:m]) if k[0] == m]                       # yalnız m'den önceki fiyatlar
        q = p.copy(); q[m:] *= 2.0; q[m:] += np.arange(N - m) * 0.37           # m ve sonrası bozuk
        k2 = [k for k in kararlar(q) if k[0] == m]
        sz += k1 == [K[j]] and k2 == [K[j]]
    print(f"\n#### {fon}: sızıntı denetimi {sz}/{len(K)} karar aynı (p[:m] ile ve m sonrası bozuk fiyatla)")
    print("2016-25 kararları (tarih, yön, örnek, tut): " + "; ".join(f"{tarih[m]:%Y-%m-%d} {'+' if y > 0 else '−'} {n} {'TUT' if t else 'atla'}"
                                                                  for m, y, n, t in K if tarih[m].year >= 2016))
    tut16 = [t for m, _, _, t in K if tarih[m].year >= 2016]
    print(f"ara emri tutulan: {sum(tut16)}/{len(tut16)}; örnek sayısı {min(n for m, _, n, _ in K if tarih[m].year >= 2016)}–{max(n for m, _, n, _ in K if tarih[m].year >= 2016)}")
    WG, DGG = uygula(K); WA, DGA = uygula(K, True)
    kural = {"al-tut": None, "sabit": None, "sıralı": (W, DG), "hep atla": (WA, DGA), "kapılı": (WG, DGG)}
    S = {k: [] for k in kural}; esle = 0
    for y, i in pencere:
        fiyat = veri[fon].dropna().loc[tarih[i:i + L + 2]].to_numpy()[1:]; hic = np.zeros(L + 1, bool)
        for k, v in kural.items():
            ww, d_ = (np.ones(L), hic) if k == "al-tut" else (WS[i:i + L], hic) if k == "sabit" else (v[0][i:i + L], np.r_[v[1][i:i + L], False])
            nav, ag, em, uc = defter(fiyat, ww, d_); nk, ne = h500(fiyat, ww, d_); esle += abs(float(nk) - nav[-1]) < 1e-9 and ne == em
            o = olc(B.iloc[i:i + L + 2], nav, ag); S[k].append([o["son"], o["dd"], em, uc])
    A = {k: np.array(x) for k, x in S.items()}; yil = np.array([y for y, _ in pencere]); dis = yil != 2020
    print(f"hesap500_genel ile aynı {esle}/1000")
    for k, a in A.items():
        print(f"{k:9s} 2020 hariç medyan son {np.median(a[dis, 0]):.3f} DD {np.median(a[dis, 1]):.4f} emir {np.median(a[dis, 2]):.0f} ücret {np.median(a[dis, 3]):.3f} | 2020 medyan son {np.median(a[~dis, 0]):.3f}")
    g, r, h, s_ = A["kapılı"], A["sıralı"], A["al-tut"], A["hep atla"]
    d = np.c_[g[:, 0] - r[:, 0], g[:, 0] - h[:, 0], g[:, 1] - r[:, 1], g[:, 0] - s_[:, 0], r[:, 3] - g[:, 3]]
    print("yıl  medyan kapılı−sıralı $ / kapılı−al-tut $ / DD farkı (puan, + = sığ) / kapılı−hep atla $ / ücret tasarrufu $")
    ym = np.array([np.median(d[yil == y], 0) for y in range(2016, 2026)])
    for y, v_ in zip(range(2016, 2026), ym):
        print(f"{y}  " + " / ".join(f"{x:+9.3f}" for x in v_))
    v_ = ym[np.arange(2016, 2026) != 2020]
    a1, a2, a3 = v_[:, 0] > 1e-9, v_[:, 1] > 1e-9, v_[:, 2] >= -1e-12
    print(f"2020 hariç: sıralıyı geçen {a1.sum()}/9, al-tutu geçen {a2.sum()}/9, DD sıralıdan derin değil {a3.sum()}/9, ortak {(a1 & a2 & a3).sum()}/9 (eşik 6/9)")
    print(f"2020 hariç medyan ücret: sıralı {np.median(r[dis, 3]):.3f} → kapılı {np.median(g[dis, 3]):.3f} $ (fark {np.median(r[dis, 3]) - np.median(g[dis, 3]):.3f})")

# 2020 ayrıştırması: 2020 hesaplarında yalnız 2020-03-06 (satış) / yalnız 2020-06-25 (alım) / ikisi atlanınca sıralıya göre eşli medyan.
# Ayrı medyanlar toplanamaz (medyan doğrusal değil, iki karar aynı hesapta etkileşir).
print("\n#### 2020 ayrıştırması (2020'deki 20 hesap, kapılı − sıralı eşli medyan $; DD farkı puan)")
G20 = [m for m in (np.flatnonzero(tarih == np.datetime64(d))[0] for d in ("2020-03-06", "2020-06-25"))]
for fon in ("RSP", "IWM"):
    s = veri[fon].dropna(); satir = []
    for ad, sec in (("yalnız 6 Mart satışı", G20[:1]), ("yalnız 25 Haziran alımı", G20[1:]), ("ikisi", G20)):
        w, dg = W.copy(), DG.copy()
        for m in sec:
            w[m:m + 10] = W[m - 10]; dg[m] = False
        fs, fd = [], []
        for y, i in pencere:
            if y != 2020:
                continue
            fiyat = s.loc[tarih[i:i + L + 2]].to_numpy()[1:]
            a = defter(fiyat, w[i:i + L], np.r_[dg[i:i + L], False]); b = defter(fiyat, W[i:i + L], np.r_[DG[i:i + L], False])
            oa, ob = olc(B.iloc[i:i + L + 2], a[0], a[1]), olc(B.iloc[i:i + L + 2], b[0], b[1])
            fs.append(oa["son"] - ob["son"]); fd.append(oa["dd"] - ob["dd"])
        satir.append(f"{ad} {np.median(fs):+.3f} $ (DD {np.median(fd):+.3f})")
    print(f"{fon}: " + "; ".join(satir))
    pf = veri[fon].loc[tarih].to_numpy(); m0 = G20[0]; tab = ornekler(pf)
    ok = [g for e, y, g in tab if e < m0 and y == int(np.sign(W[m0] - W[m0 - 10]))]; kendi = [g for e, y, g in tab if e == m0 + 12]
    print(f"{fon} 2020-03-06 kararı: geçmiş aynı yönlü örnek {len(ok)} ({' / '.join(f'{g / 100:+.2f}' for g in ok)}) toplam {sum(ok) / 100:+.2f} $; bloğun kendi sonucu {kendi[0] / 100:+.2f} $")
