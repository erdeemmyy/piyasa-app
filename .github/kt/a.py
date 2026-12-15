import json,urllib.request
U='https://erdeemmyy.github.io/piyasa-app/data/'
for p,f in (('abd','summary.json'),('bist','bist/summary.json'),('kripto','kripto/summary.json')):
    S=json.load(urllib.request.urlopen(U+f+'?x=3'));T=S.get('trades') or {}
    print('A',p,'appver',S.get('appver'),'puan_gizli',S.get('puan_gizli'),{w:(len(v) if isinstance(v,list) else {k:len(x) for k,x in v.items() if isinstance(x,list)}) for w,v in T.items()})
    tt=((S.get('trade_test') or {}).get('pencere') or {}).get('haftalik') or {};print('A',p,'haftalik test',tt.get('mum'),tt.get('sure'))
    if p=='abd':
        h=T.get('haftalik');L=h if isinstance(h,list) else sum([x for x in (h or {}).values() if isinstance(x,list)],[])
        print('A abd ilk5',[(x.get('t'),x.get('hacim_kat'),x.get('risk_seviye')) for x in L[:5]])
