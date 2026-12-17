import json, urllib.request, yfinance as yf
B='https://erdeemmyy.github.io/piyasa-app/data/'
def g(u):
    try: return json.load(urllib.request.urlopen(B+u,timeout=60))
    except Exception as e: return {'_hata':str(e)}
S=g('summary.json'); print('built',S.get('built'))
for t in ('WDC','WDCC'):
    r=[x for x in S.get('rows',[]) if x['t']==t]; print(t,'rows:',r and {k:r[0].get(k) for k in ('close','chg1','chg5','cls','src')})
    D=g('t/'+t+'.json'); print(t,'t/ dosyası:',D.get('_hata') or ('son mumlar',D.get('bars',[])[-5:]))
    for w,d in S.get('trades',{}).items():
        for grp,L in d.items():
            for s in L:
                if s['t']==t: print('  trades',w,grp,s.get('close'),s.get('entry'))
    for w,d in (S.get('takip') or {}).items():
        if isinstance(d,dict):
            for k in d.get('acik',[]):
                if k['t']==t: print('  takip',w,k.get('tavsiye'),k.get('son'),k.get('son_t'))
A=g('all.json'); print('all.json:',[x for x in A.get('list',[]) if x[0] in ('WDC','WDCC')])
for t in ('WDC','WDCC'):
    try:
        h=yf.Ticker(t).history(period='10d'); print('YAHOO',t); print(h[['Open','High','Low','Close','Volume']].tail(8).round(2))
        try: i=yf.Ticker(t).info; print('  ',i.get('longName'),i.get('quoteType'),i.get('exchange'))
        except Exception as e: print('  info',e)
    except Exception as e: print('YAHOO',t,e)
