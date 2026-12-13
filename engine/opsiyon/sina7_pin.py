# Vade günü fiyat sabitlenmesi (pinning) sınaması: 3. cuma kapanışları strike katlarına daha mı yakın? Girdi: /tmp/opsdata/raw_close.pkl + splits.pkl (yfinance auto_adjust=False, actions=True)
import pandas as pd,numpy as np
C=pd.read_pickle('/tmp/opsdata/raw_close.pkl');SP=pd.read_pickle('/tmp/opsdata/splits.pkl').reindex(C.index).fillna(0)
f=SP.replace(0,1)[::-1].cumprod()[::-1].shift(-1).fillna(1)  # sonraki bölünmelerin çarpımı
R=C*f; R.index=pd.to_datetime(R.index).tz_localize(None)
idx=R.index
fri=idx[idx.weekday==4]
def third(d):return d.weekday()==4 and 15<=d.day<=21
ex=[d for d in fri if third(d)]; nonex=[d for d in fri if not third(d)]
def nd(P,step):  # en yakın strike'a uzaklık / adım, [0,0.5]
    x=(P/step)%1; return np.minimum(x,1-x)
def stat(days,step,lo,hi):
    v=[]
    for d in days:
        p=R.loc[d]; p=p[(p>lo)&(p<hi)]; v+=list(nd(p,step))
    v=np.array(v);return v.mean(),(v<0.1).mean(),len(v)
for step,lo,hi in ((1,10,60),(2.5,25,120),(5,50,400),(10,150,1e9)):
    for nm,a,b in (('2015-20','2015','2020'),('2021-26','2021','2026')):
        e=[d for d in ex if a<=str(d.year)<=b];n=[d for d in nonex if a<=str(d.year)<=b]
        me,pe,ne=stat(e,step,lo,hi);mn,pn,nn=stat(n,step,lo,hi)
        print(f'adım {step} {nm}: vade cuma ort {me:.3f} yakın(<%10 adım) %{pe*100:.1f} n{ne} | diğer cuma ort {mn:.3f} yakın %{pn*100:.1f} n{nn}')
# Perşembe->Cuma strike'a yaklaşma
for step,lo,hi in ((2.5,25,120),(5,50,400)):
    for nm,days in (('vade',ex),('diger',nonex)):
        g=[]
        for d in days:
            i=idx.get_loc(d)
            if i==0:continue
            p0=R.iloc[i-1];p1=R.iloc[i];m=(p0>lo)&(p0<hi)
            K=np.round(p0[m]/step)*step; g+=list((abs(p1[m]-K)-abs(p0[m]-K))/p0[m]*100)
        g=np.array(g);g=g[np.isfinite(g)];print(f'adım {step} {nm}: Perş→Cuma en yakın strike uzaklık değişimi ort {g.mean():+.3f}% (n {len(g)})')
