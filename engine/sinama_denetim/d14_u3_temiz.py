"""u3b (ayarda kullanılmamış hisseler, onar_u3.py): canlı kural bu grupta ne yapıyor? HİÇBİR hisse geçmişten silinmez.
"o gün bilinen" dilimi: ≤0 fiyat ya da +%300 gün görülen hisse yalnız o günden SONRA elenir. Büyüklük/oynaklık dilimleri zaten o günkü değerle.
Olay ölçüsü: aynı dilimdeki, aynı gündeki ortalamaya göre fark. Portföy: canlı kurallar üç tarama fazında ayrı ayrı."""
import d4_turnuva as d4, d6_2040 as d6, hizli as h, ortak as o, pandas as pd, numpy as np, sys
u='u3b'; E=h.Ev(u); X=pd.read_pickle('x_u3b.pkl'); K=pd.read_pickle('h_u3b.pkl'); B0=pd.read_pickle(o.VER+'/bilinen.pkl')
ILK=pd.Series({t:B0.get(t,pd.Timestamp('2100-01-01')) for t in E.T}); K['rid']=np.arange(len(K)); temiz=lambda z:z.gun<z.t.map(ILK)
print('o güne kadar bilinen bozukluk/sıçrama yüzünden elenen olay payı',round(1-temiz(X).mean(),3),'hisse',X.t.nunique())
o1=[]
for t,q in X.groupby('t'):
    d=E.D[t]; o1.append(pd.DataFrame(dict(t=t,gun=q.gun.to_numpy(),dv=(d.Close*d.Volume).rolling(20).mean().reindex(q.gun).to_numpy(),atr=(o.TE.ind(d).ATR/d.Close).reindex(q.gun).to_numpy())))
B=pd.concat(o1); X=X.merge(B,on=['t','gun']); K=K.merge(B,on=['t','gun'],how='inner'); 
D={'onarılmış, eleme yok':lambda z:z.dv>0,'o gün bilinenle':temiz,'o gün bilinenle, ≥100M$':lambda z:temiz(z)&(z.dv>=1e8),'o gün bilinenle, ATR<%5':lambda z:temiz(z)&(z.atr<.05),'o gün bilinenle, ≥50M$ ve ATR<%5':lambda z:temiz(z)&(z.dv>=5e7)&(z.atr<.05)}
S=['CANLI kurulum (tümü)','CANLI, günün en hacimli 3ü','Rastgele gün/hisse (negatif kontrol)','Momentum 12-1 ay, üst %10','RSI2<10, 200g üstü','EMA9 geri çekilme, trendde (Luk tarzı)','20g kırılım (hacimsiz de)','52 hafta zirvesi kırılımı']
R=[];P=[]
for ad,f in D.items():
    x=X[f(X)].copy(); x['Momentum 12-1 ay, üst %10']=x.groupby('gun').mom.rank(pct=True)>=.9; x['CANLI, günün en hacimli 3ü']=x.hk.groupby(x.gun).rank(ascending=False,method='first')<=3
    for s in S: R.append(dict(dilim=ad,hisse=x.t.nunique(),sinyal=s,**{f'{k}_{q}':v for k in d4.CIK for q,v in d4.olay(x,k,s,'2010-01-01','2026-12-31').items() if q in('fark','t','n')}))
    y=K[f(K)]; ol=h.olaylar(E,y,{k:h.CKS[k] for k in(h.KEY['2h'],h.KEY['2a'])}); q=dict(dilim=ad,hisse=y.t.nunique())
    for L,s,r in(('2h',o.PM.sec_hafta,h.r2h),('2a',o.PM.sec_ay,h.r2a)):
        for fz in range(3):
            T=s(y[y.faz==fz][['t','gun','hk','dur','tp','rid']]).join(ol[ol.sec==h.KEY[L]].drop(columns='sec').set_index('rid'),on='rid',how='inner'); T['sira']=T.groupby('gun').cumcount(); c,_,TT=E.pf(T,r); z=h.ist(c,'2010-01-01','2026-12-31'); q[f'{L}_f{fz}']=round(z[0],1); q[f'{L}_dd{fz}']=round(z[1],1); q[f'{L}_n{fz}']=int((TT.alindi==1).sum())
        q[L+'_ort']=round(np.mean([q[f'{L}_f{k}'] for k in range(3)]),1)
    W=x.assign(v=1.).pivot(index='gun',columns='t',values='v').reindex(index=E.g,columns=E.T).shift(1).to_numpy(); G=pd.DataFrame(E.KP).pct_change(fill_method=None).to_numpy(); m=pd.Series(np.nanmean(np.where(W==1,G,np.nan),axis=1),index=E.g).fillna(0).loc['2010-01-01':]; w=d6.olcu((1+m).cumprod(),None); q['EA altut']=round(w['yillik'],1); q['EA_dd']=round(w['dusus'],1); P.append(q)
R=pd.DataFrame(R); P=pd.DataFrame(P); print(P.to_string()); print(R.to_string()); R.to_csv('/tmp/sd/d14_olay.csv',index=False); P.to_csv('/tmp/sd/d14_portfoy.csv',index=False)
