"""ihlal_ortak sınır testleri: python3 -I test_ihlal_sinir.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from ihlal_ortak import ilk_ihlal, donem_ihlalleri, kumeler

# üçüncü taraf örneği: dönem 50 kapanış 100, sonra 24 kapanış 94 → ilk ihlal 50. konumda, dönem dışı
F = np.r_[np.full(50, 100.0), np.full(24, 94.0)]
for i in (29, 40, 48):
    assert ilk_ihlal(F, 0, 50, [i]) == (None, True), i
h, ic, dis = donem_ihlalleri(F, 0, 50, kumeler([40, 45, 48]))
assert len(h) == 0 and ic == [] and dis == 1
# aynı seri, dönem 60 uzunlukta → ihlal içeride
assert ilk_ihlal(F, 0, 60, [40]) == (50, False)
# kaydırılmış dönem (o > 0): konumlar dönem içi
assert ilk_ihlal(F, 10, 40, [30]) == (None, True) and ilk_ihlal(F, 10, 45, [30]) == (40, False)
# karışık küme: biri içeride (5), biri dışarıda (24), dönem 0…23
G = np.full(30, 100.0); G[5] = 94.0; G[23] = 110.0; G[24] = 100.0
assert ilk_ihlal(G, 0, 24, [3]) == (5, False) and ilk_ihlal(G, 0, 24, [22]) == (None, True) and ilk_ihlal(G, 0, 24, [3, 22]) == (5, False)
h, ic, dis = donem_ihlalleri(G, 0, 24, [[3], [22]]); assert h.tolist() == [5] and ic == [0] and dis == 1
# seri sonu: pencere serinin sonunu aşıyor, ihlal yok → (None, False), hata yok
assert ilk_ihlal(np.full(10, 100.0), 0, 10, [8]) == (None, False)
assert kumeler([1, 5, 30, 49, 80]) == [[1, 5], [30, 49], [80]]
# giriş noktaları: ihlali kendi başına arayan eski kalıp kalmadı, hepsi ihlal_ortak'ı kullanıyor
BURA = os.path.dirname(os.path.abspath(__file__))
for f in ("ilk_ihlal_pay_kontrol.py", "esit_takvim_kontrol.py", "brut_katki_kontrol.py", "sektor_genislik_kontrol.py"):
    kod = open(os.path.join(BURA, f)).read()
    assert "from ihlal_ortak import" in kod and "next(j for j in range" not in kod and "min(j for i in g" not in kod, f
print("test_ihlal_sinir: 14 denetim geçti")
