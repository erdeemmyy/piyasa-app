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
