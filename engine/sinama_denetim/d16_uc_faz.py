"""Canlı kurallar üç hisse grubunda, üç tarama fazında ayrı ayrı (2010-2026). Likidite her grupta aynı: 20 g ort. ≥20 M$, muafiyet yok. u0'da uygulamadaki kural için d8'e bakın."""
import hizli as h, ortak as o, pandas as pd, numpy as np, sys
S=[]
for u in sys.argv[1:]:
    E=h.Ev(u); K=pd.read_pickle(f'h_{u}.pkl')
    if u=='u2': K=pd.concat([K[K.faz==0],pd.read_pickle('h_u2_f12.pkl')]); K=K[K.uye]
    K=K[(K.dv20>=2e7)&(K.gun>='2009-12-01')].reset_index(drop=True); K['rid']=np.arange(len(K)); O=h.olaylar(E,K,{k:h.CKS[k] for k in(h.KEY['2h'],h.KEY['2a'])})
    for L,s,r in(('2h',o.PM.sec_hafta,h.r2h),('2a',o.PM.sec_ay,h.r2a)):
        q=dict(evren=u,L=L)
        for f in range(3):
            T=s(K[K.faz==f][['t','gun','hk','dur','tp','rid']]).join(O[O.sec==h.KEY[L]].drop(columns='sec').set_index('rid'),on='rid',how='inner'); T['sira']=T.groupby('gun').cumcount(); c,_,TT=E.pf(T,r); z=h.ist(c,'2010-01-01','2026-12-31'); q[f'f{f}']=round(z[0],1); q[f'dd{f}']=round(z[1],1); q[f'n{f}']=int((TT.alindi==1).sum())
        q['ort']=round(np.mean([q[f'f{k}'] for k in range(3)]),1); S.append(q)
S=pd.DataFrame(S); print(S.to_string()); S.to_csv('d16_uc_faz.csv',index=False)
