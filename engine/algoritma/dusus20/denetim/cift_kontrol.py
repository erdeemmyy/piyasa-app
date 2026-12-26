"""#21 denetimi · üçüncü taraf risk21i (yıl içi eşlenmiş çift uyumu) bağımsız tekrarı ve takvim duyarlılığı.
python3 -I cift_kontrol.py yahoo.csv
Tahminler dagilim_kontrol.py ile (ayrı kod, 2013-25 aynen). Değerlendirme 2016-25.
Çift: bir olay günü (y=1) ile bir olaysız gün (y=0), aynı blokta, aralarında ≥ ARALIK seans (20 → hedef pencereleri örtüşmez).
Uyum = P(p_olay > p_olaysız) + ½·P(eşit). Çiftler tek tek döngüyle sayılır (risk21i'nin matris yolundan bağımsız).
Olay başlangıcı = tam 2013-25 seride 0→1 geçişi, sonra 2016-25'e kesilir (denetim 8087477264; tek maske).
"""
import os, sys, runpy, contextlib, io
import numpy as np, pandas as pd
sys.argv = [sys.argv[0], sys.argv[1]]
with contextlib.redirect_stdout(io.StringIO()):
    G = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "dagilim_kontrol.py"))
TAM = G["P"]                                            # 2013-25 tam seri
_y = TAM.y.astype(int)
BAS_TAM = (_y == 1) & (_y.shift(1) == 0)                # 0→1 geçişi TAM seride (2016 başı ve yıl sınırları devam sayılmaz)
P = TAM.loc["2016":]
BAS = BAS_TAM.loc["2016":].to_numpy()
if len(P) != 2514:
    raise RuntimeError("gün sayısı")
pos_i = np.arange(len(P))


def uyum(blok, p, y, en_az=20, en_cok=None, yalniz_baslangic=False, bas=None):
    """Bloğa göre çift say. Dönüş: toplam isabet, çift sayısı, blok bazında (isabet, çift)."""
    yy = y.copy()
    if yalniz_baslangic:                      # olay kümesinin ilk günü (önceki gün olay değil) dışındaki olay günleri çıkarılır
        if bas is None:
            raise ValueError("başlangıç maskesi gerekli (tam seriden)")
        maske = (y == 0) | bas
    else:
        maske = np.ones(len(y), bool)
    sonuc = {}
    for b in np.unique(blok):
        idx = np.flatnonzero((blok == b) & maske)
        P1 = idx[yy[idx] == 1]; P0 = idx[yy[idx] == 0]
        isabet = 0.0; n = 0
        for i in P1:
            d = np.abs(P0 - i)
            sec = d >= en_az
            if en_cok is not None:
                sec &= d <= en_cok
            fark = p[i] - p[P0[sec]]
            isabet += (fark > 0).sum() + 0.5 * (fark == 0).sum(); n += sec.sum()
        sonuc[b] = (isabet, n)
    H = sum(v[0] for v in sonuc.values()); N = sum(v[1] for v in sonuc.values())
    return H, N, sonuc


y = P.y.to_numpy().astype(int)
yil = P.index.year.to_numpy()
ay = (P.index.year * 12 + P.index.month - 1).to_numpy()
for ad in ("vix", "rv"):
    p = P["p_" + ad].to_numpy()
    H, N, s = uyum(yil, p, y)
    yillik = {b: round(h / n, 3) for b, (h, n) in s.items() if n}
    esit = np.mean([h / n for h, n in s.values() if n])
    print(f"{ad}: yıl içi (≥20 seans) uyum {H / N:.4f}, çift {int(N)}; yıl ağırlıksız ortalama {esit:.3f}; yıllar {yillik}")
    kay = [uyum((ay - k) // 12, p, y)[:2] for k in range(12)]
    u = [h / n for h, n in kay]
    print(f"   sınır kaydırma (12 ay): en az {min(u):.4f} medyan {np.median(u):.4f} en çok {max(u):.4f}, >0,5: {sum(v > .5 for v in u)}/12")
    for lo, hi in ((20, 252), (20, 126), (60, 252), (20, 63)):
        H2, N2, _ = uyum(np.zeros(len(y)), p, y, lo, hi)
        print(f"   takvimsiz {lo}-{hi} seans: {H2 / N2:.4f} ({int(N2)} çift)")
    H3, N3, _ = uyum(yil, p, y, yalniz_baslangic=True, bas=BAS)
    print(f"   yalnız olay başlangıçları (yıl içi): {H3 / N3:.4f} ({int(N3)} çift)")
    H4, N4, _ = uyum(np.zeros(len(y)), p, y, 20, 252, yalniz_baslangic=True, bas=BAS)
    print(f"   yalnız olay başlangıçları (takvimsiz 20-252): {H4 / N4:.4f} ({int(N4)} çift)")
b = pd.Series(BAS, index=P.index)
print("olay günü / olay başlangıcı (tam seri maskesi), yıllara göre:", {int(k): (int(P.y[P.index.year == k].sum()), int(v.sum())) for k, v in b.groupby(P.index.year)}, "toplam başlangıç", int(b.sum()))
