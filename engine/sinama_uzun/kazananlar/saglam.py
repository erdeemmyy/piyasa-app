from kural import *
import indir,sys
X=yukle();U=evren(X);U=U[(U.ay>='2010-06-01')]
ev=(U.pd-U.netn.fillna(0)).where(U.usd==1);U['re']=(ev/U.rev).groupby(U.ay).rank(pct=True,ascending=False);U['rg']=U.groupby('ay').gq.rank(pct=True);U['fs2']=(U.re+U.rg)/2
U['ko']=np.ceil(U.groupby('ay').oyn.rank(pct=True).fillna(.5)*10)
def D7(U,d=-.5,c=.5,g=.15,s=.10): return (U.z5y<=d)&(U.re>=c)&(U.gq>=g)&~(U.seyr>s)
U['D7']=D7(U);k5=U.fs2.groupby(U.ay).rank(ascending=False,method='first')<=20
print('--- TAZE'); 
for a,b,f,ad in(('2023-12-01','2024-11-30','s24','24ay'),('2024-12-01','2025-11-30','s12','12ay')):
    v=U[(U.ay>=a)&(U.ay<=b)&U[f].notna()];e=v.groupby(['ay','ko'])[f].mean()
    for k,m in(('evren',v.D7|True),('D7',v.D7),('K5',k5[v.index])):
        q=v[m];x=q[f].clip(upper=50);es=e.reindex(pd.MultiIndex.from_frame(q[['ay','ko']])).mean()
        print(ad,k,len(q),q.t.nunique(),'ort %.2f es-oynak %.2f med %.2f >=2x %.1f%% >=3x %.1f%% yari %.1f%%'%(x.mean(),es,x.median(),(x>=2).mean()*100,(x>=3).mean()*100,(x<=.5).mean()*100))
T=U[U.s36.notna()&(U.ay<='2023-11-30')].copy();T['kat']=T.s36.clip(upper=50)
e=T.groupby(['ay','ko'])[['kat','K3','K5','Y']].transform('mean');T[['ke','k3e','k5e','ye']]=e
print('--- ESIK');
for n,kw in(('taban',{}),('-40',{'d':-.4}),('-60',{'d':-.6}),('ucuz .4',{'c':.4}),('ucuz .6',{'c':.6}),('buy 10',{'g':.1}),('buy 20',{'g':.2}),('buy 25',{'g':.25}),('sul 5',{'s':.05}),('sul 20',{'s':.2})):
    q=T[D7(T,**kw)];print(n.ljust(8),len(q),q.t.nunique(),'5x %.1f 3x %.1f yari %.1f med %.2f ort %.2f es %.2f'%(q.K5.mean()*100,q.K3.mean()*100,q.Y.mean()*100,q.s36.median(),q.kat.mean(),q.ke.mean()))
q=T[T.D7]
top=q.groupby('t').kat.sum().sort_values(ascending=False);print('en cok katki',top.head(8).round(0).to_dict())
for n in(3,5,10): z=q[~q.t.isin(top.index[:n])];print('ilk',n,'haric ort %.2f es %.2f 5x %.1f 3x %.1f'%(z.kat.mean(),z.ke.mean(),z.K5.mean()*100,z.K3.mean()*100))
print('yil',q.groupby(q.ay.dt.year).agg(n=('t','size'),kat=('kat','mean'),es=('ke','mean'),x5=('K5','mean'),y=('Y','mean'),med=('kat','median')).round(2).to_string())
rng=np.random.default_rng(3);
for ad,qq in(('D7',q),('K5',T[k5[T.index]]),('D7 yazilim haric',q[~q.yazilim])):
    g=[(z.kat.sum(),z.ke.sum(),len(z)) for _,z in qq.groupby('t')];g=np.array(g);b=[]
    for _ in range(5000):
        i=rng.integers(0,len(g),len(g));s=g[i].sum(0);b.append((s[0]-s[1])/s[2])
    print(ad,len(qq),'fark %.2f  %%95 [%.2f %.2f] p(<=0) %.3f'%((qq.kat-qq.ke).mean(),*np.quantile(b,[.025,.975]),np.mean(np.array(b)<=0)),'ort %.2f 5x %.1f 3x %.1f Y %.1f'%(qq.kat.mean(),qq.K5.mean()*100,qq.K3.mean()*100,qq.Y.mean()*100))
print('D7 kazananlar',q[q.K5==1].groupby('t').agg(ilk=('ay','min'),n=('ay','size'),kat=('s36','max')).round(1).T.to_string())
print('--- ORNEKLER');
for t in 'MU SNDK NBIS IREN RKLB PLTR AAPL AMD NVDA'.split():
    z=X[(X.t==t)&(X.ay>='2021-06-01')].merge(U[['t','ay','re','fs2','D7']],on=['t','ay'],how='left')
    w=z[z.D7==True];print(t,'D7 aylari',[str(x)[:7] for x in w.ay],'| fs2 ust20',[str(x)[:7] for x in U[(U.t==t)&k5&(U.ay>='2021-06-01')].ay])
B=U[U.ay==U.ay.max()];print(B.ay.max(),'bugun D7');c=['t','pd','sic','z5y','gq','ivme','re','fs2','fm','d_fmq','bm','seyr','netn','ort40','r12','oyn','oq'];print(B[B.D7].sort_values('fs2',ascending=False)[[x for x in c if x in B]].round(2).to_string())
U.to_pickle(C+'U.pkl')
