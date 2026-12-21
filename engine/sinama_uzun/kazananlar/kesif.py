from ortak import *
X=yukle(); print(X.shape,X.t.nunique())
U=X[X.uygun]
b=U[U.s36.notna()&(U.ay<='2013-12-31')].groupby(U.ay[U.s36.notna()&(U.ay<='2013-12-31')].dt.year).agg(n=('t','size'),hisse=('t','nunique'),K5=('K5','mean'),K3=('K3','mean'),yari=('Y','mean'),med=('s36','median'),ort=('s36','mean'),temel=('g','count'))
print((b.assign(K5=b.K5*100,K3=b.K3*100,yari=b.yari*100)).round(2).to_string())
K=U[(U.ay>='2010-06-01')&(U.ay<='2013-12-31')&U.s36.notna()&U.g.notna()]
print('kesif',len(K),K.t.nunique(),'K5',K.K5.mean(),K[K.K5==1].t.nunique())
R=[]
for f in OZ:
    x=K[[f,'K5','K3','K1','Y','s36','ay','t']].dropna(subset=[f])
    if len(x)<3000: continue
    p=x.groupby('ay')[f].rank(pct=True); d=np.ceil(p*5).clip(1,5)
    m=x.groupby(d); k=m.K5.mean()/x.K5.mean()
    R.append([f,len(x)/len(K)]+list(k.reindex([1,2,3,4,5]))+list((m.K3.mean()/x.K3.mean()).reindex([1,5]))+list((m.Y.mean()/x.Y.mean()).reindex([1,5]))+list(m.s36.median().reindex([1,3,5]))+[x[(d==5)&(x.K5==1)].t.nunique(),x[(d==1)&(x.K5==1)].t.nunique()])
R=pd.DataFrame(R,columns=['oz','kap','L1','L2','L3','L4','L5','K3_1','K3_5','Y1','Y5','med1','med3','med5','sirket5','sirket1'])
print(R.round(2).to_string())
R.to_csv('kesif_dilim.csv',index=False)
