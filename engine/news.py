"""Haberler + analist hedefleri -> news.json (önbellek, depoya kaydedilir).
Haber: Yahoo Finance RSS -> yfinance news -> Google News RSS (sırayla).  Her çalışmada tüm hisseler.
Analist: yfinance (ortalama/yüksek/düşük hedef, tavsiye dağılımı, son kurum not/hedef değişiklikleri). 3 günde bir, çalışma başına en çok 220 hisse."""
import os, json, time, pickle, html, re, warnings, logging, concurrent.futures as cf
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
import requests, pandas as pd
warnings.filterwarnings('ignore'); logging.getLogger('yfinance').setLevel(logging.CRITICAL)
import yfinance as yf
UA={'User-Agent':'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36'}
FN='news.json'; NOW=time.time()

def _rss(url, n=6):
    r=requests.get(url,headers=UA,timeout=15)
    if r.status_code!=200: return []
    out=[]
    for it in ET.fromstring(r.content).iter('item'):
        g=lambda k:(it.findtext(k) or '').strip()
        try: ts=int(parsedate_to_datetime(g('pubDate')).timestamp())
        except Exception: ts=None
        src=it.find('source'); src=(src.text if src is not None else '') or ''
        title=html.unescape(re.sub('<[^>]+>','',g('title')))
        if src and title.endswith(' - '+src): title=title[:-len(src)-3]
        out.append(dict(title=title,url=g('link'),src=src,ts=ts))
        if len(out)>=n: break
    return out

def _yfnews(t, n=6):
    out=[]
    for x in (yf.Ticker(t).news or [])[:n]:
        c=x.get('content') or x
        u=(c.get('canonicalUrl') or {}).get('url') or (c.get('clickThroughUrl') or {}).get('url') or c.get('link')
        ts=c.get('providerPublishTime')
        if not ts and c.get('pubDate'):
            try: ts=int(pd.Timestamp(c['pubDate']).timestamp())
            except Exception: ts=None
        out.append(dict(title=c.get('title',''),url=u,src=(c.get('provider') or {}).get('displayName') or c.get('publisher',''),ts=ts))
    return [o for o in out if o['title'] and o['url']]

def news(t):
    q=t.replace('-USD','')
    for f in (lambda: _rss(f'https://feeds.finance.yahoo.com/rss/2.0/headline?s={t}&region=US&lang=en-US'),
              lambda: _yfnews(t),
              lambda: _rss(f'https://news.google.com/rss/search?q={q}+stock&hl=en-US&gl=US&ceid=US:en')):
        try:
            L=f()
            if L: return sorted(L,key=lambda x:-(x['ts'] or 0))[:6]
        except Exception: pass
    return None

MARKET=['https://feeds.finance.yahoo.com/rss/2.0/headline?s=%5EGSPC,%5EIXIC,%5EDJI&region=US&lang=en-US',
        'https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=100003114',
        'https://feeds.content.dowjones.io/public/rss/mw_topstories',
        'https://news.google.com/rss/search?q=stock+market+OR+wall+street+OR+nasdaq&hl=en-US&gl=US&ceid=US:en']
def market():
    L=[]
    for u in MARKET:
        try:
            for x in _rss(u,25):
                if not x['src']: x['src']=('Yahoo Finance' if 'yahoo' in u else 'CNBC' if 'cnbc' in u else 'MarketWatch' if 'dowjones' in u else '')
                L.append(x)
        except Exception: pass
    seen=set(); out=[]
    for x in sorted(L,key=lambda x:-(x['ts'] or 0)):
        k=x['title'][:60].lower()
        if k in seen or not x['title']: continue
        seen.add(k); out.append(x)
    return out[:50]

TRFN='news_tr.json'
def _gtx(text):
    r=requests.get('https://translate.googleapis.com/translate_a/single',params={'client':'gtx','sl':'en','tl':'tr','dt':'t','q':text},headers=UA,timeout=20)
    if r.status_code!=200: raise RuntimeError(r.status_code)
    return ''.join(seg[0] for seg in r.json()[0] if seg and seg[0])
