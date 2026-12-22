"""Gürültü ve güç: (1) canlı kuralın havuzundan rastgele %3 / %10 kurulum silinince yıllık getiri ne kadar oynuyor;
(2) sıra anahtarı hacim yerine rastgele: canlı kuralın kendisi plaseboyu geçiyor mu; (3) bilinen büyüklükte GERÇEK üstünlük enjekte edilince ölçüt yakalıyor mu."""
import hizli as h, ortak as o, pandas as pd, numpy as np, json, sys
from concurrent.futures import ProcessPoolExecutor
sut=['t','gun','hk','dur','tp','rid']; P={'ANA':('2010-01-01','2026-12-31'),'YAK':('2017-01-01','2026-12-31'),'ESK':('1996-01-01','2009-12-31')}
E=h.Ev('u0'); CH,O=pd.read_pickle('ch_u0.pkl'); OK={L:O[O.sec==h.KEY[L]].drop(columns='sec').set_index('rid') for L in ('2h','2a')}
def kos(Y,L,key='hk'):
    S=(o.PM.sec_hafta if L=='2h' else o.PM.sec_ay)(Y,key=key); T=S.join(OK[L],on='rid',how='inner'); T['sira']=T.groupby('gun').cumcount()
    return E.pf(T,h.r2h if L=='2h' else h.r2a)
def nwt(c,b,a,z):
    x=pd.concat([o.PM.aylik(c[(c.index>=a)&(c.index<=z)]),o.PM.aylik(b[(b.index>=a)&(b.index<=z)])],axis=1).dropna(); return o.PM.nwt(x.iloc[:,0]-x.iloc[:,1])
def is_(a):
    tur,L,s,par=a; r=np.random.default_rng(s); Y=CH[sut]
    if tur=='sil': c,_,_=kos(Y[r.random(len(Y))>par],L)
    elif tur=='rast': c,_,_=kos(Y.assign(k2=r.random(len(Y))),L,'k2')
    return tur,L,par,h.ist(c,*P['ANA'])[0],h.ist(c,*P['ANA'])[1],h.ist(c,*P['YAK'])[0],h.ist(c,*P['ESK'])[0],nwt(c,TB[L],*P['ANA'])
TB={L:kos(CH[sut],L)[0] for L in ('2h','2a')}
if __name__=='__main__':
    print({L:[h.ist(TB[L],*P[k]) for k in P] for L in TB})
    J=[('sil',L,s,p) for L in TB for p in (.03,.10) for s in range(100)]+[('rast',L,s,0) for L in TB for s in range(200)]
    with ProcessPoolExecutor(4) as ex: R=pd.DataFrame(list(ex.map(is_,J,chunksize=5)),columns=['tur','L','par','ana','dd','yak','esk','t'])
    R.to_pickle('d2.pkl')
    print(R.groupby(['L','tur','par'])[['ana','dd','yak','esk','t']].describe(percentiles=[.05,.5,.95]).T.unstack().round(1).loc[['ana','dd','yak','t']].T.to_string()[:5000])
    for L in TB:
        x=R[(R.L==L)&(R.tur=='rast')]; b=[h.ist(TB[L],*P[k])[0] for k in ('ANA','YAK','ESK')]
        print(L,'canlı',b,'rastgele sıra canlıdan iyi olan pay',[(x[c]>=v).mean() for c,v in zip(('ana','yak','esk'),b)],'canlı-rastgele t ort',-x.t.mean())
