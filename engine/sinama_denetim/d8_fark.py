"""Sınanan 'canlı kural' ile uygulamadaki canlı kural arasındaki farklar, 3 tarama fazında (en düşük / orta / en yüksek)."""
import hizli as h, ortak as o, pandas as pd, numpy as np, sys
from wl_list import WL,KEYPF
u='u0'; E=h.Ev(u); K=pd.read_pickle('h_u0.pkl'); MU=set(WL)|set(KEYPF); O=h.olaylar(E,K,{k:h.CKS[k] for k in (h.KEY['2h'],h.KEY['2a'])}).set_index('rid')
K['form']=K.kaynak.str.contains('formasyon'); K['lik']=(K.dv20>=2e7)|K.t.isin(MU)
v=np.full(len(K),np.nan); pos=pd.Series(np.arange(len(K)),index=K.index)
for t,q in K.groupby('t'):
    d=E.D[t]; v[pos[q.index]]=(d.Volume/d.Volume.rolling(20).mean()).reindex(q.gun).to_numpy()
K['hk2']=np.nan_to_num(v); print('2a/2h seçim kaynağı'); sut=['t','gun','hk','hk2','dur','tp','rid','form']
V={'sınanan (rapordaki taban)':lambda K,L:(K,'hk'),'+ uygulamanın likidite tabanı (≥20M$, muaflar hariç)':lambda K,L:(K[K.lik],'hk'),
   '+ 2 ayda formasyon yok (uygulamadaki gibi)':lambda K,L:(K if L=='2h' else K[~K.form],'hk'),'+ hacim katı uygulamadaki tanımla':lambda K,L:(K,'hk2'),
   'üçü birlikte = uygulamadaki kural':lambda K,L:((K if L=='2h' else K[~K.form]).loc[lambda z:z.lik],'hk2')}
for L,s,r in (('2h',o.PM.sec_hafta,h.r2h),('2a',o.PM.sec_ay,h.r2a)):
    for ad,f in V.items():
        q=[];pay=[]
        for fz in (0,1,2):
            Y,key=f(K[K.faz==fz],L); S=s(Y[sut],key=key); pay.append(S.form.mean()); T=S.join(O[O.sec==h.KEY[L]].drop(columns='sec'),on='rid',how='inner'); T['sira']=T.groupby('gun').cumcount(); c=E.pf(T,r)[0]; q.append((h.ist(c,'2010-01-01','2026-12-31'),h.ist(c,'2017-01-01','2026-12-31'),int((T.gun>='2010').sum())))
        print(L,ad.ljust(56),'2010-26',[f'{x[0][0]:.1f}/{x[0][1]:.0f}' for x in q],'2017-26',[f'{x[1][0]:.1f}' for x in q],'seçilen',[x[2] for x in q],'formasyon payı',round(np.mean(pay),2))
