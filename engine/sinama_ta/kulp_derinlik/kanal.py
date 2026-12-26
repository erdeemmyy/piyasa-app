import pickle,numpy as np,pandas as pd,glob
D=pickle.load(open('dmax.pkl','rb')); spy=D['SPY']['Close']
G=[];Hf=[]
for f in sorted(glob.glob('ktar_[0-3].pkl')):
    g,h=pickle.load(open(f,'rb')); G+=g; Hf+=h
def ileri(ev):
    rows=[]
    for e in ev:
        d=D[e['t']]; i=d.index.get_indexer([pd.Timestamp(e['tarih'])])[0]
        if i<0 or i+120>=len(d): continue
        C=d['Close'].to_numpy(float); L=d['Low'].to_numpy(float); c0=C[i]
        si=spy.index.get_indexer([d.index[i]])[0]
        if si<0 or si+120>=len(spy): continue
        S=spy.to_numpy(float)
        r={f'r{h}':C[i+h]/c0-1 for h in (20,60,120)}
        r.update({f'x{h}':C[i+h]/c0-S[si+h]/S[si] for h in (20,60,120)})
        r['sert']=np.max(C[i+1:i+61])/c0-1>=0.25; r['sahte']=np.min(C[i+1:i+21])<0.95*e['K']; r['mdd']=np.min(L[i+1:i+61])/c0-1
        r.update(e); r['i']=i; rows.append(r)
    df=pd.DataFrame(rows).sort_values(['t','tarih'])
    keep=[];last={}
    for k,row in df.iterrows():
        if row.t in last and row.i-last[row.t]<20: continue
        last[row.t]=row.i; keep.append(k)
    return df.loc[keep]
def grp(df):
    b=pd.cut(df.kd,[-1,0.25,0.5,0.65,0.8,9],labels=['<25','25-50','50-65','65-80','>80'])
    return np.where(df.kulp,b.astype(str),'kulpsuz')
def tcl(x,dates):
    m=pd.Series(x.values,index=pd.to_datetime(dates.values)).groupby(pd.Grouper(freq='ME')).mean().dropna()
    return m.mean()/ (m.std(ddof=1)/np.sqrt(len(m))) if len(m)>2 else np.nan
def tablo(df,ad):
    df=df.copy(); df['g']=grp(df)
    print(f'\n=== {ad}: {len(df)} kırılım, {df.t.nunique()} hisse, {df.tarih.min().date()}..{df.tarih.max().date()}')
    print(f"{'grup':8}{'n':>5}{'r20':>7}{'r60':>7}{'r120':>7}{'x60':>7}{'t60':>6}{'x120':>7}{'med60':>7}{'sert%':>7}{'sahte%':>7}{'mdd':>7}")
    for g in ['kulpsuz','<25','25-50','50-65','65-80','>80','TÜMÜ']:
        s=df if g=='TÜMÜ' else df[df.g==g]
        if len(s)==0: continue
        print(f"{g:8}{len(s):5}{s.r20.mean()*100:7.1f}{s.r60.mean()*100:7.1f}{s.r120.mean()*100:7.1f}{s.x60.mean()*100:7.1f}{tcl(s.x60,s.tarih):6.1f}{s.x120.mean()*100:7.1f}{s.x60.median()*100:7.1f}{s.sert.mean()*100:7.1f}{s.sahte.mean()*100:7.1f}{s.mdd.mean()*100:7.1f}")
    return df
pd.set_option('display.width',200)
out={}
for ad,ev in (('GÜNLÜK',G),('HAFTALIK',Hf)):
    df=tablo(ileri(ev),ad); out[ad]=df
    df['der_g']=np.where(df.kulp&(df.kd>0.5),'derin>50','diger')
    for p,(a,b) in {'1990-2004':('1985','2004-12-31'),'2005-2014':('2005','2014-12-31'),'2015-2026':('2015','2027')}.items():
        s=df[(df.tarih>=a)&(df.tarih<=b)]
        z=s.groupby('der_g').agg(n=('x60','size'),x60=('x60','mean'),sert=('sert','mean'),sahte=('sahte','mean'))
        print(p, z.round(3).to_dict('index'))
    k=df[df.kulp]
    print('kulplu içinde korelasyon kd ile: x60 %.3f  sert %.3f  sahte %.3f'%(k.kd.corr(k.x60),k.kd.corr(k.sert.astype(float)),k.kd.corr(k.sahte.astype(float))))
    for c,lab in (('vk','kulp hacmi/fincan hacmi'),('gen','fincan süresi (mum)'),('klen','kulp süresi (mum)'),('vb','kırılım günü hacmi/20 mum ort.'),('der','fincan derinliği')):
        q=pd.qcut(df[c],3,labels=['düşük','orta','yüksek'],duplicates='drop')
        z=df.groupby(q,observed=True).agg(n=('x60','size'),x60=('x60','mean'),sert=('sert','mean'),sahte=('sahte','mean'))
        print(lab, {k_:(int(v['n']),round(v['x60']*100,1),round(v['sert']*100,1),round(v['sahte']*100,1)) for k_,v in z.to_dict('index').items()})
pickle.dump(out,open('kanal.pkl','wb'))
