import sys,numpy as np,pandas as pd
import os; sys.path.insert(0,sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
import ts_formasyon as F
def ornek(E,d,j):
    i=np.arange(0,101).astype(float)
    H=np.where(i<=50,71+29*((i-50)/50)**2,71+(E-71)*((i-50)/50)**2)
    x=[100,100+j,100+d]; y=[E,87,E]; ek=np.interp(np.arange(101,101+d),x,y)
    H=np.r_[H,ek]; L=H-1; C=H-0.5
    idx=pd.bdate_range('2025-01-02',periods=len(H))
    df=pd.DataFrame(dict(Open=C,High=H,Low=L,Close=C,Volume=1e6),index=idx)
    A=F.diziler(df); A['ATR']=np.full(len(H),2.0)
    return df,A,H
def olc(R,H):
    f=[r for r in R if r['tur']=='fincan']
    if not f: return None
    f=f[0]; ln=f['cizim']['lines']; g=[l for l in ln if l['width']==2.2]; k=[l for l in ln if l['width']==1.6]
    ge=g[-1]['p2']; o=dict(kulp=bool(k),ad=f['ad'])
    if k:
        ks=k[0]['p1']; ke=k[-1]['p2']
        o['kop']=abs(ks[1]-ge[1])/2.0 if ks[0]==ge[0] else abs(ks[1]-np.interp(ks[0],[p['p1'][0] for p in g]+[ge[0]],[p['p1'][1] for p in g]+[ge[1]]))/2.0
        o['xkop']=ks[0]-ge[0]
        o['son']=abs(ke[1]-H[int(ke[0])])/2.0
    return o
N=bul=ku=kop=son=0
for E in (95,100):
    for d in range(6,21):
        for j in range(1,d):
            df,A,H=ornek(E,d,j); N+=1
            o=olc(F.ts_fincan(A),H)
            if o is None: continue
            bul+=1; ku+=o['kulp']
            if o['kulp']:
                kop+=o['kop']>1; son+=o['son']>1
print(f'örnek {N}  fincan {bul}  kulp {ku}  kopukluk>1ATR {kop}  kulp sonu son yüksekten >1ATR {son}')
