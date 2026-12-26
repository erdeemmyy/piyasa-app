"""Kripto kuralları (kol/kripto-algoritma, sınama: arastirma/kripto_algoritma/RAPOR.md).

1. Rejim kapısı: BTC kapanışı 50 günlük ortalamasının altındayken kripto LONG kurulumları "riskli" işaretlenir
   (ana listeden çıkar, Riskli sekmesine düşer). 79 coin, 2018-2026: 2025-26'da kurulum başına ortalama -%3,4 → -%0,1;
   BTC 200 günlüğün altında açılan kurulumlar 2022-26'da işlem başı -%5,0, kazanan %27.
2. Trend takibi: her coin için kapanış > 50 günlük ortalama ise yukarı (+1), değilse aşağı (-1).
   BTC+ETH'de "yukarıdayken tut, aşağıdayken nakit" 2022-26: yıllık %23, Sharpe 0,77, en büyük düşüş -%41
   (BTC al-tut: %0, 0,26, -%67). Altcoin sepetlerinde aynı kural kaybı küçültüyor ama kazandırmıyor.
Yatırım tavsiyesi değildir."""
import pandas as pd

GUN = 50
NEDEN = 'BTC 50 günlük ortalamasının altında: bu rejimde kripto kurulumları geçmişte zarar ettirdi (2025-26 işlem başı ort. -%3,4)'


def trend(c, n=GUN):
    """Kapanış serisi → +1 (ortalamanın üstünde), -1 (altında), None (yetersiz veri)."""
    c = pd.Series(c).dropna()
    if len(c) < n: return None
    return 1 if float(c.iloc[-1]) > float(c.iloc[-n:].mean()) else -1


def ozet(D, CUT, endeks='BTC-USD', eth='ETH-USD'):
    """Kripto sekmesi için rejim ve BTC/ETH trend satırı. D: {sembol: OHLCV DataFrame}."""
    o = dict(gun=GUN, kural='Kapanış 50 günlük ortalamanın üstündeyse tut, altındaysa nakitte bekle', coin={})
    for ad, t in (('BTC', endeks), ('ETH', eth)):
        d = D.get(t)
        if d is None: continue
        c = d.Close[d.index < CUT].dropna()
        y = trend(c)
        if y is None: continue
        o['coin'][ad] = dict(t=t, yon=y, durum='TUT' if y > 0 else 'NAKİT', kapanis=float(c.iloc[-1]), ort=float(c.iloc[-GUN:].mean()),
                             uzaklik=float(c.iloc[-1] / c.iloc[-GUN:].mean() - 1) * 100)
    b = o['coin'].get('BTC')
    o['rejim_kapali'] = bool(b and b['yon'] < 0)
    o['sinama'] = dict(donem='2022-2026', btc_eth_trend=dict(yillik=23.0, sharpe=0.77, dusus=-41), btc_al_tut=dict(yillik=0.3, sharpe=0.26, dusus=-67),
                       not_='79 coin, Yahoo günlük; yön başına %0,15 maliyet. Geçmiş sonuç geleceği garanti etmez.')
    return o


def kapi(W, oz):
    """Rejim kapalıysa tüm kripto kurulumlarını riskli işaretler. W: {pencere: [kurulum]}. Döner: işaretlenen sayısı."""
    if not oz or not oz.get('rejim_kapali'): return 0
    n = 0
    for L in W.values():
        for s in L:
            if not s.get('risk'): s['risk'] = True; s['rk'] = NEDEN; n += 1
    return n
