"""Sahte piyasa (beklenen getirisi 0): canlı kural burada maliyetsiz ~0, maliyetle yalnız maliyet kadar eksi çıkmalı. Kapı (SPY 200/50) aynı, faiz yok."""
import d6_2040 as d6, hizli as h, ortak as o, pandas as pd, numpy as np
E=h.Ev('sen'); K=pd.read_pickle('h_sen.pkl'); print('kurulum',len(K),'hisse',K.t.nunique())
O=h.olaylar(E,K,{k:h.CKS[k] for k in(h.KEY['2h'],h.KEY['2a'])})
for L,s,r in(('2h',o.PM.sec_hafta,h.r2h),('2a',o.PM.sec_ay,h.r2a)):
    ok=O[O.sec==h.KEY[L]].drop(columns='sec').set_index('rid'); yari=ok.h1_f.notna(); g=pd.Series(np.where(yari,(ok.h1_f.astype(float)+ok.cikis_f)/2,ok.cikis_f)/ok.giris_f-1,index=ok.index); m=ok.index.map(K.set_index('rid').gun).to_period('M')
    a=g.groupby(m).agg(['sum','size']); mu=g.mean(); u=(a['sum']-mu*a['size']).to_numpy(); v=u@u+sum(2*(1-i/4)*(u[i:]@u[:-i]) for i in range(1,4)); print(L,'tüm kurulumlar, maliyetsiz işlem başına %',round(100*mu,3),'t',round(mu*len(g)/v**.5,2),'n',len(g),'maliyetli',round(100*(mu-.002),3))
    y=[]
    for n in range(-1,100):
        Y=K[['t','gun','hk','dur','tp','rid']].assign(k2=lambda z:z.hk if n<0 else np.random.default_rng(n).random(len(z))); T=s(Y,key='k2').join(ok,on='rid',how='inner'); T['sira']=T.groupby('gun').cumcount()
        y.append([h.ist(E.pf(T,r,mal=ml,faiz=False)[0],'2010-01-01','2026-12-31')[0] for ml in(0,.002)])
    y=np.array(y); print('  portföy yıllık % hacim sırası (maliyetsiz, maliyetli)',y[0].round(1),' 100 rastgele sıra ort',y[1:].mean(0).round(2),'5-95',np.percentile(y[1:],[5,95],axis=0).round(1).tolist())
print('evren eşit ağırlık yıllık %',round(100*252*np.nanmean(pd.DataFrame(E.KP).pct_change().loc[500:].to_numpy()),2))
