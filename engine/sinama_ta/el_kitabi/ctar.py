import sys,pickle,numpy as np,pandas as pd
sys.path.insert(0,'/home/user/piyasa-app/engine'); import ts_formasyon as F
part,np_=int(sys.argv[1]),int(sys.argv[2])
D=pickle.load(open('engine/sinama_ta/kulp_derinlik/dmax.pkl','rb')); T=sorted(t for t in D if t!='SPY')[part::np_]
def arr(df):
    O,H,L,C=(df[k].to_numpy(float) for k in ('Open','High','Low','Close'))
    pc=np.r_[C[0],C[:-1]]; tr=np.maximum(H-L,np.maximum(np.abs(H-pc),np.abs(L-pc)))
    return dict(O=O,H=H,L=L,C=C,ATR=pd.Series(tr).ewm(alpha=1/14,adjust=False).mean().to_numpy())
out=[]
for t in T:
    d=D[t]; d=d[d.index>='1993-01-01']
    if len(d)<400: continue
    A=arr(d); C=A['C']; n=len(C)
    for j in range(300,n):
        up=C[j]>np.max(C[j-10:j]); dn=C[j]<np.min(C[j-10:j])
        if not (up or dn): continue
        s=j+1-300; S={k:v[s:j+1] for k,v in A.items()}
        try: R=F._cift(S, not up)
        except Exception: continue
        for f in R:
            if f['durum']=='kırılım' and f['gun']==299: out.append((t,d.index[j],f['ad'],j))
pickle.dump(out,open(f'engine/sinama_ta/el_kitabi/ctar_{part}.pkl','wb')); print(part,len(out))
