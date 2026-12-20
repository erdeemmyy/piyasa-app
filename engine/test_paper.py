"""paper.py satış muhasebesi sınaması (denetim D02, 19 Ara 2026). Çalıştırma: python -m unittest test_paper (engine/ içinde)."""
import unittest
from decimal import Decimal

import paper


def kayit(**kw):
    k = dict(w='haftalik', t='XYZ', sinyal='2026-12-01', side='LONG', giris=100.0, stop=90.0, t1=120.0, t2=140.0,
             h1=False, R=None, cikis=None, cikis_t=None, durum='acik', son=100.0, son_t='2026-12-01', anlik=0.0)
    k.update(kw)
    return k


def hesap_ve_pozisyon(adet=100):
    """100 adet × 100 $ alınmış, giriş komisyonu %0,1 = 10 $ düşülmüş hesap."""
    H = paper.bos_hesap()
    H['nakit'] = str(paper.SERMAYE0 - Decimal(adet) * 100 - Decimal('10.00'))
    H['pozisyon'].append(dict(id='haftalik|XYZ|2026-12-01', t='XYZ', alim_t='2026-12-01', giris_t='2026-12-01', giris='100.0', stop='90.0',
                              t1=120.0, t2=140.0, adet=adet, kalan=adet, satislar=[], risk='1000.00', giris_maliyet='10.00',
                              deger=str(Decimal(adet) * 100), son='100.0', durum='acik'))
    return H


class SatisMuhasebesi(unittest.TestCase):
    def test_h1_yarisi_hemen_nakde_gecer(self):
        H = hesap_ve_pozisyon()
        n0 = Decimal(H['nakit'])
        paper.takip_guncelle(H, [kayit(h1=True, durum='h1', son=121.0)], '2026-12-03')
        p = H['pozisyon'][0]
        # 50 × 120 = 6000, komisyon 6,00 → nakit +5994,00
        self.assertEqual(Decimal(H['nakit']) - n0, Decimal('5994.00'))
        self.assertEqual(p['kalan'], 50)
        self.assertEqual(Decimal(p['deger']), Decimal('6050.00'))           # yalnız kalan 50 × 121
        self.assertEqual(len(p['satislar']), 1)
        self.assertEqual(Decimal(p['satislar'][0]['maliyet']), Decimal('6.00'))

    def test_ikinci_calisma_ikinci_kez_satmaz(self):
        H = hesap_ve_pozisyon()
        k = kayit(h1=True, durum='h1', son=121.0)
        paper.takip_guncelle(H, [k], '2026-12-03')
        n1 = H['nakit']
        paper.takip_guncelle(H, [k], '2026-12-03')
        self.assertEqual(H['nakit'], n1)
        self.assertEqual(len(H['pozisyon'][0]['satislar']), 1)

    def test_kapanista_komisyon_yalniz_kalan_adetten(self):
        H = hesap_ve_pozisyon()
        paper.takip_guncelle(H, [kayit(h1=True, durum='h1', son=121.0)], '2026-12-03')
        paper.takip_guncelle(H, [kayit(h1=True, durum='h2', R=2.0, cikis=140.0, cikis_t='2026-12-05', son=140.0)], '2026-12-05')
        self.assertEqual(H['pozisyon'], [])
        c = H['kapanan'][0]
        top_mal = sum(Decimal(x['maliyet']) for x in c['satislar'])
        self.assertEqual(top_mal, Decimal('13.00'))                         # 6 + 7; eski kod 100 × 140 × %0,1 = 14 alıyordu
        # net = 6000 + 7000 − 13 − 10000 − 10 = 2977
        self.assertEqual(Decimal(c['net']), Decimal('2977.00'))
        self.assertEqual(Decimal(H['nakit']), paper.SERMAYE0 + Decimal('2977.00'))

    def test_h1_ve_kapanis_ayni_gece(self):
        H = hesap_ve_pozisyon()
        paper.takip_guncelle(H, [kayit(h1=True, durum='h1stop', R=0.5, cikis=90.0, cikis_t='2026-12-04', son=90.0)], '2026-12-04')
        c = H['kapanan'][0]
        self.assertEqual([x['adet'] for x in c['satislar']], [50, 50])
        # 6000 − 6 + 4500 − 4,50 − 10000 − 10 = 479,50
        self.assertEqual(Decimal(c['net']), Decimal('479.50'))

    def test_yari_satis_yok_kaydi(self):
        H = hesap_ve_pozisyon()
        paper.takip_guncelle(H, [kayit(h1=True, h1sat=False, durum='h1', son=121.0)], '2026-12-03')
        self.assertEqual(H['pozisyon'][0]['kalan'], 100)
        self.assertEqual(H['pozisyon'][0]['satislar'], [])

    def test_tek_adet_yari_satilamaz(self):
        H = hesap_ve_pozisyon(adet=1)
        paper.takip_guncelle(H, [kayit(h1=True, durum='h1', son=121.0)], '2026-12-03')
        self.assertEqual(H['pozisyon'][0]['kalan'], 1)
        self.assertTrue(H['pozisyon'][0]['h1_satildi'])

    def test_eski_bicim_pozisyon_duzeltilir(self):
        H = hesap_ve_pozisyon()
        p = H['pozisyon'][0]
        del p['kalan'], p['satislar']                                       # 19 Ara öncesi kayıt
        paper.takip_guncelle(H, [kayit(h1=True, durum='h1', son=121.0)], '2026-12-19')
        self.assertEqual(H['pozisyon'][0]['kalan'], 50)

    def test_gecersiz_cikis_defteri_durdurmaz(self):
        H = hesap_ve_pozisyon()
        n0 = H['nakit']
        paper.takip_guncelle(H, [kayit(R=-1.0, cikis=0.0, durum='stop')], '2026-12-03')
        self.assertEqual(H['nakit'], n0)
        self.assertEqual(len(H['pozisyon']), 1)

    def test_yuvarlama_bankaci(self):
        H = hesap_ve_pozisyon(adet=5)
        # 5 adet → yarı 2 adet × 120,125 = 240,25; komisyon 0,24025 → 0,24 (ROUND_HALF_EVEN)
        paper.takip_guncelle(H, [kayit(h1=True, t1=120.125, durum='h1', son=121.0)], '2026-12-03')
        self.assertEqual(Decimal(H['pozisyon'][0]['satislar'][0]['maliyet']), Decimal('0.24'))


