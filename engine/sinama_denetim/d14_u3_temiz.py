"""u3 (ayarda kullanılmamış hisseler) sonucu bozuk veri ya da çöp hisse yüzünden mi? Bozuk serileri (fiyat<=0 ya da bir günde >+%300) at; ayrıca o günkü büyüklük/oynaklık dilimlerine böl.
Olay ölçüsü: aynı dilimdeki, aynı gündeki ortalamaya göre fark. Portföy: canlı kurallar + rastgele giriş (aynı dilim)."""
import d4_turnuva as d4, d6_2040 as d6, hizli as h, ortak as o, pandas as pd, numpy as np, sys
u='u3'; E=h.Ev(u); X=pd.read_pickle('x_u3.pkl'); K=pd.read_pickle('h_u3.pkl')
koz=[]
for t in E.T:
    c=E.D[t].Close
    if (c<=0).any() or c.pct_change().max()>3 or (E.D[t][['Open','Low']]<=0).any().any(): koz.append(t)
print('bozuk seri',len(set(koz)&set(X.t.unique())),'/',X.t.nunique())
o1=[]
for t,q in X.groupby('t'):
    d=E.D[t]; o1.append(pd.DataFrame(dict(t=t,gun=q.gun.to_numpy(),dv=(d.Close*d.Volume).rolling(20).mean().reindex(q.gun).to_numpy(),atr=(o.TE.ind(d).ATR/d.Close).reindex(q.gun).to_numpy())))
B=pd.concat(o1); X=X.merge(B,on=['t','gun']); K=K.merge(B,on=['t','gun'],how='inner'); 
D={'ham':lambda z:z.dv>0,'temiz':lambda z:~z.t.isin(koz),'temiz, ≥100M$/gün':lambda z:~z.t.isin(koz)&(z.dv>=1e8),'temiz, ATR<%5':lambda z:~z.t.isin(koz)&(z.atr<.05),'temiz, ≥50M$ ve ATR<%5':lambda z:~z.t.isin(koz)&(z.dv>=5e7)&(z.atr<.05)}
S=['CANLI kurulum (tümü)','CANLI, günün en hacimli 3ü','Rastgele gün/hisse (negatif kontrol)','Momentum 12-1 ay, üst %10','RSI2<10, 200g üstü','EMA9 geri çekilme, trendde (Luk tarzı)','20g kırılım (hacimsiz de)','52 hafta zirvesi kırılımı']
R=[];P=[]
for ad,f in D.items():
    x=X[f(X)].copy(); x['Momentum 12-1 ay, üst %10']=x.groupby('gun').mom.rank(pct=True)>=.9; x['CANLI, günün en hacimli 3ü']=x.hk.groupby(x.gun).rank(ascending=False,method='first')<=3
    for s in S: R.append(dict(dilim=ad,hisse=x.t.nunique(),sinyal=s,**{f'{k}_{q}':v for k in d4.CIK for q,v in d4.olay(x,k,s,'2010-01-01','2026-12-31').items() if q in('fark','t','n')}))
    y=K[f(K)]; ol=h.olaylar(E,y,{k:h.CKS[k] for k in(h.KEY['2h'],h.KEY['2a'])}); q=dict(dilim=ad,hisse=y.t.nunique())
    for L,s,r in(('2h',o.PM.sec_hafta,h.r2h),('2a',o.PM.sec_ay,h.r2a)):
        T=s(y[['t','gun','hk','dur','tp','rid']]).join(ol[ol.sec==h.KEY[L]].drop(columns='sec').set_index('rid'),on='rid',how='inner'); T['sira']=T.groupby('gun').cumcount(); c,_,TT=E.pf(T,r); z=h.ist(c,'2010-01-01','2026-12-31'); q[L]=round(z[0],1); q[L+'_dd']=round(z[1],1); q[L+'_17']=round(h.ist(c,'2017-01-01','2026-12-31')[0],1); q[L+'_n']=int((TT.alindi==1).sum())
    W=x.assign(v=1.).pivot(index='gun',columns='t',values='v').reindex(index=E.g,columns=E.T).shift(1).to_numpy(); G=pd.DataFrame(E.KP).pct_change(fill_method=None).to_numpy(); m=pd.Series(np.nanmean(np.where(W==1,G,np.nan),axis=1),index=E.g).fillna(0).loc['2010-01-01':]; w=d6.olcu((1+m).cumprod(),None); q['EA altut']=round(w['yillik'],1); q['EA_dd']=round(w['dusus'],1); P.append(q)
R=pd.DataFrame(R); P=pd.DataFrame(P); print(P.to_string()); print(R.to_string()); R.to_csv('/tmp/sd/d14_olay.csv',index=False); P.to_csv('/tmp/sd/d14_portfoy.csv',index=False)
