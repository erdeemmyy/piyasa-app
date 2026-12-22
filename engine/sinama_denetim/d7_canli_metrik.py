"""Canlı kurallar, 20/40 ile aynı ölçü ve aynı likidite tabanı; ayrıca aynı tesisat (10 eşit parça) ile."""
import d6_2040 as d6, hizli as h, ortak as o, pandas as pd, numpy as np, sys
u=sys.argv[1]; E=h.Ev(u); K=pd.read_pickle(f'h_{u}.pkl'); K=K[(K.faz==0)]
if u=='u2': K=K[K.uye]
sut=['t','gun','hk','dur','tp','rid']; O=h.olaylar(E,K,{k:h.CKS[k] for k in (h.KEY['2h'],h.KEY['2a'])}); S=[]
for lik in (0,2e7):
    Y=K[(K.dv20>=lik)][sut]
    for L,s,r in (('2h',o.PM.sec_hafta,h.r2h),('2a',o.PM.sec_ay,h.r2a)):
        T=s(Y).join(O[O.sec==h.KEY[L]].drop(columns='sec').set_index('rid'),on='rid',how='inner'); T['sira']=T.groupby('gun').cumcount()
        yari=T.h1_f.notna(); T['r']=np.where(yari,(T.h1_f.astype(float)+T.cikis_f)/2,T.cikis_f)/T.giris_f*(.999/1.001)-1
        for yuva in (0,10):
            c,a,TT=E.pf(T,r,yuva=yuva); al=TT[(TT.alindi==1)&(TT.giris_t>='2010-01-01')]; q=d6.olcu(c,al.r); k=al.groupby('t').kar.sum().sort_values(); q['ilk5_hisse_pay']=100*k[-5:].sum()/k.sum(); q['yillik_2017']=h.ist(c,'2017-01-01','2026-12-31')[0]
            S.append(pd.Series(q,name=f"{u} canlı {L} {'≥20M$' if lik else 'sınırsız'} {'10 eşit parça' if yuva else 'canlı boyut'}"))
print(pd.DataFrame(S).round(2).to_string()); pd.DataFrame(S).to_csv(f'd7_{u}.csv')
