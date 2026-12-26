"""Büyüme Radarı durum dosyası testleri: tam ve kısmi kesinti, geri dönüş, boş evren, bozuk dosya (issue #4). Ağ kullanmaz.
Çalıştırma: python3 engine/test_uzun_radar.py"""
import datetime as dt, json, os, sys, tempfile, types, unittest
from unittest import mock

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import uzun_radar as U

BUGUN = dt.date(2026, 12, 26)
DON = [('2025-04-01', '2025-06-30'), ('2025-07-01', '2025-09-30'), ('2026-04-01', '2026-06-30'), ('2026-07-01', '2026-09-30')]


def veri(gelir):
    """SEC companyfacts biçiminde dört çeyrek gelir."""
    return dict(facts={'us-gaap': {'Revenues': {'units': {'USD': [
        dict(start=s, end=e, val=v, form='10-Q', filed=str(dt.date.fromisoformat(e) + dt.timedelta(days=35)), accn='0-0-0')
        for (s, e), v in zip(DON, gelir)]}}}})


GUCLU = veri([100, 100, 125, 150])    # büyüme %25 → %50: iki çeyrek güçlü
ZAYIF = veri([100, 100, 105, 105])    # büyüme %5: eşik dışı


class Radar(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory(); self.addCleanup(d.cleanup)
        self.yol = os.path.join(d.name, 'durum.json'); self.T = [f'T{i:02d}' for i in range(97)]
        self.eski = dict(tarih='2026-12-20', liste=self.T, ilk={t: '2026-12-01' for t in self.T})
        self.yaz(self.eski); self.yanit = {}
        self.F = {t: dict(Q=pd.DataFrame(dict(yoy=[50.0, 25.0]))) for t in self.T}
        sf = types.SimpleNamespace(CIK={t: i + 1 for i, t in enumerate(self.T)},
                                   _get=lambda u: self.yanit.get(self.T[int(u[-15:-5]) - 1]))
        for p in (mock.patch.object(U, 'DURUM', self.yol), mock.patch.object(U, '_likidite', lambda T: {}),
                  mock.patch.object(U.time, 'sleep', lambda s: None), mock.patch.dict(sys.modules, sec_fund=sf)):
            p.start(); self.addCleanup(p.stop)

    def yaz(self, d):
        with open(self.yol, 'w') as f: json.dump(d, f)

    def oku(self):
        with open(self.yol) as f: return json.load(f)

    def hepsi(self, x): self.yanit = {t: x for t in self.T}

    def test_tam_kesinti_dosyayi_degistirmez(self):
        r = U.tara({}, self.F, bugun=BUGUN)
        self.assertTrue(r['kesinti']); self.assertEqual((len(r['cikan']), len(r['olculemedi'])), (0, 97))
        self.assertEqual(self.oku(), self.eski)

    def test_kimlik_tablosu_bossa_dosya_degismez(self):
        sys.modules['sec_fund'].CIK.clear()
        self.assertEqual(U.tara({}, self.F, bugun=BUGUN)['cikan'], []); self.assertEqual(self.oku(), self.eski)

    def test_evren_bossa_dosya_degismez(self):
        self.hepsi(ZAYIF); U.tara({}, {}, bugun=BUGUN)      # deneme çağrısı: SEC yanıt verse de durum yazılmaz
        self.assertEqual(self.oku(), self.eski)

    def test_kismi_kesinti_ve_geri_donus(self):
        self.hepsi(GUCLU); U.tara({}, self.F, bugun=BUGUN)
        self.yanit.pop('T00'); self.yanit['T01'] = dict(facts={}); self.yanit['T02'] = {'x': 1}; self.yanit['T03'] = ZAYIF
        r = U.tara({}, self.F, bugun=BUGUN + dt.timedelta(days=1)); d = self.oku()
        self.assertEqual([x['t'] for x in r['olculemedi']], ['T00', 'T01', 'T02']); self.assertEqual([x['t'] for x in r['cikan']], ['T03'])
        self.assertEqual(r['olculemedi'][0]['son_gecerli']['g0'], 50.0); self.assertFalse({'T00', 'T01', 'T02'} & {x['t'] for x in r['liste']})
        self.assertEqual(len(d['liste']), 96); self.assertEqual(d['ilk']['T00'], '2026-12-01'); self.assertNotIn('T03', d['ilk'])
        self.hepsi(GUCLU); r = U.tara({}, self.F, bugun=BUGUN + dt.timedelta(days=2)); s = {x['t']: x for x in r['liste']}
        self.assertEqual((s['T00']['durum'], s['T00']['ilk']), ('devam', '2026-12-01')); self.assertEqual(self.oku()['olc'], {})
        self.assertEqual(s['T03']['durum'], 'yeni')      # gerçekten çıkan hisse geri gelirse yenidir

    def test_tam_kesintiden_geri_donus(self):
        U.tara({}, self.F, bugun=BUGUN); self.hepsi(GUCLU); r = U.tara({}, self.F, bugun=BUGUN)
        self.assertEqual({(x['durum'], x['ilk']) for x in r['liste']}, {('devam', '2026-12-01')}); self.assertEqual(len(r['liste']), 97)

    def test_uzun_sure_olculemeyen_cikar(self):
        self.hepsi(GUCLU); self.yanit.pop('T00'); U.tara({}, self.F, bugun=BUGUN)
        son = BUGUN + dt.timedelta(days=U.OLC_GUN)
        self.assertEqual([x['t'] for x in U.tara({}, self.F, bugun=son)['olculemedi']], ['T00'])
        r = U.tara({}, self.F, bugun=son + dt.timedelta(days=1))
        self.assertIn('T00', [x['t'] for x in r['cikan']]); self.assertNotIn('T00', self.oku()['ilk'])
        self.assertTrue(all(x['neden_en'] != x['neden'] for x in r['cikan']))

    def test_bozuk_dosyanin_ustune_yazilmaz(self):
        with open(self.yol, 'w') as f: f.write('{bozuk')
        self.hepsi(GUCLU); U.tara({}, self.F, bugun=BUGUN)
        with open(self.yol) as f: self.assertEqual(f.read(), '{bozuk')


if __name__ == '__main__':
    unittest.main()
