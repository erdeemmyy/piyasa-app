"""Büyüme Radarı durum dosyası testleri: tam ve kısmi kesinti, geri dönüş, boş evren, bozuk dosya (issue #4). Ağ kullanmaz.
Çalıştırma: python3 engine/test_uzun_radar.py"""
import datetime as dt, json, os, sys, tempfile, types, unittest
from unittest import mock

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import uzun_radar as U

BUGUN = dt.date(2026, 12, 26)
DON = [('2025-04-01', '2025-06-30'), ('2025-07-01', '2025-09-30'), ('2026-04-01', '2026-06-30'), ('2026-07-01', '2026-09-30')]


def veri(gelir, DON=DON):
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
        yaz = U._durum_yaz

        def denetle(d):      # her testte: yazılan durum, okuma denetiminden kayıpsız geçmeli
            t, ok = U._temizle(json.loads(json.dumps(d))); self.assertTrue(ok); self.assertEqual(t, {k: v for k, v in d.items() if k != 'tarih'})
            return yaz(d)
        p = mock.patch.object(U, '_durum_yaz', denetle); p.start(); self.addCleanup(p.stop)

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

    def donus(self, gun):
        """Tam veri dönünce 97 hisse de ilk tarihiyle 'devam' etmeli."""
        self.hepsi(GUCLU); r = U.tara({}, self.F, bugun=gun)
        self.assertEqual({(x['durum'], x['ilk']) for x in r['liste']}, {('devam', '2026-12-01')}); self.assertEqual(len(r['liste']), 97)

    def test_kismi_yanit_cikis_sayilmaz_ve_donus(self):
        # sırayla: geçen yılın çeyreği yok, son çeyrek yok, yalnız eski çeyrekler (bayat); hepsinde bir hisse ölçülüyor ki dosya yazılsın
        eski = veri([100, 100, 110, 100], [('2024-10-01', '2024-12-31'), ('2025-01-01', '2025-03-31'), ('2025-10-01', '2025-12-31'), ('2026-01-01', '2026-03-31')])
        dort = veri([100, 100, 105, 125], [('2025-01-01', '2025-03-31'), DON[0], ('2026-01-01', '2026-03-31'), DON[2]])
        for ad, x in (('gecen yil', veri([100, 125, 150], DON[1:])), ('son ceyrek', dort), ('bayat', eski)):
            with self.subTest(ad):
                self.yaz(self.eski); self.hepsi(GUCLU); U.tara({}, self.F, bugun=BUGUN)
                self.hepsi(x); self.yanit['T96'] = GUCLU
                r = U.tara({}, self.F, bugun=BUGUN + dt.timedelta(days=1))
                self.assertEqual((len(r['cikan']), len(r['olculemedi']), r['kesinti']), (0, 96, False))
                self.assertTrue(all(o['neden_en'] != o['neden'] for o in r['olculemedi']))
                self.assertEqual(self.oku()['ilk'], self.eski['ilk']); self.donus(BUGUN + dt.timedelta(days=2))

    def test_herkeste_gecen_yil_eksikse_dosya_degismez(self):
        self.hepsi(veri([100, 125, 150], DON[1:])); r = U.tara({}, self.F, bugun=BUGUN)
        self.assertEqual((r['kesinti'], r['cikan']), (True, [])); self.assertEqual(self.oku(), self.eski); self.donus(BUGUN)

    def test_sure_dolunca_tam_kesinti_eleme_yapmaz(self):
        self.yanit['T96'] = GUCLU; U.tara({}, self.F, bugun=BUGUN); once = self.oku(); self.assertEqual(len(once['olc']), 96)
        self.yanit = {}; gun = BUGUN + dt.timedelta(days=U.OLC_GUN + 5)
        r = U.tara({}, self.F, bugun=gun)
        self.assertEqual((r['kesinti'], r['cikan'], len(r['olculemedi'])), (True, [], 97)); self.assertEqual(self.oku(), once)
        self.donus(BUGUN + dt.timedelta(days=60))

    def test_veri_yoklugundan_dusen_ayri_tutulur_ve_doner(self):
        self.hepsi(GUCLU); U.tara({}, self.F, bugun=BUGUN)
        self.yanit = {'T96': GUCLU}; g = lambda n: BUGUN + dt.timedelta(days=n)
        U.tara({}, self.F, bugun=g(1)); r = U.tara({}, self.F, bugun=g(92))          # kısmi ama uzun kesinti: süre doldu
        self.assertEqual((len(r['cikan']), {(x['tip'], x['ilk']) for x in r['cikan']}), (96, {('veri_yok', '2026-12-01')}))
        self.assertEqual((self.oku()['liste'], len(self.oku()['veri_yok'])), (['T96'], 96))
        r = U.tara({}, {t: self.F[t] for t in ('T96',)}, bugun=g(93)); x = r['olculemedi'][0]    # ön elemede olmasa da izlenir
        self.assertEqual((r['cikan'], len(r['olculemedi'])), ([], 96))
        self.assertEqual((x['listede'], x['ilk'], x['baslangic'], x['cikti'], x['son_gecerli']['g0']), (False, '2026-12-01', str(g(1)), str(g(92)), 50.0))
        self.hepsi(GUCLU); self.yanit['T00'] = ZAYIF; self.yanit['T01'] = veri([100, 125, 150], DON[1:])
        r = U.tara({}, self.F, bugun=g(94)); s = {x['t']: x for x in r['liste']}
        self.assertEqual({(x['durum'], x['ilk'], x['veri_donus']) for t, x in s.items() if t != 'T96'}, {('devam', '2026-12-01', str(g(94)))})
        self.assertEqual((len(s), s['T96']['veri_donus']), (95, None)); self.assertEqual([(x['t'], x['tip']) for x in r['cikan']], [('T00', 'esik')])
        self.assertEqual(list(self.oku()['veri_yok']), ['T01'])
        self.hepsi(GUCLU); s = {x['t']: x for x in U.tara({}, self.F, bugun=g(95))['liste']}
        self.assertEqual((s['T02']['veri_donus'], s['T01']['ilk']), (str(g(94)), '2026-12-01'))   # bilgi sonraki günlerde de durur
        self.assertEqual((s['T00']['durum'], s['T00']['ilk']), ('yeni', str(g(95)))); self.assertEqual(self.oku()['veri_yok'], {})

    def test_kaydedilmeyen_tarama_cikis_ve_donus_uretmez(self):
        ilk_gun = BUGUN - dt.timedelta(days=10); g = lambda n: ilk_gun + dt.timedelta(days=n)     # son çeyrek 98. günde de bayat olmasın
        self.hepsi(GUCLU); U.tara({}, self.F, bugun=ilk_gun)
        self.yanit = {'T96': GUCLU}; U.tara({}, self.F, bugun=g(1)); once = self.oku()
        for n in (92, 93):                                   # boş evren, tek geçerli yanıt: süre dolsa da çıkış üretilmez
            r = U.tara({}, {}, bugun=g(n))
            self.assertEqual((r['gecici'], r['kesinti'], r['cikan'], r['cikan_gecici'], len(r['olculemedi'])), (True, False, [], [], 96)); self.assertEqual(self.oku(), once)
        r = U.tara({}, self.F, bugun=g(94)); self.assertEqual((r['gecici'], len(r['cikan'])), (False, 96))
        self.assertEqual(U.tara({}, self.F, bugun=g(95))['cikan'], [])      # aynı çıkış ikinci kez üretilmez
        self.hepsi(GUCLU); r = U.tara({}, {}, bugun=g(96))   # dönüş günü evren boş: tarih verilmez
        self.assertEqual({(x['durum'], x['ilk'], x['veri_donus']) for x in r['liste']}, {('devam', '2026-12-01', None)}); self.assertTrue(r['gecici'])
        for n in (97, 98):                                   # kesin dönüş ilk kaydedilen taramada, sonra kaymaz
            s = {x['t']: x for x in U.tara({}, self.F, bugun=g(n))['liste']}
            self.assertEqual((s['T00']['durum'], s['T00']['ilk'], s['T00']['veri_donus']), ('devam', '2026-12-01', str(g(97))))
        self.assertEqual({x['veri_donus'] for x in U.tara({}, {}, bugun=g(97))['liste'] if x['t'] != 'T96'}, {str(g(97))})   # aynı gün boş evren tarihi silmez

    def test_kaydedilmeyen_esik_cikisi_ve_giris_kesin_sayilmaz(self):
        self.hepsi(GUCLU); self.yanit['T00'] = ZAYIF; self.yaz(dict(self.eski, liste=self.T[:96]))
        with mock.patch.object(U.os, 'replace', side_effect=OSError('disk dolu')):      # yazma hatası
            r = U.tara({}, self.F, bugun=BUGUN); s = {x['t']: x for x in r['liste']}
        self.assertEqual((r['gecici'], r['cikan'], [x['t'] for x in r['cikan_gecici']]), (True, [], ['T00']))
        self.assertEqual((s['T96']['durum'], s['T96']['ilk'], s['T01']['durum']), ('gecici', None, 'devam')); self.assertFalse(os.path.exists(self.yol + '.tmp'))
        r = U.tara({}, self.F, bugun=BUGUN); self.assertEqual((r['gecici'], [x['t'] for x in r['cikan']]), (False, ['T00']))

    def test_yazma_hatasinda_suresi_dolan_olculemedi_kalir(self):
        self.hepsi(GUCLU); U.tara({}, self.F, bugun=BUGUN); self.yanit = {'T96': GUCLU}
        U.tara({}, self.F, bugun=BUGUN + dt.timedelta(days=1)); once = self.oku(); gun = BUGUN + dt.timedelta(days=92)
        with mock.patch.object(U.os, 'replace', side_effect=OSError('disk dolu')): r = U.tara({}, self.F, bugun=gun)
        self.assertEqual((r['gecici'], r['cikan'], r['cikan_gecici'], [x['t'] for x in r['olculemedi']]), (True, [], [], self.T[:96]))
        self.assertEqual({(x['listede'], x['neden'], x['cikti'], x['son_gecerli']['g0']) for x in r['olculemedi']}, {(True, 'SEC verisi alınamadı', None, 50.0)})
        self.assertEqual(self.oku(), once); r = U.tara({}, self.F, bugun=gun)       # yazılabilince çıkış bir kez kesinleşir
        self.assertEqual((r['gecici'], len(r['cikan']), r['olculemedi']), (False, 96, []))

    def test_bozuk_olcum_kaydi_atlanir(self):
        self.hepsi(GUCLU); U.tara({}, self.F, bugun=BUGUN)
        for alan, x in (('kayit', 'metin'), ('kayit', 5), ('kayit', None), ('kayit', dict(son='2026-99-99')), ('kayit', dict(son=20260930)), ('olc', 'dün'), ('olc', 7)):
            with self.subTest(alan=alan, x=x):
                d = self.oku(); d[alan]['T00'] = x; self.yaz(d)
                r = U.tara({}, self.F, bugun=BUGUN + dt.timedelta(days=1))
                self.assertEqual((r['gecici'], len(r['liste']), {(y['durum'], y['ilk']) for y in r['liste']}), (False, 97, {('devam', '2026-12-01')}))
                self.assertEqual(self.oku()['kayit']['T00']['g0'], 50.0)            # kayıt yeniden üretildi

    def test_bozuk_tarih_ya_da_veri_yok_kaydi_dosyayi_korur(self):
        self.hepsi(GUCLU); iyi = dict(ilk='2026-12-01', cikti='2026-12-20', baslangic='2026-09-01', kayit=None)
        for ad, d in (('ilk', dict(ilk=dict(self.eski['ilk'], T00=5))), ('ilk tarih değil', dict(ilk=dict(self.eski['ilk'], T00='dün'))),
                      ('liste', dict(liste=self.T + [{'a': 1}])), ('veri_yok metin', dict(liste=self.T[1:], veri_yok=dict(T00='metin'))),
                      ('veri_yok boş', dict(liste=self.T[1:], veri_yok=dict(T00=None))), ('veri_yok tarih', dict(liste=self.T[1:], veri_yok=dict(T00=dict(iyi, ilk=3))))):
            with self.subTest(ad):
                d = dict(self.eski, **d); self.yaz(d); r = U.tara({}, self.F, bugun=BUGUN); s = {x['t']: x for x in r['liste']}
                self.assertEqual((r['gecici'], len(s), r['cikan'], s['T01']['durum'], s['T01']['ilk']), (True, 97, [], 'devam', '2026-12-01')); self.assertEqual(self.oku(), d)
                if ad != 'liste': self.assertIsNone(s['T00']['ilk'])                # ilk tarih uydurulmaz
        self.yaz(dict(self.eski, liste=self.T[1:], veri_yok=dict(T00=dict(iyi, kayit='metin'))))     # yalnız ölçüm kaydı bozuk: hisse ilk tarihiyle döner
        s = {x['t']: x for x in U.tara({}, self.F, bugun=BUGUN)['liste']}; self.assertEqual((s['T00']['ilk'], s['T00']['veri_donus']), ('2026-12-01', str(BUGUN)))

    def test_ilk_tarihi_bilinmeyen_hisse_durumu_kilitlemez(self):
        ilk = dict(self.eski['ilk']); del ilk['T00']; self.yaz(dict(self.eski, ilk=ilk)); g = lambda n: BUGUN + dt.timedelta(days=n)
        self.hepsi(GUCLU); s = {x['t']: x for x in U.tara({}, self.F, bugun=BUGUN)['liste']}
        self.assertEqual((s['T00']['durum'], s['T00']['ilk']), ('devam', None))          # tarih uydurulmaz
        self.yanit.pop('T00'); U.tara({}, self.F, bugun=g(1))
        r = U.tara({}, self.F, bugun=g(92)); self.assertEqual([(x['t'], x['tip'], x['ilk']) for x in r['cikan']], [('T00', 'veri_yok', None)])
        self.yanit['T01'] = ZAYIF; r = U.tara({}, self.F, bugun=g(93))                   # başka hissenin gerçek çıkışı kesinleşir
        self.assertEqual((r['gecici'], [(x['t'], x['tip']) for x in r['cikan']]), (False, [('T01', 'esik')])); self.assertNotIn('T01', self.oku()['liste'])
        r = U.tara({}, self.F, bugun=g(94)); self.assertEqual((r['gecici'], r['cikan']), (False, []))
        self.yanit['T00'] = GUCLU; s = {x['t']: x for x in U.tara({}, self.F, bugun=g(95))['liste']}
        self.assertEqual((s['T00']['durum'], s['T00']['ilk'], s['T00']['veri_donus']), ('devam', None, str(g(95))))
        r = U.tara({}, self.F, bugun=g(96)); self.assertFalse(r['gecici'])

    def test_olculen_zayif_hisse_yine_cikar(self):
        self.hepsi(GUCLU); self.yanit['T00'] = ZAYIF; self.yanit['T01'] = veri([100, 0, 125, 150])
        self.assertEqual([x['t'] for x in U.tara({}, self.F, bugun=BUGUN)['cikan']], ['T00', 'T01'])

    def test_bozuk_dosyanin_ustune_yazilmaz(self):
        with open(self.yol, 'w') as f: f.write('{bozuk')
        self.hepsi(GUCLU); U.tara({}, self.F, bugun=BUGUN)
        with open(self.yol) as f: self.assertEqual(f.read(), '{bozuk')


if __name__ == '__main__':
    unittest.main()
