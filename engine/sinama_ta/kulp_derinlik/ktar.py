import sys,pickle,numpy as np,pandas as pd
sys.path.insert(0,'engine/sinama_ta/kulp_derinlik'); import varf, ts_formasyon as F
part,np_=int(sys.argv[1]),int(sys.argv[2])
D=pickle.load(open('dmax.pkl','rb')); T=sorted(t for t in D if t!='SPY')[part::np_]
def arr(df):
    O,H,L,C=(df[k].to_numpy(float) for k in ('Open','High','Low','Close')); V=df['Volume'].fillna(0).to_numpy(float)
    pc=np.r_[C[0],C[:-1]]; tr=np.maximum(H-L,np.maximum(np.abs(H-pc),np.abs(L-pc)))
    return dict(O=O,H=H,L=L,C=C,V=V,ATR=pd.Series(tr).ewm(alpha=1/14,adjust=False).mean().to_numpy())
def scan(A,idx,fn,win,minb,lb):
    C=A['C'];n=len(C);out=[]
    for j in range(minb,n):
        if not C[j]>np.max(C[j-lb:j]): continue
        s=max(0,j+1-win); S={k:v[s:j+1] for k,v in A.items()}
        try: R=fn(S)
        except Exception: continue
        for f in R:
            if f['durum']=='kırılım' and f['gun']==len(S['C'])-1:
                a=f['bas']+s; r=f['sag']+s; V=A['V']
                vk=V[r+1:j].mean() if j-r>1 else np.nan; vc=V[a:r+1].mean()
                out.append(dict(t=None,tarih=idx[j],K=f['seviye'],kulp=f['ad']=='Fincan–kulp',kd=f['kulp_der'],gen=r-a,klen=j-r,
                                der=(f['seviye']-A['L'][a:r+1].min())/f['seviye'],vk=vk/vc if vc>0 else np.nan,vb=V[j]/max(V[j-20:j].mean(),1)))
    return out
G=[];Hf=[]
for t in T:
    d=D[t]; d=d[d.index>='1985-01-01']
    if len(d)<400: continue
    A=arr(d)
    for e in scan(A,d.index,lambda S: varf.ts_fincan(S,kd=1.0),420,300,15): e['t']=t; G.append(e)
    w=d.resample('W-FRI').agg(dict(Open='first',High='max',Low='min',Close='last',Volume='sum')).dropna(subset=['Close'])
    w.index=d['Close'].groupby(pd.Grouper(freq='W-FRI')).apply(lambda x:x.index[-1]).reindex(w.index).values
    Aw=arr(w)
    for e in scan(Aw,w.index,lambda S: varf.ts_fincan(S, W=260, en_az=12, oran=0, N=3, fiyat=0.7, bos_en=0.18, sik=False, kd=1.0),300,130,15): e['t']=t; Hf.append(e)
pickle.dump((G,Hf),open(f'ktar_{part}.pkl','wb')); print(part,len(T),len(G),len(Hf))
