"""#89-#92 tekrarlarının ortak ilk %5 ihlal araçları (veri bağımsız; birim testi test_ihlal_sinir.py).
İhlal: karar t için t+2…t+21 kapanışlarından ilki ≤ 0,95·P[t+1]. Arama tam fiyat serisinde yapılır (etiket de tam seriden gelir);
dönemin dışına düşen ihlal 'dönem dışı' sayılır, dönem içi ölçümlere girmez."""
import numpy as np


def kumeler(konum):
    """pozitif konumları zincirle: ardışık iki pozitifin farkı < 20 ise aynı küme (etiket pencereleri örtüşür)."""
    K = []
    for i in konum:
        (K[-1].append(i) if K and i - K[-1][-1] < 20 else K.append([i]))
    return K


def ilk_ihlal(Ft, o, n, pencereler):
    """Ft: tam fiyat serisi; o: dönemin Ft'deki ilk konumu; n: dönem uzunluğu; pencereler: dönem içi karar konumları.
    Döner (h, dis): h dönem içi en erken ihlal konumu ya da None; dis = ihlal var ama dönem sonundan sonra."""
    js = [next((j for j in range(o + i + 2, min(o + i + 22, len(Ft))) if Ft[j] <= 0.95 * Ft[o + i + 1]), None) for i in pencereler]
    js = [j for j in js if j is not None]
    if not js: return None, False
    h = min(js) - o
    return (h, False) if h < n else (None, True)


def donem_ihlalleri(Ft, o, n, K):
    """her küme için ilk ihlal; döner (dönem içi ihlal konumları, dönem içi ihlali olan küme indeksleri, dönem dışı küme sayısı)."""
    R = [ilk_ihlal(Ft, o, n, g) for g in K]
    ic = [k for k, (h, _) in enumerate(R) if h is not None]
    return np.array([R[k][0] for k in ic], int), ic, sum(d for _, d in R)


def gecerli_ix(ihl, j):
    """başlangıç j için ihlalden önceki kapanışın pay dizisindeki konumu (ihl − j − 2); başlangıç ihlalden sonra ya da ihlalden bir gün
    önce açılıyorsa pozisyon alınamamıştır → o küme bu başlangıçta değerlendirilmez (negatif konum kullanılmaz)."""
    ix = np.asarray(ihl, int) - j - 2
    return ix, ix >= 0


def donem_kapsama(t, FT, o, MOD, agirlik, pay_fn, esik=0.6, bas=20):
    """#89 ölçümü: t dönem çerçevesi (fiyat, temiz, y, p<model>); FT tam fiyat, o dönemin FT'deki konumu. agirlik = kural_agirlik,
    pay_fn(F, w) → (nav, pay). Döner sözlük: kümeler, ihlaller, dönem dışı, her başlangıçta değerlendirilen küme n, korunan sayıları c,
    başlangıç başına ölçüt ve karar ('GEÇTİ' / 'GEÇMEDİ' / 'YETERSİZ VERİ': hiç başlangıçta değerlendirilecek küme yoksa)."""
    ok = (t.temiz & t.y.notna()).to_numpy()
    K = kumeler(np.flatnonzero(ok & (t.y.to_numpy() == 1)))
    ihl, ic, dis = donem_ihlalleri(FT, o, len(t), K); K = [K[k] for k in ic]
    n = np.zeros(bas, int); c = {k: np.zeros(bas, int) for k in MOD}; ilk = {}
    for j in range(bas):
        b = t.iloc[j:]; m = len(b) - 2; Fb = b.fiyat.to_numpy(); ix, gec = gecerli_ix(ihl, j); n[j] = gec.sum()
        for k in MOD:
            w = agirlik((b.temiz & (b["p" + k] >= 0.2)).to_numpy()[:m])[0]
            pay = np.asarray(pay_fn(Fb[1:], w)[1]); kor = pay[ix[gec]] < esik; c[k][j] = kor.sum()
            if j == 0:
                ilk[k] = [None] * len(ix)
                for yer, v in zip(np.flatnonzero(gec), kor): ilk[k][yer] = int(v)
            if j == 0 and k == "rv": ilk["rv_pay"] = [float(pay[x]) if g else None for x, g in zip(ix, gec)]
    olc = (n > 0) & (c["rv"] >= c["vix"]) & (2 * c["rv"] >= n) if "rv" in MOD and "vix" in MOD else None
    karar = "YETERSİZ VERİ" if (n == 0).all() else ("GEÇTİ" if olc is not None and olc.sum() >= 15 else "GEÇMEDİ")
    return dict(K=K, ihl=ihl, dis=dis, n=n, c=c, ilk=ilk, olc=olc, karar=karar)


def birincil(kararlar):
    """iki ana dönemin ikisi de GEÇTİ ise GEÇTİ; birinde yetersiz veri varsa YETERSİZ VERİ; yoksa GEÇMEDİ."""
    if all(k == "GEÇTİ" for k in kararlar): return "GEÇTİ"
    return "YETERSİZ VERİ" if any(k == "YETERSİZ VERİ" for k in kararlar) else "GEÇMEDİ"
