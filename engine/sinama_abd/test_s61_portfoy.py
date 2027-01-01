"""s61 portfoy() birim sınaması (1 Oca 2027, ChatGPT #33 yorum 8269961946 örneği): sabit fiyat, 504 seans, tek %10 pozisyon,
son gün satış, gidiş-dönüş maliyet %0,4. Beklenen: toplam −%0,03992 (10.000 × (1 − 0,998/1,002)), yıllık −%0,01996, düşüş −%0,03992."""
import os, sys
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s61_uzun_taban as V


def test_sabit_fiyat_tek_pozisyon():
    gun = pd.bdate_range('2000-01-03', periods=504); e = 100.0; kol = '12a_sure'
    E = pd.DataFrame([dict(t='X', giris=gun[0], e=e, r={kol: (-V.MAL, str(gun[-1].date()))})])
    yillik, dusus, pay, arti, top, yil_ham, dd_ham = V.portfoy(E, kol, {'X': {g: e for g in gun}}, gun)
    toplam = 1 - 0.998 / 1.002                       # 10.000 $'lık pozisyonun 100.000'e oranı: 0,1 × bu
    beklenen_dd = -100 * 0.1 * toplam                # −0,03992 %
    beklenen_yil = 100 * ((1 - 0.1 * toplam) ** (252 / 504) - 1)
    assert abs(dd_ham - beklenen_dd) < 1e-6, (dd_ham, beklenen_dd)
    assert abs(yil_ham - beklenen_yil) < 1e-6, (yil_ham, beklenen_yil)
    assert abs(beklenen_yil - (-0.01996)) < 1e-4 and abs(beklenen_dd - (-0.03992)) < 1e-4
    assert top == 11 and arti == 0                  # 505 nokta, 45'te bir 12 nokta: 11 dönem (ilki alım maliyetiyle eksi), hiçbiri artı değil


if __name__ == '__main__':
    test_sabit_fiyat_tek_pozisyon(); print('test_s61_portfoy: geçti')
