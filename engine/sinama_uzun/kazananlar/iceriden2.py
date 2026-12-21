from iceriden import *
from kural import *
B,son=bayrak();U=pd.read_pickle(C+'U.pkl').merge(B,on=['cik','ay'],how='left');U[['kisi','top']]=U[['kisi','top']].fillna(0);U=U[U.ay<=son+pd.Timedelta(days=5)]
I1=(U.kisi>=2)&(U.top>=1e5);T=U[U.s36.notna()&(U.ay<='2023-11-30')].copy();T['kat']=T.s36.clip(upper=50);T['ke']=T.groupby(['ay','ko']).kat.transform('mean')
M=matris(yukle());ev=pd.Series({a:M.loc[a,[t for t in g.t if t in M]].mean() for a,g in U.groupby('ay')})
sp=pd.read_csv('portfoy_aylik.csv',index_col=0,parse_dates=True).SPY
for k,m in(('D7+I1',U.D7&I1),('fs2>=.8+I1',(U.fs2>=.8)&I1)):
    q=T[m[T.index]];top=q.groupby('t').kat.sum().sort_values(ascending=False)
    print(k,'ayda',round(len(q)/q.ay.nunique(),1),top.head(6).round(0).to_dict())
    for n in(3,5,10): z=q[~q.t.isin(top.index[:n])];print('  ilk',n,'haric %.2f es %.2f'%(z.kat.mean(),z.ke.mean()))
    r=portfoy(U[m].groupby('ay').t.apply(list).to_dict(),M.loc[:'2026-11-30'],36).loc['2011-07':'2026-11'];o=ozet(r,ev.reindex(r.index).fillna(0) if 0 else pd.read_csv('portfoy_aylik.csv',index_col=0,parse_dates=True).evren);print('  yil %.1f dusus %.0f t evren %.2f t SPY %.2f'%(o['yil']*100,o['dusus']*100,o['t'],nw((r-sp).dropna())))
    # rastgele ayni tabandan (alim sarti olmadan) ayni sayida: I1'in katkisi
    base=T[(T.D7 if k[0]=='D' else T.fs2>=.8)];gr={a:g.kat.values for a,g in base.groupby('ay')};c=q.ay.value_counts();rng=np.random.default_rng(2)
    p=[np.concatenate([rng.choice(gr[a],n,replace=False) for a,n in c.items()]).mean() for _ in range(2000)];print('  ayni kuraldan rastgele: medyan %.2f %%95 %.2f; gercek %.2f ustunde %.3f'%(np.median(p),np.quantile(p,.95),q.kat.mean(),np.mean(np.array(p)<q.kat.mean())))
