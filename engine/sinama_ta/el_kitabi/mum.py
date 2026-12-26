import pickle,numpy as np,pandas as pd
D=pickle.load(open('engine/sinama_ta/kulp_derinlik/dmax.pkl','rb')); spy=D['SPY']['Close']
rows=[]
for t,d in D.items():
    if t=='SPY': continue
    d=d[d.index>='1993-02-01']
    if len(d)<300: continue
    o,h,l,c=(d[k].to_numpy(float) for k in ('Open','High','Low','Close')); n=len(c)
    s=spy.reindex(d.index).ffill().to_numpy(float)
    body=np.abs(c-o); rng=h-l+1e-12; lw=np.minimum(o,c)-l; uw=h-np.maximum(o,c)
    T=8; dnt=np.zeros(n,bool); upt=np.zeros(n,bool)
    dnt[T+1:]=c[T:-1]<c[:-T-1]; upt[T+1:]=c[T:-1]>c[:-T-1]
    pc,po=np.r_[np.nan,c[:-1]],np.r_[np.nan,o[:-1]]; pb=np.abs(pc-po); mid=(po+pc)/2
    ph,pl=np.r_[np.nan,h[:-1]],np.r_[np.nan,l[:-1]]
    P={}
    P['Yutan boğa']=(c>o)&(pc<po)&(o<=pc)&(c>=po)&(body>pb)&dnt
    P['Yutan ayı']=(c<o)&(pc>po)&(o>=pc)&(c<=po)&(body>pb)&upt
    P['Delen']=(pc<po)&(c>o)&(o<pc)&(c>mid)&(c<po)&dnt&~P['Yutan boğa']
    P['Kara bulut']=(pc>po)&(c<o)&(o>pc)&(c>po)&(c<mid)&upt&~P['Yutan ayı']
    ham=(body>0.03*rng)&(lw>=2*body)&(uw<=0.3*body+0.05*rng); inv=(body>0.03*rng)&(uw>=2*body)&(lw<=0.3*body+0.05*rng)
    P['Çekiç']=ham&dnt; P['Asılı adam']=ham&upt; P['Ters çekiç']=inv&dnt; P['Kayan yıldız']=inv&upt
    P['Doji (düşüş sonrası)']=(body<=0.07*rng)&dnt; P['Doji (yükseliş sonrası)']=(body<=0.07*rng)&upt
    two={'Yutan boğa','Yutan ayı','Delen','Kara bulut'}
    bull={'Yutan boğa':1,'Delen':1,'Çekiç':1,'Ters çekiç':1,'Yutan ayı':0,'Kara bulut':0,'Asılı adam':0,'Kayan yıldız':0,'Doji (düşüş sonrası)':1,'Doji (yükseliş sonrası)':0}
    for nm,m in P.items():
        for i in np.nonzero(m)[0]:
            if i<20 or i+24>=n: continue
            hi=max(h[i],h[i-1]) if nm in two else h[i]; lo=min(l[i],l[i-1]) if nm in two else l[i]
            cf=None
            for j in range(i+1,i+4):
                if (bull[nm] and c[j]>hi) or (not bull[nm] and c[j]<lo): cf=j; break
            for tip,e in (('teyitli',cf),('ham',i)):
                if e is None or e+20>=n: continue
                rows.append((nm,tip,t,d.index[e],c[e+5]/c[e]-s[e+5]/s[e],c[e+10]/c[e]-s[e+10]/s[e],c[e+20]/c[e]-s[e+20]/s[e]))
df=pd.DataFrame(rows,columns=['ad','tip','t','tarih','x5','x10','x20'])
# taban: aynı hisselerde rastgele gün ortalaması
base=[]
for t,d in D.items():
    if t=='SPY': continue
    d=d[d.index>='1993-02-01']; c=d.Close.to_numpy(float); s=spy.reindex(d.index).ffill().to_numpy(float)
    if len(c)<300: continue
    for h_ in (5,10,20): pass
    base.append(pd.DataFrame({'x10':c[10:]/c[:-10]-s[10:]/s[:-10]}).x10.iloc[::7].mean())
print('taban 10g SPY farkı (tüm günler) %.2f%%'%(np.nanmean(base)*100))
def tcl(g):
    m=g.groupby(pd.to_datetime(g.tarih).dt.to_period('M')).x10.mean(); return m.mean()/(m.std()/np.sqrt(len(m)))
out=df.groupby(['ad','tip']).apply(lambda g: pd.Series(dict(n=len(g),x5=g.x5.mean()*100,x10=g.x10.mean()*100,t10=tcl(g),x20=g.x20.mean()*100,isabet=(g.x10>0).mean()*100))).round(2)
print(out.to_string())
df.to_pickle('mum.pkl')
