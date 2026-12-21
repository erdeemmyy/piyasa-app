from kural import *
from sklearn.linear_model import LogisticRegression
X=yukle();U=evren(X);U=U[(U.ay>='2010-06-01')&(U.ay<='2016-11-30')]
K=U[(U.ay<='2013-12-31')&U.s36.notna()]
r=siralar(K)-.5
# disarida birakma: 2010-11->2012-13 ve tersi, C secimi
from sklearn.metrics import roc_auc_score
y=K.K3.astype(int);e=K.ay<='2012-03-31'
for c in (.0003,.001,.003,.01,.1):
    a=[]
    for tr,te in((e,~e),(~e,e)):
        m=LogisticRegression(C=c,max_iter=500).fit(r[LOJ][tr],y[tr]);p=m.predict_proba(r[LOJ][te])[:,1];a.append(roc_auc_score(y[te],p))
    print(c,np.round(a,3))
m=LogisticRegression(C=.001,max_iter=500).fit(r[LOJ],y); joblib.dump(m,'loj.joblib')
print(pd.Series(m.coef_[0],LOJ).sort_values().round(2).to_string())
S=skorlar(U,m);M=matris(X[X.ay<='2016-11-30']); ev=pd.Series({a:M.loc[a,[t for t in g.t if t in M]].mean() for a,g in U.groupby('ay')})
print('taban',K[['K5','K3','Y']].mean().round(4).to_dict())
for k in S:
    q=ustN(K,S[k][K.index],20); 
    print(k,'5x %.1f 3x %.1f yari %.1f med %.2f ort %.2f'%(q.K5.mean()*100,q.K3.mean()*100,q.Y.mean()*100,q.s36.median(),q.s36.mean()))
    for tut in (12,36):
        z=ustN(U,S[k],20); sec=z.groupby('ay').t.apply(list).to_dict(); print('   tut',tut,{a:round(b,3) for a,b in ozet(portfoy(sec,M,tut),ev).items()})
