"""Birleşik portföy (rehber madde 5): yarısı ETF kohortu (20/40 kırılım), yarısı hisse (canlı kural ya da 20/40 hisse); her yıl başı yarı yarıya dengeleme. 2010-2026."""
import d6_2040 as d6, hizli as h, ortak as o, pandas as pd, numpy as np, sys
u=sys.argv[1]; D=pd.read_pickle('etf.pkl'); EE=h.Ev('etf',dict(D)); EE.T=list(D); EE.ti={t:i for i,t in enumerate(EE.T)}; EE.KP=np.column_stack([D[t].Close.reindex(EE.g).to_numpy() for t in EE.T]).astype(float)
def med(E,X,n=10):   # tohumların günlük getiri ortalaması yerine ortanca getirili tohumun eğrisi
    L=[d6.portf(E,X,10,s)[0] for s in range(n)]; y=[d6.olcu(c,None)['yillik'] for c in L]; return L[int(np.argsort(y)[n//2])]
C={'ETF 40/20':med(EE,d6.islem(D,d6.ETF,40,20,None,True)),'ETF 20/40':med(EE,d6.islem(D,d6.ETF,20,40,None,True)),'SPY':D['SPY'].Close}
E=h.Ev(u); X0=pd.read_pickle(f'x_{u}.pkl')[['t','gun']]; T=sorted(X0.t.unique()); d6.EV={t:E.D[t].index.isin(q) for t,q in X0.groupby('t').gun}
for g,c in((40,20),(20,40)): C[f'Hisse {g}/{c}']=med(E,d6.islem(E.D,T,g,c,E.spy,False))
K=pd.read_pickle(f'h_{u}.pkl'); K=K[(K.faz==0)&((K.dv20>=2e7)|K.dv20.isna())]
if u=='u2': K=K[K.uye]
K=K[['t','gun','hk','dur','tp','rid']]; H0=pd.read_pickle(f'h_{u}.pkl'); O=h.olaylar(E,H0[H0.rid.isin(K.rid)],{k:h.CKS[k] for k in(h.KEY['2h'],h.KEY['2a'])})
for L,s,r in(('2h',o.PM.sec_hafta,h.r2h),('2a',o.PM.sec_ay,h.r2a)):
    Q=s(K).join(O[O.sec==h.KEY[L]].drop(columns='sec').set_index('rid'),on='rid',how='inner'); Q['sira']=Q.groupby('gun').cumcount(); C['Canlı '+L]=E.pf(Q,r)[0]
G=pd.DataFrame(C).loc['2010-01-01':].pct_change().fillna(0)
def yari(a,b):
    v=1.;z=[]
    for y,q in G.groupby(G.index.year):
        w=.5*(1+q[a]).cumprod()+.5*(1+q[b]).cumprod(); z.append(v*w); v*=w.iloc[-1]
    return pd.concat(z)
S=[pd.Series(d6.olcu((1+G[c]).cumprod(),None),name='tek: '+c) for c in G]
for e in('ETF 40/20','ETF 20/40'):
    for b in G:
        if b.startswith(('Canlı','Hisse')): S.append(pd.Series({**d6.olcu(yari(e,b),None),'korelasyon':G[e].corr(G[b])},name=f'yarı {e} + yarı {b}'))
S.append(pd.Series(d6.olcu(yari('Canlı 2h','Canlı 2a'),None)|{'korelasyon':G['Canlı 2h'].corr(G['Canlı 2a'])},name='yarı Canlı 2h + yarı Canlı 2a'))
S=pd.DataFrame(S); print(S.round(2).to_string()); S.to_csv(f'/tmp/sd/d13_{u}.csv')
