import json,os,subprocess,urllib.request
B='https://erdeemmyy.github.io/piyasa-app/'
def get(p):
    try:
        d=urllib.request.urlopen(B+p+'?x=1',timeout=30).read()
    except Exception as e:
        print('yok',p,e); return None
    os.makedirs(os.path.dirname('out/'+p),exist_ok=True); open('out/'+p,'wb').write(d); return d
for p in ['data/summary.json','data/paper.json','data/portfoy_araci.json','data/opsiyon.json','data/analist.json','data/uzun/_liste.json','data/bist/summary.json','data/kripto/summary.json']: get(p)
S=json.load(open('out/data/summary.json'))
T=[x['t'] for x in S['trades']['haftalik'].get('long',[])[:8]]+[x['t'] for x in S['trades']['aylik'].get('long',[])[:8]]
try:
    U=json.load(open('out/data/uzun/_liste.json'))
    L=U if isinstance(U,list) else (U.get('liste') or U.get('items') or [])
    T+=[(x['t'] if isinstance(x,dict) else x) for x in L[:8]]
except Exception as e: print('uzun liste',e)
T+=[x['t'] for x in S.get('longterm',{}).get('members',[])[:8]]
T+=['SPY','QQQ']; T=list(dict.fromkeys(T)); print('hisseler',T)
for t in T:
    for d in ('t','mtf','uzun'): get(f'data/{d}/{t}.json')
