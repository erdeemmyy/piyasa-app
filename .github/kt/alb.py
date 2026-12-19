import json, urllib.request
B='https://erdeemmyy.github.io/piyasa-app/data/'
def g(u):
    try: return json.load(urllib.request.urlopen(B+u,timeout=60))
    except Exception as e: return {'_hata':str(e)}
S=g('summary.json'); print('built',S.get('built'),'gen',S.get('generated'))
for r in S.get('rows',[]):
    if r.get('t')=='ALB': print('ROW',json.dumps(r,ensure_ascii=False)[:1500])
for w,d in (S.get('trades') or {}).items():
    if isinstance(d,dict):
        for grp,L in d.items():
            for s in (L or []):
                if isinstance(s,dict) and s.get('t')=='ALB': print('TRADE',w,grp,json.dumps(s,ensure_ascii=False)[:800])
T=S.get('takip') or {}
for w,d in T.items():
    if isinstance(d,dict):
        for k,L in d.items():
            if isinstance(L,list):
                for x in L:
                    if isinstance(x,dict) and x.get('t')=='ALB': print('TAKIP',w,k,json.dumps(x,ensure_ascii=False)[:800])
print('takip keys',{w:(list(d.keys()) if isinstance(d,dict) else type(d).__name__) for w,d in T.items()})
D=g('t/ALB.json'); print('DET keys',list(D.keys())[:40] if isinstance(D,dict) else D)
for k in ('row','act','status','karar','an','plan','setup','wl'):
    if isinstance(D,dict) and k in D: print('DET',k,json.dumps(D[k],ensure_ascii=False)[:1200])
txt=json.dumps(D,ensure_ascii=False)
import re
for m in re.finditer(r'.{120}(ALMA|UZAK DUR).{120}',txt): print('ALMA@',m.group(0))
