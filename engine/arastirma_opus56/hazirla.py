"""Veri hazırlığı: U2 fiyat panelleri, gerçek fiyat/işlem tutarı, bilanço günleri, VIX, sektör ETF ve kripto serileri → <CALISMA>/veri.pkl.
SINAMA_ABD: Motor ABD'nin engine/sinama_abd klasörü (kol/motor-abd dalı). CALISMA: büyük dosyaların yazılacağı klasör (depo dışı)."""
import os, sys, time, pickle, concurrent.futures as cf, warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
SA_DIR = os.environ['SINAMA_ABD']; WK = os.environ['CALISMA']; sys.path.insert(0, os.path.dirname(SA_DIR)); sys.path.insert(0, SA_DIR)
import secim_arastirma as SA, sp500_yarim as SY, canli_esle as CE
import yfinance as yf

SEK = ['XLB', 'XLE', 'XLF', 'XLI', 'XLK', 'XLP', 'XLU', 'XLV', 'XLY']
KR = ['BTC-USD', 'ETH-USD', 'LTC-USD', 'XRP-USD', 'BCH-USD', 'ADA-USD', 'BNB-USD', 'DOGE-USD', 'LINK-USD', 'SOL-USD']


def tek(L, **k):
    o = {}
    for t in L:                                             # tek tek: toplu indirmede ara sıra sembol düşüyor
        for k in range(4):
            x = yf.download(t, start='1989-01-01', end='2026-12-19', interval='1d', auto_adjust=True, progress=False, threads=False, multi_level_index=False)
            if len(x): break
            time.sleep(2 + 3 * k)
        o[t] = x.dropna(subset=['Close']); assert len(o[t]) > 500, t
    return o


def bilanco():
    DU = pd.read_csv(os.path.join(SA_DIR, 'sp500_fiyat_durum.csv.gz')); T = sorted(DU[DU.fiyatli].t.unique())
    with cf.ThreadPoolExecutor(4) as ex: L = list(ex.map(SA.bilanco, [[t] for t in T]))
    BG = {k: v for x in L for k, v in x.items()}; pickle.dump(BG, open(os.path.join(WK, 'bilanco.pkl'), 'wb')); print('bilanço günü', len(BG), 'hisse')


if __name__ == '__main__':
    if sys.argv[1:] == ['bilanco']: bilanco(); sys.exit()
    t0 = time.time(); D1 = tek(['SPY', '^VIX', '^VIX3M'] + SEK + KR); spy = D1['SPY']; gunler = spy.index
    DU = pd.read_csv(os.path.join(SA_DIR, 'sp500_fiyat_durum.csv.gz'), parse_dates=['bas', 'bit'])
    Tp = sorted(DU[DU.fiyatli].t.unique()); D = SY.indir(Tp); T = [t for t in Tp if t in D]
    ek = [t for t in Tp if t not in D]; D.update(SY.indir(ek)); T = [t for t in Tp if t in D]   # düşenleri bir kez daha
    print('U2 indirilen', len(T), '/', len(Tp), 'sn', round(time.time() - t0), flush=True)
    uye = pd.DataFrame(False, index=gunler, columns=T)
    for r in DU[DU.fiyatli & DU.t.isin(T)].itertuples(): uye.loc[(gunler >= r.bas) & ((gunler < r.bit) if r.bit == r.bit else True), r.t] = True
    R, _ = CE.gercek(T); print('gerçek fiyat', len(R), 'sn', round(time.time() - t0), flush=True)
    pickle.dump(dict(D=D, T=T, D1=D1, uye=uye, R=R), open(os.path.join(WK, 'veri.pkl'), 'wb')); print('bitti', round(time.time() - t0))
