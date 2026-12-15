import json, urllib.request, urllib.parse, collections, concurrent.futures as cf
B='https://erdeemmyy.github.io/piyasa-app/data/'
def get(u):
    try:
        with urllib.request.urlopen(u,timeout=30) as r: return r.status, r.read()
    except urllib.error.HTTPError as e: return e.code, b''
    except Exception as e: return str(e), b''
def topla(o,yol,out):
    if isinstance(o,dict):
        if isinstance(o.get('t'),str): out[o['t']].add(yol)
        for k,v in o.items(): topla(v,yol+'.'+k if not k.isdigit() else yol,out)
    elif isinstance(o,list):
        for v in o: topla(v,yol,out)
for pz,d in (('abd',''),('bist','bist/'),('kripto','kripto/')):
    st,b=get(B+d+'summary.json')
    if st!=200: print(pz,'summary yok',st); continue
    S=json.loads(b); out=collections.defaultdict(set); topla(S,'',out)
    for k in ('takip','opsiyon'):
        pass
    syms=sorted(out)
    def chk(t): return t,get(B+d+'t/'+urllib.parse.quote(t)+'.json')[0]
    with cf.ThreadPoolExecutor(16) as ex: R=dict(ex.map(chk,syms))
    eks={t:sorted({p.split('.')[1] if p.count('.')>=1 else p for p in out[t]}) for t,s in R.items() if s!=200}
    print(f'== {pz}: {len(syms)} sembol, t/ dosyası olmayan {len(eks)}')
    by=collections.Counter(p for v in eks.values() for p in v); print('kaynak sayıları',dict(by))
    for t,p in sorted(eks.items()): print(' ',t,R[t],' '.join(sorted({x for x in out[t]})[:6]))
