"""Geçici: yeni BIST uzun vade kuralının (kalite skoru, kademe şartı yok) canlı veriyle çıkardığı liste."""
import os, sys, json, requests, numpy as np, pandas as pd, yfinance as yf
E=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,E); os.chdir(E)
import bist_fund, longterm_bist as LB
bist_fund.tv_duzelt()
S=requests.get('https://erdeemmyy.github.io/piyasa-app/data/bist/summary.json',timeout=60).json()
R=[r for r in S['rows'] if r.get('src')!='makro']; T=[r['t'] for r in R]
D=yf.download(T,period='14mo',auto_adjust=True,group_by='ticker',progress=False,threads=True)
Rl={}; FY={}
for r in R:
    t=r['t']
    try: d=D[t].dropna(subset=['Close'])
    except Exception: continue
    if len(d)<30 or float((d.Close*d.Volume).iloc[-20:].mean())<1e7: continue
    q=r.get('pattern')
    Rl[t]=dict(price=r['close'],fs=r.get('fs'),s200=float(d.Close.iloc[-200:].mean()) if len(d)>=200 else float('nan'),pats=[q] if q else [],buys=[tuple(x) for x in (r.get('buys') or [])],sells=[tuple(x) for x in (r.get('sells') or [])],cls=r.get('cls'),tscore=r.get('tscore') or 0,stop=r.get('stop') or 0,pattern=q)
    try:
        f=json.load(open(f'fundcache_bist/{t}.json'))
        if f.get('Y'): FY[t]=f['Y'][0]
    except Exception: pass
import bist_kaynak
AD=bist_kaynak.tv_evren()
for mod in ('yok','ayri','cekirdek'):
    LB.GYO_MOD=mod; LB.P=f'/tmp/lt_{mod}.json'
    try: os.remove(LB.P)
    except Exception: pass
    L,K=LB.update(Rl,FY,today='2026-12-13',force=True,ADLAR=AD)
    U=sorted(L['members'].items(),key=lambda x:-x[1]['kal_add'])
    print(f'MOD {mod}: {len(U)} hisse · GYO {sum(LB.gyo_mu(t,AD.get(t)) for t,_ in U)} :',[t[:-3]+('*' if LB.gyo_mu(t,AD.get(t)) else '') for t,_ in U])
L,K=L,K
print('likit:',len(Rl),'· kalite hesaplanan:',len(K),'· en iyi %20:',sum(1 for v in K.values() if v[1]>=0.8))
print('LİSTE',len(L['members']),':',[(t,m['kal_add'],Rl[t]['cls']) for t,m in sorted(L['members'].items(),key=lambda x:-x[1]['kal_add'])])
top=[t for t,v in K.items() if v[1]>=0.8 and t not in L['members']]
print('en iyi %20 olup trend/formasyona takılan:',len(top),top[:30])
print('GYO çekirdek sıraları:',sorted([(t[:-3],round(K[t][1],2),K[t][2]) for t in K if LB.gyo_mu(t,AD.get(t))],key=lambda x:-x[1]))
for t,m in L['members'].items():
    if LB.gyo_mu(t,AD.get(t)): print(' ',t,m['why'])
