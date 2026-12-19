import json, urllib.request
B='https://erdeemmyy.github.io/piyasa-app/data/'
S=json.load(urllib.request.urlopen(B+'summary.json',timeout=60)); print('built',S.get('built'))
print('KK',json.dumps(S.get('kirilim_kurali'),ensure_ascii=False)[:400]); print('ODAK',json.dumps({k:v for k,v in (S.get('odak') or {}).items() if k!='liste'},ensure_ascii=False)[:400])
for w,d in (S.get('trades') or {}).items():
    if isinstance(d,dict):
        for grp,L in d.items():
            L=L or []
            for i,s in enumerate(L):
                if isinstance(s,dict) and s.get('t')=='ALB': print('TRADE',w,grp,'sira',i,'/',len(L),{k:s.get(k) for k in ('izleme','izleme_neden','risk','rk','risk_orani','yarim_risk','pending','hacim_kat','kirilim')})
            if L and isinstance(L[0],dict): print('LIST',w,grp,len(L),'AL',sum(1 for s in L if not s.get('izleme')),[s['t'] for s in L[:6]])
