"""binom_uret.py çıktısını OLCUT.md ölçütlerine göre değerlendirir. Çıktı: ekrana ve sonuclar/binom_*.csv."""
import os, numpy as np, pandas as pd
S=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'sonuclar'); RNG=np.random.default_rng(7); NB=4000
T=pd.read_csv(os.path.join(S,'binom_kayit.csv.gz'),parse_dates=['t','sinyal','kapanis','bitis']).sort_values(['t','coin']).reset_index(drop=True)
T['ay']=T.t.dt.to_period('M').astype(str); T['donem']=np.where(T.t.dt.year<=2021,'2018-21','2022-26'); AD={'haftalik':'2 hafta','aylik':'2 ay'}
def kume(ay,pay,g=(2.5,97.5)):
    """Ay kümeli yeniden örnekleme aralığı. pay: [(değer dizisi, maske)]; ilk ortalama eksi (varsa) ikinci ortalama."""
    kod,_=pd.factorize(ay); m=kod.max()+1; c=RNG.multinomial(m,np.ones(m)/m,NB); o=0
    for isr,(v,q) in zip((1,-1),pay): o=o+isr*(c@np.bincount(kod[q],v[q],m))/(c@np.bincount(kod[q],minlength=m))
    return np.nanpercentile(o,g)
def kume_auc(ay,p,y,nb=500):
    kod,_=pd.factorize(ay); L=[np.flatnonzero(kod==i) for i in range(kod.max()+1)]; o=[]
    for _ in range(nb): i=np.concatenate([L[j] for j in RNG.integers(0,len(L),len(L))]); o.append(auc(p[i],y[i]))
    return np.nanpercentile(o,(2.5,97.5))
def gecmis(d,y,az=30):
    """Her giriş için o güne kadar SÜRESİ DOLMUŞ kayıtların isabet oranı (ileri bilgi yok)."""
    b=d.bitis.values; yy=d[y].values; t=d.t.values; return np.array([yy[b<x].mean() if (b<x).sum()>=az else np.nan for x in t])
def lojit(p): p=np.clip(p,.005,.995); return np.log(p/(1-p))
def uydur(x,y):
    X=np.c_[np.ones(len(x)),x]; w=np.zeros(2)
    for _ in range(50):
        q=1/(1+np.exp(-X@w)); H=X.T@(X*(q*(1-q))[:,None])+np.eye(2)*1e-3; dw=np.linalg.solve(H,X.T@(y-q)-1e-3*w); w+=dw
        if abs(dw).max()<1e-8: break
    return w
def auc(p,y):
    r=pd.Series(p).rank().values; a=y.sum(); b=len(y)-a; return (r[y==1].sum()-a*(a+1)/2)/(a*b) if a and b else np.nan
K1=[];G=[]
for w in AD:
    for h in ('h1','h2'):
        d=T[T.w==w].copy(); d['y']=(d['y_'+h]==1).astype(float); d['taban']=gecmis(d,'y'); ana=(w,h) in (('haftalik','h1'),('aylik','h2'))
        d['e3']=np.nan
        for y in range(2019,2027):
            e=d[d.bitis<pd.Timestamp(y,1,1)]; m=d.t.dt.year==y
            if len(e)>=100: c=uydur(lojit(e['m0_'+h]),e.y.values); d.loc[m,'e3']=1/(1+np.exp(-(c[0]+c[1]*lojit(d.loc[m,'m0_'+h]))))
        for ad,k in (('M0','m0_'+h),('M1','m1_'+h),('E1 EWMA','e1_'+h),('E2 gerçek getiri','e2_'+h),('E3 düzeltilmiş','e3')):
            for dn in ('2018-21','2022-26','tümü'):
                x=d if dn=='tümü' else d[d.donem==dn]; x=x[x[k].notna()].copy(); p=x[k]
                q=pd.qcut(p.rank(method='first'),5,labels=False); g=x.groupby(q).agg(p=(k,'mean'),y=('y','mean'),n=('y','size'))
                r=dict(pencere=AD[w],hedef=h,ana=ana,model=ad,donem=dn,n=len(x),tahmin=p.mean()*100,gercek=x.y.mean()*100,sapma5=(g.p-g.y).abs().mean()*100,auc=auc(p.values,x.y.values))
                z=x[x.taban.notna()].copy(); z['f']=(z.taban-z.y)**2-(z[k]-z.y)**2; r['brier_kazanc']=z.f.mean()*1000
                if dn=='tümü': r['b_alt'],r['b_ust']=kume(z.ay,[(z.f.values,np.ones(len(z),bool))])*1000; r['auc_alt'],r['auc_ust']=kume_auc(x.ay,x[k].values,x.y.values)
                v=x[(p>=.55)&(p<.65)]; r['n60']=len(v); r['y60']=v.y.mean()*100 if len(v) else np.nan
                K1.append(r)
                if ad=='M0':
                    for i,b in g.iterrows(): G.append(dict(pencere=AD[w],hedef=h,donem=dn,grup=int(i)+1,n=int(b.n),tahmin=b.p*100,gercek=b.y*100))
        R=pd.concat([pd.DataFrame(dict(p=d[f'r{z}p_{h}'],y=(d[f'r{z}y_{h}']==1)*1.,don=d.donem)).dropna() for z in range(3)])
        for dn,x in R.groupby('don'): K1.append(dict(pencere=AD[w],hedef=h,ana=ana,model='RASTGELE giriş',donem=dn,n=len(x),tahmin=x.p.mean()*100,gercek=x.y.mean()*100,auc=auc(x.p.values,x.y.values)))