class OdakRisk(unittest.TestCase):
    """Denetim A02: odaklı hesap SPY 200 altında ve 50 günlüğün üstünde yarım risk (%1) almalı."""
    TR = {'aylik': {'long': [dict(t='XYZ', risk_orani='0.01', yarim_risk=True)]}}

    def test_secilen_kurulumun_orani(self):
        self.assertEqual(paper.odak_risk('XYZ', self.TR, {}, {}), Decimal('0.01'))

    def test_kurulum_yoksa_kural_ozeti(self):
        self.assertEqual(paper.odak_risk('ABC', {}, {'risk_alt': '0.01'}, {'yarim': True}), Decimal('0.01'))

    def test_normal_piyasa_tam_risk(self):
        TR = {'aylik': {'long': [dict(t='XYZ', risk_orani='0.02', yarim_risk=False)]}}
        self.assertEqual(paper.odak_risk('XYZ', TR, {'risk_alt': '0.01'}, {'yarim': False}), Decimal('0.02'))

    def test_gecersiz_oran_ust_sinira_takilir(self):
        TR = {'aylik': {'long': [dict(t='XYZ', risk_orani='0.5')]}}
        self.assertEqual(paper.odak_risk('XYZ', TR, {}, {}), Decimal('0.02'))

    def test_yarim_riskte_adet_yarisi(self):
        k = kayit(w='aylik', odak=True, yeni_tetik=True, giris=100.0, stop=90.0)
        H1 = paper.bos_hesap(); H2 = paper.bos_hesap()
        paper.al(H1, k, '2026-12-19', Decimal('0.02'), paper.OD['maks_pay'])
        paper.al(H2, k, '2026-12-19', paper.odak_risk('XYZ', self.TR, {}, {}), paper.OD['maks_pay'])
        self.assertEqual(H1['pozisyon'][0]['adet'], 200)    # 100.000 × %2 / 10
        self.assertEqual(H2['pozisyon'][0]['adet'], 100)    # yarım risk

    def test_atlanan_tekrar_yazilmaz(self):
        H = paper.bos_hesap()
        paper.atla(H, '-', '2026-12-19', 'x'); paper.atla(H, '-', '2026-12-19', 'x')
        self.assertEqual(len(H['atlanan']), 1)


if __name__ == '__main__':
    unittest.main()
