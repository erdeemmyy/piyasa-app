from ortak import *
from sklearn.linear_model import LogisticRegression
X=yukle();U=X[X.uygun&X.g.notna()&~X.finans].copy()
K=U[(U.ay>='2010-06-01')&(U.ay<='2013-12-31')&U.s36.notna()].copy()
rk=lambda f:K.groupby('ay')[f].rank(pct=True).fillna(.5)
r={f:rk(f) for f in OZ}
K['trend']=(r['dip52']+r['egim40']+r['z5y']+r['r12_1'])/4
K['hiz']=(r['gq']+r['ivme']+r['ivme4']+r['g3'])/4
K['marj']=(r['d_bmq']+r['d_fmq'])/2
K['arge']=r['rd_s'];K['para']=(r['hac_art']+r['yuk_hac'])/2;K['oy']=r['oyn']
S={'oynaklik':K.oy,'trend':K.trend,'hiz':K.hiz,'A oy+trend':K.oy+K.trend,'B oy+hiz':K.oy+K.hiz,'C oy+trend+hiz':K.oy+K.trend+K.hiz,
'D +arge':K.oy+K.trend+K.hiz+K.arge,'E +arge+marj+para':K.oy+K.trend+K.hiz+K.arge+.5*K.marj+.5*K.para,'F hiz+trend+arge+marj':K.hiz+K.trend+K.arge+K.marj,'G hiz+trend':K.hiz+K.trend}
S['H dongu']=(K.oy+r['ivme4']+r['egim40']+(1-r['rev_tepe']))
print('taban',K[['K5','K3','Y']].mean().round(4).to_dict(),'med',K.s36.median(),'ort',K.s36.mean())
for n in (20,50):
    for k,s in S.items():
        q=K[s.groupby(K.ay).rank(ascending=False,method='first')<=n]
        yt=[round(q[q.ay.dt.year==y].s36.mean()/K[K.ay.dt.year==y].s36.mean(),2) for y in(2011,2012,2013)]
        print(n,k.ljust(24),'5x %.1f%% 3x %.1f%% yari %.1f%% med %.2f ort %.2f log %.3f'%(q.K5.mean()*100,q.K3.mean()*100,q.Y.mean()*100,q.s36.median(),q.s36.mean(),np.log(q.s36.clip(.02)).mean()),yt,q[q.K3==1].t.nunique(),q.t.nunique())