K1=pd.DataFrame(K1).round(2); K1.to_csv(S+'/binom_ihtimal.csv',index=False); pd.DataFrame(G).round(1).to_csv(S+'/binom_gruplar.csv',index=False)
K2=[]
for w in AD:
    a=T[(T.w==w)&T.btc50].copy().reset_index(drop=True)
    for ad,k in (('S1 M0 ihtimal','m0_h2'),('S2 M1 ihtimal','m1_h2'),('S3 M1 beklenen','ev1_h2')):
        tum=T[T.w==w]; tt=tum.t.values; kv=tum[k].values      # eşik: o günden ÖNCEKİ tüm kurulumların ortancası
        a['esik']=[np.median(kv[tt<x]) if (tt<x).sum()>=100 else np.nan for x in a.t.values]; b=a[a.esik.notna()].reset_index(drop=True); b['tut']=b[k]>=b.esik
        for olc,c in (('net %',100),('R',1)):
            v='net' if olc=='net %' else 'R'
            f=lambda s:(s.loc[s.tut,v].mean()-s.loc[~s.tut,v].mean())*c
            r=dict(pencere=AD[w],kural=ad,olcu=olc,n=len(b),tutulan_n=int(b.tut.sum()),hepsi=b[v].mean()*c,tutulan=b.loc[b.tut,v].mean()*c,elenen=b.loc[~b.tut,v].mean()*c,fark=f(b))
            for dn in ('2018-21','2022-26'): r['fark '+dn]=f(b[b.donem==dn]); r['tutulan '+dn]=b.loc[b.tut&(b.donem==dn),v].mean()*c
            r['alt99'],r['ust99']=kume(b.ay,[(b[v].values*c,b.tut.values),(b[v].values*c,~b.tut.values)],(.5,99.5)); K2.append(r)
    z=a[a.groupby('t').coin.transform('size')>=2]; rs=[]
    for t,g in z.groupby('t'):
        p=g.loc[g.m0_h2.idxmax()]; hh=g.loc[g.hacim_kat.fillna(0).idxmax()]; rs.append(dict(ay=p.ay,donem=p.donem,p=p.net*100,h=hh.net*100,o=g.net.mean()*100,pR=p.R,hR=hh.R))
    s=pd.DataFrame(rs); s['f']=s.p-s.h; l=kume(s.ay,[(s.f.values,np.ones(len(s),bool))],(.5,99.5))
    print('SIRALAMA',AD[w],'gün',len(s),'ihtimal 1.',s.p.mean().round(2),'hacim 1.',s.h.mean().round(2),'ortalama',s.o.mean().round(2),'R',s.pR.mean().round(3),s.hR.mean().round(3),'fark dönem',s.groupby('donem').f.mean().round(2).to_dict(),'%99',l.round(2))
K2=pd.DataFrame(K2).round(3); K2.to_csv(S+'/binom_eleme.csv',index=False)
pd.set_option('display.width',250,'display.max_columns',40,'display.max_rows',200)
print(K1.to_string()); print(pd.DataFrame(G).query("donem=='tümü'").round(1).to_string()); print(K2.to_string())
