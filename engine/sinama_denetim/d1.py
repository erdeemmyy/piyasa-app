import hizli as h, ortak as o, pandas as pd, numpy as np, time
E=h.Ev('u0'); CH=pd.read_csv(o.HER+'canli_havuz.csv.gz',parse_dates=['gun']); CH=CH[CH.t.isin(E.ti)&(CH.gun>='1996-01-02')].reset_index(drop=True); CH['rid']=np.arange(len(CH))
t0=time.time(); O=h.olaylar(E,CH); print('olay',len(O),time.time()-t0); pd.to_pickle((CH,O),'ch_u0.pkl')
kap={t:E.D[t].Close.to_dict() for t in CH.t.unique()}; irx=pd.Series(E.ir,index=E.g).to_dict()
sut=['t','gun','kaynak','hk','dur','tp','rid']
for L,s,r in (('2h',o.PM.sec_hafta,h.r2h),('2a',o.PM.sec_ay,h.r2a)):
    S=s(CH[sut]); T=S.merge(O[O.sec==h.KEY[L]].drop(columns='sec'),on='rid'); T['sira']=T.groupby('gun').cumcount()
    c,a,TT=h.E_pf(E,T,r) if hasattr(h,'E_pf') else E.pf(T,r); t0=time.time()
    c2,df,a2=o.PM.portfoy(T,r,kap,0.002,True,irx,E.g)
    print(L,h.ist(c,'2010-01-01','2026-12-31'),h.ist(c2,'2010-01-01','2026-12-31'),a,a2,'en büyük fark',float((c/c2-1).abs().max()),time.time()-t0,'tüm',h.ist(c,'1996-01-01','2026-12-31'))