def translate(titles,cache):
    """başlıkları Türkçeye çevirir (önbellekli); hata olursa orijinali bırakır"""
    todo=[t for t in dict.fromkeys(titles) if t and t not in cache]; ok=0; fail=0
    chunk=[]; size=0; chunks=[]
    for t in todo:
        t1=t.replace('\n',' ')
        if size+len(t1)>3500 or len(chunk)>=40: chunks.append(chunk); chunk=[]; size=0
        chunk.append(t); size+=len(t1)+1
    if chunk: chunks.append(chunk)
    for ch in chunks:
        if fail>=4: break
        try:
            out=_gtx('\n'.join(x.replace('\n',' ') for x in ch)).split('\n')
            if len(out)==len(ch):
                for a,b in zip(ch,out): cache[a]=b.strip(); ok+=1
            else:
                for a in ch: cache[a]=_gtx(a).strip(); ok+=1; time.sleep(0.15)
            time.sleep(0.3)
        except Exception: fail+=1; time.sleep(2)
    return ok,len(todo)

def analyst(t):
    k=yf.Ticker(t); o={}
    try:
        p=k.analyst_price_targets or {}
        o.update({x:float(p[x]) for x in ('mean','median','high','low') if p.get(x) is not None})
    except Exception: pass
    try:
        rs=k.recommendations_summary
        if rs is not None and len(rs):
            r0=rs.iloc[0]; o['rec']={x:int(r0.get(x,0) or 0) for x in ('strongBuy','buy','hold','sell','strongSell')}
            o['n']=sum(o['rec'].values())
    except Exception: pass
    try:
        ud=k.upgrades_downgrades
        if ud is not None and len(ud):
            ud=ud.sort_index(ascending=False).head(8); L=[]
            for d,x in ud.iterrows():
                L.append(dict(date=str(pd.Timestamp(d).date()),firm=x.get('Firm',''),act=x.get('Action',''),to=x.get('ToGrade',''),frm=x.get('FromGrade',''),
                              pt=float(x['currentPriceTarget']) if pd.notna(x.get('currentPriceTarget')) and x.get('currentPriceTarget') else None,
                              ptact=x.get('priceTargetAction','')))
            o['firms']=L
    except Exception: pass
    return o or None

if __name__=='__main__':
    R=pickle.load(open('wl_res.pkl','rb'))
    T=[t for t in R if R[t]['src']!='makro' or t in ('QQQ','SPY','GLD','SLV','BTC-USD')]
    C=json.load(open(FN)) if os.path.exists(FN) else {}
    with cf.ThreadPoolExecutor(8) as ex:
        for t,v in zip(T,ex.map(news,T)):
            if v: C.setdefault(t,{})['news']=v; C[t]['news_ts']=int(NOW)
    stocks=[t for t in T if R[t]['src'] in ('izleme','tarama')]
    due=sorted([t for t in stocks if NOW-C.get(t,{}).get('an_ts',0)>3*86400],key=lambda t:C.get(t,{}).get('an_ts',0))[:220]
    ok=0
    with cf.ThreadPoolExecutor(4) as ex:
        for t,v in zip(due,ex.map(analyst,due)):
            C.setdefault(t,{})['an_ts']=int(NOW)
            if v: C[t]['an']=v; ok+=1
    m=market()
    if m: C['_market']={'news':m,'news_ts':int(NOW)}
    C={t:v for t,v in C.items() if t in R or t=='_market'}
    TRC=json.load(open(TRFN)) if os.path.exists(TRFN) else {}
    allt=[x['title'] for v in C.values() for x in (v.get('news') or [])]
    # önce piyasa ve en yeni haberler çevrilsin
    allt=[x['title'] for x in (C.get('_market') or {}).get('news',[])]+allt
    tok,ttot=translate(allt,TRC)
    TRC={k:v for k,v in TRC.items() if k in set(allt)}
    json.dump(TRC,open(TRFN,'w'),ensure_ascii=False,separators=(',',':'))
    for v in C.values():
        for x in (v.get('news') or []):
            if TRC.get(x['title']): x['tt']=TRC[x['title']]
    print(f'çeviri: {tok}/{ttot} yeni başlık')
    json.dump(C,open(FN,'w'),ensure_ascii=False,separators=(',',':'))
    print(f"piyasa haberi {len(m)} · haber: {sum(1 for t in T if C.get(t,{}).get('news_ts')==int(NOW))}/{len(T)} · analist yenilenen {ok}/{len(due)}")
