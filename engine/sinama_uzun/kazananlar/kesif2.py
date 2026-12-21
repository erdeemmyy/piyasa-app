from ortak import *
X=yukle();U=X[X.uygun&X.g.notna()&~X.finans]
K=U[(U.ay>='2010-06-01')&(U.ay<='2013-12-31')&U.s36.notna()].copy()
K['oq']=np.ceil(K.groupby('ay').oyn.rank(pct=True)*5)
print('oynaklik dilimi'); print(K.groupby('oq')[['K5','K3','Y','s36']].mean().round(3))
H=K[K.oq>=4].copy(); H['L']=np.log(H.s36.clip(.02)); print('yuksek oynak',len(H),H.K5.mean(),H.K3.mean(),H.Y.mean(),H.L.mean())
R=[]
for f in OZ:
    x=H.dropna(subset=[f])
    if len(x)<2000 or x[f].nunique()<20: continue
    d=np.ceil(x.groupby('ay')[f].rank(pct=True)*4).clip(1,4)
    m=x.groupby(d)
    # ay ay Q4-Q1 log getiri farki, NW benzeri: ust uste 36 ay -> sirket kumeleme yerine yil ortalamalari
    z=x.assign(d=d).pivot_table(index='ay',columns='d',values='L'); z=z.reindex(columns=[1,2,3,4]); fark=(z[4]-z[1])
    R.append([f,len(x)/len(H)]+list((m.K3.mean()/x.K3.mean()).reindex([1,2,3,4]))+list((m.Y.mean()/x.Y.mean()).reindex([1,2,3,4]))+list(m.L.mean().reindex([1,2,3,4]))+[m.K5.mean().get(4,np.nan)/x.K5.mean(),m.K5.mean().get(1,np.nan)/x.K5.mean(),(fark>0).mean()])
R=pd.DataFrame(R,columns=['oz','kap','K1','K2','K3','K4','Y1','Y2','Y3','Y4','L1','L2','L3','L4','5x_4','5x_1','ay+'])
R['net']=(R.K4/R.Y4)/(R.K1/R.Y1); print(R.sort_values('net').round(2).to_string())
