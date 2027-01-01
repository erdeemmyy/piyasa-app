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

if __name__ == '__main__':
    unittest.main()
