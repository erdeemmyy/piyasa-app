import pickle,glob,numpy as np,pandas as pd
D=pickle.load(open('engine/sinama_ta/kulp_derinlik/dmax.pkl','rb')); S=D['SPY']['Close']
ev=[]; [ev.extend(pickle.load(open(f,'rb'))) for f in glob.glob('engine/sinama_ta/el_kitabi/ctar_[0-3].pkl')]
def fw(t,i):
    d=D[t][D[t].index>='1993-01-01']; C=d.Close.to_numpy(float)
    if i+60>=len(C): return None
    s=S.reindex(d.index).ffill().to_numpy(float)
    return [C[i+h]/C[i]-s[i+h]/s[i] for h in (20,60)]+[np.min(d.Low.to_numpy(float)[i+1:i+61])/C[i]-1]
R=[]
for t,dt,ad,i in ev:
    f=fw(t,i)
    if f: R.append((ad,t,dt,*f))
df=pd.DataFrame(R,columns=['ad','t','tarih','x20','x60','mdd'])
# kontrol: aynı hisselerde 10 günlük kapanış zirvesi / dibi günleri (her 5.)
K=[]
rng=np.random.default_rng(0)
for t in df.t.unique():
    d=D[t][D[t].index>='1993-01-01']; C=d.Close.to_numpy(float); s=S.reindex(d.index).ffill().to_numpy(float); n=len(C)
    for j in range(300,n-61,3):
        up=C[j]>C[j-10:j].max(); dn=C[j]<C[j-10:j].min()
        if up or dn: K.append(('kontrol ↑10g zirve' if up else 'kontrol ↓10g dip',t,d.index[j],C[j+20]/C[j]-s[j+20]/s[j],C[j+60]/C[j]-s[j+60]/s[j],np.min(d.Low.to_numpy(float)[j+1:j+61])/C[j]-1))
df=pd.concat([df,pd.DataFrame(K,columns=df.columns)])
def tcl(g,c):
    m=g.groupby(pd.to_datetime(g.tarih).dt.to_period('M'))[c].mean(); return m.mean()/(m.std()/np.sqrt(len(m)))
o=df.groupby('ad').apply(lambda g: pd.Series(dict(n=len(g),x20=g.x20.mean()*100,x60=g.x60.mean()*100,t60=tcl(g,'x60'),med60=g.x60.median()*100,isabet60=(g.x60>0).mean()*100,mdd=g.mdd.mean()*100))).round(2)
print(o.to_string())
for p,(a,b) in {'1993-2004':('1990','2004-12-31'),'2005-2014':('2005','2014-12-31'),'2015-2026':('2015','2027')}.items():
    s_=df[(df.tarih>=a)&(df.tarih<=b)]; print(p,s_.groupby('ad').x60.agg(['size','mean']).round(3).to_dict('index'))
