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
    assert ("from ihlal_ortak import" in kod or "from takvim_ortak import" in kod) and "next(j for j in range" not in kod and "min(j for i in g" not in kod, f
print("test_ihlal_sinir: 14 denetim geçti")

# giriş testleri (donem_kapsama, ilk_ihlal_pay_kontrol'ün ölçüm çekirdeği); ağırlık gerçek kural, pay = hedef ağırlık (saplama)
import pandas as pd
from ilk_alarm_kural import kural_agirlik
from ihlal_ortak import donem_kapsama, birincil, gecerli_ix
pay_sap = lambda F, w: (None, np.asarray(w, float))


def cerceve(F, poz, alarm):
    t = pd.DataFrame({"fiyat": F, "temiz": True, "y": 0.0, "pvix": 0.0, "prv": 0.0}, index=pd.bdate_range("2030-01-01", periods=len(F)))
    t.iloc[poz, t.columns.get_loc("y")] = 1.0; t.iloc[alarm, t.columns.get_loc("prv")] = 0.5; t.iloc[alarm, t.columns.get_loc("pvix")] = 0.5
    return t


# 1) ilk 50 kapanış 100, sonraki iki 50'lik dönem 94: tek küme dönem dışı → 0 küme → YETERSİZ VERİ (eskiden 20/20 GEÇTİ)
F = np.r_[np.full(50, 100.0), np.full(100, 94.0)]; T_ = cerceve(F, [35, 40], [])
K = []
for bas, son in ((0, 50), (50, 100)):
    D = donem_kapsama(T_.iloc[bas:son], F, bas, ["vix", "rv"], kural_agirlik, pay_sap); K.append(D["karar"])
assert K[0] == "YETERSİZ VERİ" and (K[0] != "GEÇTİ") and birincil(K) != "GEÇTİ", K
# 2) ilk dönemde 5. konum 94: ihlal 5, başlangıç j ≥ 4 ihlalden önce pozisyon alamaz → hata yok, o başlangıçlar değerlendirilmez
G = np.full(60, 100.0); G[5] = 94.0; T2 = cerceve(G, [1, 2], [0])
D = donem_kapsama(T2, G, 0, ["vix", "rv"], kural_agirlik, pay_sap)
assert D["ihl"].tolist() == [5] and D["n"][:4].tolist() == [1, 1, 1, 1] and (D["n"][4:] == 0).all() and not D["olc"][4:].any()
ix, gec = gecerli_ix([5, 30], 4); assert ix.tolist() == [-1, 24] and gec.tolist() == [False, True]
print("giriş testleri: 2 senaryo geçti")

# 3) esit_takvim giriş testi (takvim_ortak.donem_takvim): 50×100, sonra 2×50×94 → üç dönemde de YETERSİZ VERİ, net yine 20 başlangıçta, FARK boş
from takvim_ortak import donem_takvim, fark_ozet
F3 = np.r_[np.full(50, 100.0), np.full(100, 94.0)]; T3 = cerceve(F3, [35, 40], []); T3["pterm"] = 0.0
defter_sap = lambda F, w: (np.array([500.0 * F[-1] / F[0]]), 0, 0.0)
FK, say = [], []
for bas_, son_ in ((0, 50), (50, 100), (100, 150)):
    L, karar, _ = donem_takvim(T3.iloc[bas_:son_], F3, bas_, kural_agirlik, pay_sap, defter_sap,
                            np.random.default_rng(0), 5, FK)
    assert karar == "YETERSİZ VERİ" and "vade net son medyanı" in L[0], (karar, L)
satir, ok_ = fark_ozet(FK, 1e-4); assert FK == [] and ok_ and "yetersiz veri" in satir
print("giriş testleri: 3 senaryo geçti")

# 4) kısmen ölçülebilen dönem: 50 kapanış 100, 5. konum 94, vade alarmı 3. konumda, tohum 2027 → yalnız j=0-3 ölçülür;
#    olay istatistikleri yalnız bu başlangıçlardan (atlananlar 0 olarak girmez), net ve 15/20 paydası tüm başlangıçlar
F4 = np.full(50, 100.0); F4[5] = 94.0; T4 = cerceve(F4, [1, 2, 3], []); T4["pterm"] = 0.0; T4.iloc[3, T4.columns.get_loc("pterm")] = 0.5
L, karar, S4 = donem_takvim(T4, F4, 0, kural_agirlik, pay_sap, defter_sap, np.random.default_rng(2027), 999, [])
assert np.isnan(S4[4:, 1:]).all() and not np.isnan(S4[:4, [1, 5]]).any() and not np.isnan(S4[:, 0]).any()
assert f"gözlenen {np.median(S4[:4, 1]):.0f}," in L[1] and f"eşitlik medyanı {np.median(S4[:4, 5]):.0f}/999" in L[2] and "/20" in L[3] and karar == "GEÇMEDİ", L
print("giriş testleri: 4 senaryo geçti;", "örnek:", L[1].split(";")[1].strip(), "|", L[2].split(";")[1].strip())
