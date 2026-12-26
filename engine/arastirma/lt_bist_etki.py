"""Geçici: BIST uzun vade veri düzeltmelerinin etkisi (hisse sayısı + dolar çevrimi). Canlı summary.json satırları + düzeltilmiş temel veri ile aday hunisi."""
import os, sys, json, shutil, collections, requests, numpy as np, pandas as pd, yfinance as yf
E=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,E); os.chdir(E)
import bist_fund
from wl_fund import fscore
S=requests.get('https://erdeemmyy.github.io/piyasa-app/data/bist/summary.json',timeout=60).json()
R=[r for r in S['rows'] if r.get('src')!='makro']; T=[r['t'] for r in R]
def fs_hepsi():
    o={}
    for t in T:
        try:
            f=json.load(open(f'fundcache_bist/{t}.json'))
            if f.get('yok'): continue
            f['Q']=pd.DataFrame(f.get('Q') or []); f['t']=t
            r=next(x for x in R if x['t']==t); s,fd=fscore(f,r['close']); o[t]=(None if s!=s else s,fd.get('yoy'))
        except Exception: pass
    return o
once=fs_hepsi(); bist_fund.tv_duzelt(); sonra=fs_hepsi()
D=yf.download(T,period='14mo',auto_adjust=True,group_by='ticker',progress=False,threads=True)
def huni(FS,ad):
    c=collections.Counter(); gec=[]; kademe_disi=[]
    for r in R:
        t=r['t']
        try: d=D[t].dropna(subset=['Close'])
        except Exception: c['veri yok']+=1; continue
        if len(d)<30 or float((d.Close*d.Volume).iloc[-20:].mean())<1e7: c['1 likidite']+=1; continue
        fs,y=FS.get(t,(None,None))
        if fs is None: c['2 temel veri yok']+=1; continue
        y=y if y is not None else r.get('yoy')
        if not (fs>=60 or (fs>=50 and y is not None and y==y and y>=20)): c['3 temel skor düşük']+=1; continue
        s200=float(d.Close.iloc[-200:].mean()) if len(d)>=200 else None
        if s200 is None or r['close']<0.85*s200: c['4 trend']+=1; continue
        q=r.get('pattern')
        if q and q.get('bull') is False and ('TAMAMLANDI' in q['name'] or 'KIRILDI' in q['name']): c['5 ayı formasyonu']+=1; continue
        bs=[x for x,_ in (r.get('buys') or [])]
        if not (r.get('cls')=='ALIM BÖLGESİNDE' or any(abs(r['close']/a-1)<=0.03 for a in bs) or (bs and r['close']<bs[0])) or not bs: c['6 alım kademesinde değil']+=1; kademe_disi.append((t,fs)); continue
        c['7 GEÇTİ']+=1; gec.append((t,fs,r.get('cls')))
    print(f'\n== {ad}:',dict(sorted(c.items()))); print('   geçenler',sorted(gec,key=lambda x:-x[1])); print('   yalnız kademe şartına takılanlar',len(kademe_disi),sorted(kademe_disi,key=lambda x:-x[1])[:25])
f1=[v[0] for v in once.values() if v[0] is not None]; f2=[v[0] for v in sonra.values() if v[0] is not None]
print('temel skor ≥60: önce',sum(x>=60 for x in f1),'/',len(f1),'· sonra',sum(x>=60 for x in f2),'/',len(f2))
for t in ('THYAO.IS','PGSUS.IS','BIMAS.IS','ASELS.IS','KCHOL.IS','AKBNK.IS','TUPRS.IS'): print(' ',t,'önce',once.get(t),'sonra',sonra.get(t))
huni(once,'ÖNCE (bugünkü veri)'); huni(sonra,'SONRA (hisse sayısı + dolar çevrimi düzeltildi)')
