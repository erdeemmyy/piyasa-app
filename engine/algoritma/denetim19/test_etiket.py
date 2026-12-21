"""dt_poz.etiket sınaması (issue #19 madde 4). Çalıştır: python algoritma/denetim19/test_etiket.py  (pytest ile de çalışır)."""
import os, sys, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import dt_poz

P = dt_poz.PAR["piyasa"]; H = dt_poz.PAR["hisse"]
AZALTMA = ("tepe_azalt", "tepe_dusus", "bekle"); DIP = ("dip_al", "dip_bekle", "donus")


def adim(d, i, c, mu, mk, t, dp, par=P):
    return dt_poz.adim(d, i, c, mu, mk, t, dp, par["a"], par["b"], par["c"], par["K"])


def test_denetci_vakasi():
    r = adim({}, 0, 90.0, 100.0, 95.0, True, True)
    assert (r["w"], r["kod"], r["azalt60"], r["artti"]) == (0.6, "dip_al", False, False)   # ağırlık ve kod aynı kalır
    assert r["etiket"] == "tepe_dusus"                                                     # artık 'Tam pozisyon' değil


def test_uyari_surerken_dip():
    d = {}; adim(d, 0, 90.0, 100.0, 95.0, True, False)        # tepe uyarısı, düşüş teyidi → 0.2
    r = adim(d, 1, 90.0, 100.0, 95.0, False, True)            # uyarı sürüyor, dip → 0.6 (arttı)
    assert r["w"] == 0.6 and r["artti"] and r["etiket"] == "dip_al"
    r = adim(d, 2, 90.0, 100.0, 95.0, False, True)            # yine dip: önce 0.2'ye iner, sonra 0.6 → net aynı
    assert r["w"] == 0.6 and not r["artti"] and r["kod"] == "dip_al" and r["etiket"] == "tepe_dusus"   # eski ekran: 'Uyarı sona erdi'


def test_uyari_bitince_bekle_ve_tam():
    d = {}; adim(d, 0, 90.0, 100.0, 95.0, True, False)
    for i in range(1, 12): r = adim(d, i, 90.0, 100.0, 95.0, False, False)
    assert r["w"] == 0.2 and r["etiket"] == "bekle"
    r = adim(d, 12, 105.0, 100.0, 95.0, False, False)         # 50 gün üstü → tam
    assert r["w"] == 1.0 and r["etiket"] == "tam"


def _rastgele(par, tohum, n=3000):
    rnd = random.Random(tohum); d = {}; c = 100.0; once = 1.0
    for i in range(n):
        c *= 1 + rnd.gauss(0, 0.02); mu = c * (1 + rnd.gauss(0, 0.04)); mk = c * (1 + rnd.gauss(0, 0.02))
        r = adim(d, i, c, mu, mk, rnd.random() < 0.05, rnd.random() < 0.08, par)
        yield r, once; once = r["w"]


def test_degismezler():
    vaka = 0
    for par in (P, H):
        for tohum in range(20):
            for r, once in _rastgele(par, tohum):
                w, e = r["w"], r["etiket"]
                if w < 1: assert e not in ("tam", "dip_bekle", "donus"), r
                else: assert e not in AZALTMA, r
                if e == "dip_al" and w < 1: assert w > once
                vaka += (r["kod"] == "dip_al" and w < 1 and not r["azalt60"])
    assert vaka > 0   # denetçinin vakası rastgele seride gerçekten oluşuyor ve hepsi yukarıdaki koşullardan geçti


def test_agirlik_degismedi():
    """etiket eklenmeden önceki adim'in ağırlık/kod çıktısı: elle hesaplanmış sabit dizi."""
    d = {}; seri = [(90, 100, 95, True, False), (90, 100, 95, False, True), (96, 100, 95, False, False), (101, 100, 95, False, False)]
    W = [adim(d, i, *s)["w"] for i, s in enumerate(seri)]
    assert W == [0.2, 0.6, 1.0, 1.0]   # 2. gün: 20g üstü ve dipten %3+ → dönüş teyidi


if __name__ == "__main__":
    for k, f in list(globals().items()):
        if k.startswith("test_"): f(); print("geçti:", k)
