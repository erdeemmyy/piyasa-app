"""engine/alerts.py para hesabı sınaması (denetim #19). Çalıştırma: python3 tests/alerts_kz.py"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'engine'))
import pandas as pd
import alerts as A
f = 0
def ok(ad, c, x=''):
    global f
    print(('GEÇTİ ' if c else 'KALDI ') + ad + ('' if c else f' → {x}')); f += (not c)
ok('LONG 100→80 −%20', A.kz_yuzde('LONG', 100, 80) == -20.0)
ok('SHORT 100→80 +%20 (uygulamayla aynı)', A.kz_yuzde('SHORT', 100, 80) == 20.0)
ok('yarım yukarı 2 hane', A.kz_yuzde('LONG', 3, 3.00015) == 0.01)
ok('giriş 0 / fiyat yok → None', A.kz_yuzde('LONG', 0, 5) is None and A.kz_yuzde('LONG', 5, None) is None)
ok('0,1+0,2 tam', A._D(0.1) + A._D(0.2) == A._D(0.3))
ix = pd.to_datetime(['2026-12-17 20:00', '2026-12-18 20:00'])
F = {'AAA': pd.DataFrame({'Close': [100.0, 110.0]}, index=ix), 'BBB': pd.DataFrame({'Close': [19.51, 21.95]}, index=ix)}
s = A.summary([{'t': 'AAA', 'entry': 100, 'qty': 1}, {'t': 'BBB', 'entry': 19.51, 'qty': 7}, {'t': 'YOK', 'entry': 5, 'qty': 1}, {'t': 'SIF', 'entry': 0, 'qty': 1}], F)
ok('özet: toplam kesin, fiyatsız pozisyon belirtilir', '$ K/Z +27 (+%11,4' in s and '1 pozisyonun fiyatı alınamadı' in s, s)
print('HEPSİ GEÇTİ' if not f else f'{f} KALDI'); sys.exit(1 if f else 0)
