"""26 Ara 2026 gelecek vadeden hisse taraması (erdem: "ChatGPT de baksın, haberleri okusun"). Bilgi amaçlı, sınanmadı, uygulamaya bağlı değil.
1) Yahoo EquityQuery: ABD, 0,3-15 mr $, çeyrek gelir büyümesi >%30, temalı sektörler. 2) Uygulama listelerinde olmayan, günlük ≥5 M$, fiyat ≥2 $.
3) uzun_akis.cek → para akışı puanı + temel puan (sınanmamış). 4) Endüstri süzgeci, yazılım hariç (siber hariç tutulmaz).
5) Yahoo arama API'sinden son 45 gün başlıkları; okuma ve seçim Claude'un (issue #31). Çalıştır: cd engine && python sinama_uzun/tarama26/tarama26.py"""
import sys, json, time, datetime as dt, concurrent.futures as cf
import pandas as pd, requests, yfinance as yf
from yfinance import EquityQuery as Q
sys.path.insert(0, '.')
import uzun_secim as U, uzun_otuz as O, uzun_akis as A
TEMA = ['Biotechnology', 'Drug Manufacturers - Specialty & Generic', 'Medical Devices', 'Medical Instruments & Supplies', 'Diagnostics & Research',
        'Health Information Services', 'Semiconductors', 'Semiconductor Equipment & Materials', 'Electronic Components', 'Computer Hardware',
        'Communication Equipment', 'Scientific & Technical Instruments', 'Aerospace & Defense', 'Electrical Equipment & Parts',
        'Specialty Industrial Machinery', 'Uranium', 'Utilities - Independent Power Producers', 'Utilities - Renewable',
        'Other Industrial Metals & Mining', 'Solar', 'Engineering & Construction', 'Information Technology Services',
        'Software - Infrastructure', 'Software - Application']

def ekran():
    q = Q('and', [Q('eq', ['region', 'us']), Q('btwn', ['intradaymarketcap', 3e8, 1.5e10]), Q('gt', ['quarterlyrevenuegrowth.quarterly', 30]),
                  Q('is-in', ['sector', 'Healthcare', 'Technology', 'Industrials', 'Basic Materials', 'Utilities', 'Energy', 'Communication Services']),
                  Q('is-in', ['exchange', 'NMS', 'NYQ', 'NGM', 'NCM', 'ASE'])])
    rows, off = [], 0
    while off < 1000:
        qs = yf.screen(q, size=250, offset=off, sortField='intradaymarketcap', sortAsc=False).get('quotes', [])
        rows += qs; off += 250
        if len(qs) < 250: break
    return pd.DataFrame([dict(t=x['symbol'], ad=x.get('longName') or x.get('shortName'), mcap=(x.get('marketCap') or 0) / 1e9,
                              fiyat=x.get('regularMarketPrice'), d52=x.get('fiftyTwoWeekChangePercent'), hacim=x.get('averageDailyVolume3Month')) for x in rows])

def bilgi(t):
    try:
        i = yf.Ticker(t).info; return t, i.get('industry'), (i.get('longBusinessSummary') or '')[:400]
    except Exception:
        return t, None, ''

def haber(t, gun=45):
    d = requests.get('https://query1.finance.yahoo.com/v1/finance/search', params=dict(q=t, newsCount=12, quotesCount=0),
                     headers={'User-Agent': 'Mozilla/5.0'}, timeout=20).json()
    now = time.time()
    return [dict(tarih=dt.datetime.fromtimestamp(n['providerPublishTime'], dt.UTC).strftime('%Y-%m-%d'), baslik=n['title'], kaynak=n.get('publisher'), url=n.get('link'))
            for n in d.get('news', []) if now - n.get('providerPublishTime', 0) <= gun * 86400 and t in (n.get('relatedTickers') or [t])]

if __name__ == '__main__':
    S = ekran(); mevcut = set(U.AGRESIF) | set(O.HIKAYE)
    K = S[~S.t.isin(mevcut) & (S.fiyat * S.hacim / 1e6 >= 5) & (S.fiyat >= 2)].copy()
    AK = A.cek(list(K.t))
    K['akis_p'] = K.t.map(lambda t: A.puan(AK.get(t)))
    K['temel_p'] = K.t.map(lambda t: A.temel_puan(AK.get(t))[0] if AK.get(t) else None)
    K['isaret'] = K.t.map(lambda t: ','.join((AK.get(t) or {}).get('isaret', [])))
    K['buyume'] = K.t.map(lambda t: ((AK.get(t) or {}).get('temel') or {}).get('buyume'))
    K['puan'] = K.akis_p * 0.6 + K.temel_p.fillna(0)
    top = K.sort_values('puan', ascending=False).head(150).t.tolist()
    with cf.ThreadPoolExecutor(6) as ex: I = pd.DataFrame(list(ex.map(bilgi, top)), columns=['t', 'industry', 'ozet'])
    Z = K.merge(I, on='t'); yaz = Z.industry.fillna('').str.startswith('Software'); siber = Z.ozet.str.contains('cyber|security', case=False)
    Z = Z[Z.industry.isin(TEMA) & (~yaz | siber)].sort_values('puan', ascending=False)
    Z.to_csv('tarama26_Z.csv', index=False)
    # Ham başlıklar kişi adı içerebilir; depo herkese açık olduğu için depoya yazılmaz (.gitignore değil, elle dışarıda tutulur)
    json.dump({t: haber(t) for t in Z.t.head(20)}, open('/tmp/tarama26_haber.json', 'w'), ensure_ascii=False)
    print(len(S), len(K), len(Z))
