"""Açığa satış sınaması, 1. adım: FINRA consolidatedShortInterest verisini indirir (anahtarsız, herkese açık).
Kullanım: python indir.py FIYAT.pkl.gz CIKTI.csv.gz"""
import sys, json, time, urllib.request, concurrent.futures as cf
import pandas as pd
URL = 'https://api.finra.org/data/group/otcMarket/name/consolidatedShortInterest'
ALAN = ['settlementDate', 'symbolCode', 'currentShortPositionQuantity', 'averageDailyVolumeQuantity', 'revisionFlag', 'stockSplitFlag']
SINIR = 5000


def cek(semboller):
    satir = []
    while True:
        govde = json.dumps(dict(fields=ALAN, limit=SINIR, offset=len(satir), domainFilters=[dict(fieldName='symbolCode', values=semboller)])).encode()
        for deneme in range(4):
            try:
                istek = urllib.request.Request(URL, govde, {'Content-Type': 'application/json', 'Accept': 'application/json'})
                with urllib.request.urlopen(istek, timeout=90) as y:
                    toplam = int(y.headers.get('record-total') or 0); ham = y.read()
                break
            except OSError:
                if deneme == 3: raise
                time.sleep(3 * 2 ** deneme)
        sayfa = json.loads(ham) if ham.strip() else []
        satir += sayfa
        if not sayfa or len(satir) >= toplam: return satir


if __name__ == '__main__':
    T = [t for t in pd.read_pickle(sys.argv[1]) if t not in ('SPY', 'QQQ')]
    ad = {}
    for t in T: ad.setdefault(''.join(c for c in t if c.isalnum()), t)
    K = sorted(ad); grup = [K[i:i + 20] for i in range(0, len(K), 20)]
    with cf.ThreadPoolExecutor(4) as ex: S = [r for g in ex.map(cek, grup) for r in g]
    d = pd.DataFrame(S); d['t'] = d.symbolCode.map(ad)
    d = d.rename(columns=dict(settlementDate='takas', currentShortPositionQuantity='acik', averageDailyVolumeQuantity='hacim', revisionFlag='duzeltme', stockSplitFlag='bolunme')).drop(columns='symbolCode')
    d = d.sort_values(['t', 'takas']).drop_duplicates(['t', 'takas'], keep='last')
    d.to_csv(sys.argv[2], index=False, compression='gzip')
    print(len(d), 'satır', d.t.nunique(), '/', len(T), 'hisse', d.takas.min(), d.takas.max(), d.takas.nunique(), 'rapor')
