"""Tez hisseleri ile temel skor < 40 çıkışının çakışması (çık-gir döngüsü, 17/24/31 Ara 2026). Ağ kullanmaz.
Çalıştırma: python3 engine/test_uzun_tez.py (cwd fark etmez)"""
import json, os, sys, tempfile, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import longterm, uzun_secim as US

BUGUN = '2027-01-01'

def kayit(fs2=None, fs=60, price=100.0):
    return dict(src='izleme', price=price, fs=fs, fs2=fs2, fd={}, pats=[], buys=[], sells=[], stop=1.0, tscore=50, sector='X')

def evren():
    # G2 sırası: RKLB, ASTS, RVMD, OUST; robotik: TER, ARM (OUST G2'de) — TAHMIN'den
    R = {t: kayit(fs2=60) for t in ['RKLB', 'ASTS', 'OUST', 'TER', 'LEU', 'ISRG', 'SYM', 'MDGL', 'NTRA']}
    R['ARM'] = kayit(fs2=37); R['RVMD'] = kayit(fs2=None, fs=10); R['ISRG'] = kayit(fs2=38); R['SYM'] = kayit(fs2=77)
    R['LEU'] = kayit(fs2=41); R['ZZZ'] = kayit(fs2=30)
    return R

class T(unittest.TestCase):
    def setUp(self):
        self.eski = (longterm.P, US.TEZ_FS2, US.zenginlestir, US.agresif)
        US.zenginlestir = lambda *a: None; US.agresif = lambda *a: {}      # ağ kullanan açıklama/agresif adımları dışarıda
        self.d = tempfile.mkdtemp(); longterm.P = os.path.join(self.d, 'lt.json')
        M = {t: dict(added='2026-12-31', price_add=1, zones=[], targets=[], stop=1.0) for t in ['ARM', 'RVMD', 'ZZZ', 'RKLB']}
        json.dump(dict(members=M, log=[], last_eval=BUGUN), open(longterm.P, 'w'))
    def tearDown(self):
        longterm.P, US.TEZ_FS2, US.zenginlestir, US.agresif = self.eski

    def test_muaf(self):
        US.TEZ_FS2 = 'muaf'
        R = evren(); self.assertEqual(US.tez_uyeleri(R), {'RKLB', 'ASTS', 'RVMD', 'OUST', 'TER', 'ARM'})
        longterm.update(R, {}, today=BUGUN, F={}, D={})
        M = json.load(open(longterm.P))['members']
        self.assertIn('ARM', M); self.assertIn('RVMD', M)     # tez: muaf
        self.assertNotIn('ZZZ', M)                             # tez değil: skor 30 → çıkar

    def test_alinmaz(self):
        US.TEZ_FS2 = 'alinmaz'
        R = evren()
        self.assertEqual(US.g2_adaylar(R), ['RKLB', 'ASTS', 'OUST', 'LEU'])   # RVMD (fs 10) yerine LEU
        self.assertEqual(US.robot_adaylar(R, set(US.g2_adaylar(R))), ['TER', 'SYM'])   # ARM 37, ISRG 38 atlanır
        longterm.update(R, {}, today=BUGUN, F={}, D={})
        M = json.load(open(longterm.P))['members']
        self.assertNotIn('ARM', M); self.assertNotIn('RVMD', M); self.assertIn('RKLB', M)

    def haftalik(self, mod, R, M, son='2026-12-25', bugun=BUGUN, **kw):
        US.TEZ_FS2 = mod; json.dump(dict(members=M, log=[], last_eval=son), open(longterm.P, 'w'))
        for r in R.values():
            for k, v in dict(s200=80.0, cls='', pattern=None).items(): r.setdefault(k, v)
        longterm.update(R, {}, today=bugun, **(kw or dict(F={}, D={}))); return json.load(open(longterm.P))

    def uye(self, stop=1.0, targets=()):
        return dict(added='2026-12-18', price_add=100, zones=[], targets=list(targets), stop=stop)

    def olay(self, L, t, gun=BUGUN): return [x['action'] for x in L['log'] if x['t'] == t and x['date'] == gun]

    def test_stopla_cikan_ayni_gun_geri_alinmaz(self):
        # ChatGPT #4 yorum 8293447907: ARM fs2 55, fiyat 95, eski stop 98, yeni stop 88; haftalık ekleme açık
        for mod in ('muaf', 'alinmaz'):
            with self.subTest(mod):
                R = evren(); R['ARM'] = dict(kayit(fs2=55, price=95.0), stop=88.0)
                L = self.haftalik(mod, R, {'ARM': self.uye(98.0), 'RKLB': self.uye()})
                self.assertEqual(L['last_eval'], BUGUN); self.assertIn('TER', L['members'])     # ekleme bloğu çalıştı
                self.assertNotIn('ARM', L['members']); self.assertEqual(self.olay(L, 'ARM'), ['ÇIKARILDI'])
                # aynı gün zorlanan ikinci çalışma da almaz; yasak yalnız o gün için
                longterm.update(R, {}, today=BUGUN, force=True, F={}, D={}); L = json.load(open(longterm.P))
                self.assertNotIn('ARM', L['members'])
                longterm.update(R, {}, today='2027-01-08', F={}, D={}); L = json.load(open(longterm.P))
                self.assertIn('ARM', L['members'])

    def test_ana_kuralda_da_ayni_gun_geri_alinmaz(self):
        # hibrit dışı (ör. BIST): stopla ya da hedefle çıkan, aday şartlarını sağlasa da aynı gün alınmaz; yeni aday alınır
        R = {t: dict(kayit(fs2=80), buys=[[99.0, 'A1']]) for t in ('AAA', 'BBB', 'CCC')}
        L = self.haftalik('muaf', R, {'AAA': self.uye(101.0), 'BBB': self.uye(1.0, [90.0])}, kademe_sart=False)
        self.assertEqual(list(L['members']), ['CCC']); self.assertEqual((self.olay(L, 'AAA'), self.olay(L, 'BBB')), (['ÇIKARILDI'], ['ÇIKARILDI']))

if __name__ == '__main__':
    unittest.main()
