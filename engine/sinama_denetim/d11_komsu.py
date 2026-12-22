"""Komşu pencere: canlı kırılımın 20 günlük penceresi 15-40 arasında oynatılır (hacim > 1,3x, ortak geometri, hacim sırası, canlı tesisat, 3 tarama fazı)."""
import hizli as h, ortak as o, d4_turnuva as d4, pandas as pd, numpy as np, sys
u=sys.argv[1]; E=h.Ev(u); X=pd.read_pickle(f'x_{u}.pkl')[['t','gun']]; W=(15,18,20,22,25,30,40); R=[]
for t,q in X.groupby('t'):
    d=E.D[t]; dd=o.TE.ind(d); C=d.Close; vk=d.Volume/dd.VMA; f=pd.DataFrame({n:(C>d.High.rolling(n).max().shift(1))&(C>dd.EMA20)&(vk>1.3) for n in W}).reindex(q.gun)
    z=pd.DataFrame(dict(t=t,gun=q.gun.to_numpy(),ref=C.reindex(q.gun).to_numpy(),A=dd.ATR.reindex(q.gun).to_numpy(),hk=vk.reindex(q.gun).to_numpy(),**{f'w{n}':f[n].to_numpy() for n in W})); R.append(z[z[[f'w{n}' for n in W]].any(axis=1)])
B=pd.concat(R,ignore_index=True); B['rid']=np.arange(len(B)); B['stop']=B.ref-2*B.A; B['t1']=B.ref+3*B.A; B['t2']=B.ref+5*B.A; B=B[B.stop>0]; B['dur']=B.gun.map(o.dur_(E.spy)); B['tp']=B.gun.map(E.gi)
O=h.olaylar(E,B,{k:h.CKS[k] for k in (h.KEY['2h'],h.KEY['2a'])}); 
for L,s,r in (('2h',o.PM.sec_hafta,h.r2h),('2a',o.PM.sec_ay,h.r2a)):
    ok=O[O.sec==h.KEY[L]].drop(columns='sec').set_index('rid')
    for n in W:
        a=[]
        for fz in range(3):
            Y=B[B[f'w{n}']&(B.tp%3==fz)][['t','gun','hk','dur','tp','rid']]; T=s(Y).join(ok,on='rid',how='inner'); T['sira']=T.groupby('gun').cumcount(); a.append(h.ist(E.pf(T,r)[0],'2010-01-01','2026-12-31')[0])
        print(u,L,'pencere',n,'2010-26 üç faz',[round(float(x),1) for x in a],'ort',round(float(np.mean(a)),1))
