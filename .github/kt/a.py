import json,urllib.request
from collections import Counter
U='https://erdeemmyy.github.io/piyasa-app/data/'
def g(p): return json.load(urllib.request.urlopen(U+p+'?x=1'))
S=g('summary.json')
print('A appver',S.get('appver'),'gunluk_al',S.get('gunluk_al'))
T=S.get('takip',{});print('A takip keys',list(T.keys()),'tetiklenen',len(T.get('tetiklenen') or []))
for w in ('gunluk','haftalik','aylik'):
    a=(T.get(w) or {}).get('acik',[]);print('A',w,len(a),dict(Counter(k.get('tavsiye') for k in a)),dict(Counter(k.get('durum') for k in a)))
for p in ('bist','kripto'):
    B=g(p+'/summary.json').get('takip',{})
    print('A',p,{w:(len((B.get(w) or {}).get('acik',[])),dict(Counter(k.get('durum') for k in (B.get(w) or {}).get('acik',[]))),dict(Counter(k.get('tavsiye') for k in (B.get(w) or {}).get('acik',[])))) for w in ('gunluk','haftalik','aylik')})
s=json.dumps(S);print('A ters etf',[x for x in ['SQQQ','SPXU','SH','PSQ','SDS','SOXS','TZA','SPXS','QID','DOG','SPDN','SDOW','TECS','FAZ','LABD','YANG'] if f'"t": "{x}"' in s or f'"t":"{x}"' in s])
iz=[k for k in s.split('"izleme": true')];print('A izleme sayisi',len(iz)-1)
O=g('opsiyon.json');print('A opsiyon oneriler',len(O.get('oneriler',[])),'havuz',len(O.get('havuz',[])),'ucuz',len(O.get('ucuz',[])),'bilanco',len(O.get('bilanco',O.get('bil',[])) or []))
