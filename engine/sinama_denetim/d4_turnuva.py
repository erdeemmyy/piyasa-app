"""Eşit şartta turnuva: her sinyal aynı evren, aynı gün, aynı giriş (ertesi açılış), aynı üç çıkış ve aynı maliyetle.
Ölçü 1 (olay): işlem net getirisi − aynı gün aynı evrende HERHANGİ bir hissenin aynı çıkışla ortalaması; t aya kümelenmiş.
Ölçü 2 (portföy): 10 eşit parça, sinyaller arasından RASTGELE seçim (20 tohum ortalaması)."""
import hizli as h, ortak as o, pandas as pd, numpy as np, sys, json, os
from numba import njit
@njit(cache=True)
def cik(O,H,L,C,A,E50,n,k,iz):
    """stop = sinyal kapanışı − k·ATR; n gün sonra kapanışta; iz: kapanış EMA50 altına inince kapanışta (en çok n)."""
    N=len(C); X=np.full(N,-1,np.int64); P=np.full(N,np.nan); an=np.zeros(N,np.int64)
    for j in range(N-1):
        st=C[j]-k*A[j]; e=O[j+1]
        if not (e>st) or not (st>0): continue
        son=min(j+n,N-1)
        for i in range(j+1,son+1):
            if i>j+1 and O[i]<=st: X[j]=i;P[j]=O[i];an[j]=0;break
            if L[i]<=st: X[j]=i;P[j]=st;an[j]=1;break
            if i==son or (iz and C[i]<E50[i] and i>j+5): X[j]=i;P[j]=C[i];an[j]=2;break
    return X,P,an
CIK={'10g':(10,2.0,False),'60g':(60,2.0,False),'trend':(250,2.5,True)}
def sinyaller(d,spy):
    C,H_,L,O,V=d.Close,d.High,d.Low,d.Open,d.Volume; dd=o.TE.ind(d); A=dd.ATR; e9,e21,e50=[C.ewm(span=n,adjust=False).mean() for n in(9,21,50)]
    s50,s150,s200=C.rolling(50).mean(),C.rolling(150).mean(),C.rolling(200).mean(); vk=V/V.rolling(20).mean().shift(1); hi=lambda n:H_.rolling(n).max().shift(1)
    dl=C.diff(); u=dl.clip(lower=0).ewm(alpha=.5,adjust=False).mean(); w=(-dl.clip(upper=0)).ewm(alpha=.5,adjust=False).mean(); r2=100-100/(1+u/w)
    ilk=lambda c,n=10:c&~(c.shift(1,fill_value=False).rolling(n,min_periods=1).max().astype(bool))
    bb=(4*C.rolling(20).std()/C.rolling(20).mean()).rolling(120).rank(pct=True); m126=C/C.shift(126)-1; up=(C>s200)&(s50>s200)
    tepe=H_.rolling(10).max()
    S={'20g kırılım (hacimsiz de)':ilk(C>hi(20)),'20g kırılım + hacim 1,5x':ilk(C>hi(20))&(vk>1.5),'55g kırılım (Donchian)':ilk(C>hi(55)),'52 hafta zirvesi kırılımı':ilk(C>hi(252),20),
       '52h zirve + hacim 1,5x':ilk(C>hi(252),20)&(vk>1.5),'Sıkışma sonrası 20g kırılım':ilk(C>hi(20))&(bb.shift(1).rolling(10).min()<=.10)&(vk>1.2),
       'EMA9 geri çekilme, trendde (Luk tarzı)':ilk((L<=e9)&(C>e9)&(C>C.shift(1))&(e9>e21)&(e21>e21.shift(5))&(C>e50)&(m126>.3)&(tepe>H_),3),
       '50g ortalamaya geri çekilme':ilk((L<=s50*1.01)&(C>s50)&(C>O)&up&(s50>s50.shift(20)),10),
       'RSI2<10, 200g üstü':ilk((r2<10)&(C>s200),5),'Evre 2 (30 hafta ort. geri alma, hacimli)':ilk((C>s150)&(s150>s150.shift(20))&(C.shift(1)<=s150.shift(1)),20)&(vk>1.3),
       'Altın kesişim 50/200':ilk((s50>s200)&(s50.shift(1)<=s200.shift(1)),20),'Boşluklu güçlü açılış (+%4, hacim 3x)':(O>C.shift(1)*1.04)&(C>O)&(vk>3),
       'Dipten dönüş (52h −%50, 10g dipten +%10)':ilk((C<.5*H_.rolling(252).max())&(C>1.10*L.rolling(10).min()),10)}
    ev=o.evren_vek(d,spy); dv=(C*V).rolling(20).mean().to_numpy(); 
    return {k:v.fillna(False).to_numpy(bool) for k,v in S.items()},ev&(np.arange(len(C))>=300),dv,A.to_numpy(),e50.to_numpy(),(C.shift(21)/C.shift(252)-1).to_numpy()
def hisse(a):
    t,d,spy,uy=a; S,ev,dv,A,e50,mom=sinyaller(d,spy); ok=ev&(dv>=2e7)&(d.index>='1996-01-02')
    if uy is not None: ok&=np.isin(d.index.to_numpy(),uy)
    j=np.flatnonzero(ok)
    if not len(j): return None
    f=dict(t=t,gun=d.index[j],mom=mom[j]); 
    for k,(n,kk,iz) in CIK.items():
        X,P,an=cik(*[d[c].to_numpy(float) for c in('Open','High','Low','Close')],A,e50,n,kk,iz); O=np.append(d.Open.to_numpy(float)[1:],np.nan); r=P/O*(1-.001)/(1+.001)-1
        f['r_'+k]=r[j]; f['x_'+k]=d.index.to_numpy()[np.maximum(X[j],0)]; f['p_'+k]=P[j]; f['a_'+k]=an[j]
    f['giris_f']=np.append(d.Open.to_numpy(float)[1:],np.nan)[j]; f['giris_t']=np.append(d.index.to_numpy()[1:],np.datetime64('NaT'))[j]; f['stop']=d.Close.to_numpy(float)[j]-2*A[j]
    return pd.DataFrame({**f,**{k:v[j] for k,v in S.items()}})
def tablo(u):
    import concurrent.futures as cf
    D=o.yukle(u); spy=D['SPY'] if 'SPY' in D else o.yukle('u0')['SPY']; H=pd.read_pickle(f'h_{u}.pkl'); T=sorted(H.t.unique()); UY={t:None for t in D}
    if u=='u2':
        DU=pd.read_csv(o.HER+'sp500_fiyat_durum.csv.gz',parse_dates=['bas','bit'])
        for t in T:
            m=np.zeros(len(spy),bool)
            for r in DU[DU.fiyatli&(DU.t==t)].itertuples(): m|=np.asarray((spy.index>=r.bas)&((spy.index<r.bit) if r.bit==r.bit else True))
            UY[t]=spy.index[m].to_numpy()
    T=[t for t in D if t not in('SPY','QQQ') and (u!='u3' or t in set(T))]
    with cf.ProcessPoolExecutor(4) as ex: X=pd.concat([x for x in ex.map(hisse,[(t,D[t],spy,UY[t]) for t in T],chunksize=4) if x is not None],ignore_index=True)
    k=H[['t','gun','hk']].sort_values('hk').drop_duplicates(['t','gun'],keep='last'); X=X.merge(k,on=['t','gun'],how='left'); X['CANLI kurulum (tümü)']=X.hk.notna()
    r=X.hk.groupby(X.gun).rank(ascending=False,method='first'); X['CANLI, günün en hacimli 3ü']=r<=3
    X['Momentum 12-1 ay, üst %10']=X.groupby('gun').mom.rank(pct=True)>=.90
    X['Rastgele gün/hisse (negatif kontrol)']=np.random.default_rng(5).random(len(X))<.03
    return X
def olay(X,k,ad,a,z):
    Y=X[(X.gun>=a)&(X.gun<=z)&X['r_'+k].notna()]; f=(Y['r_'+k]-Y.groupby('gun')['r_'+k].transform('mean')); m=Y[ad].to_numpy(); q=pd.DataFrame(dict(f=f[m],a=Y.gun[m].dt.to_period('M')))
    if len(q)<50: return dict(n=len(q))
    g=q.groupby('a').f.agg(['sum','size']); mu=q.f.mean(); uu=(g['sum']-mu*g['size']).to_numpy(); L=3 if k!='10g' else 1; v=uu@uu
    if k=='trend': L=8
    for i in range(1,L+1): v+=2*(1-i/(L+1))*(uu[i:]@uu[:-i])
    return dict(n=int(len(q)),fark=round(mu*100,2),t=round(mu*len(q)/np.sqrt(max(v,1e-12)),2),ham=round(Y['r_'+k][m].mean()*100,2),kazan=round((Y['r_'+k][m]>0).mean()*100))
if __name__=='__main__':
    u=sys.argv[1]; X=tablo(u); X.to_pickle(f'x_{u}.pkl'); AD=[c for c in X.columns if X[c].dtype==bool]; out=[]
    for a,z,p in (('2010-01-01','2026-12-31','2010-26'),('2017-01-01','2026-12-31','2017-26'),('1996-01-01','2009-12-31','1996-09')):
        for k in CIK:
            for ad in AD: out.append(dict(evren=u,pencere=p,cikis=k,sinyal=ad,**olay(X,k,ad,a,z)))
    R=pd.DataFrame(out); R.to_csv(f'd4_{u}.csv',index=False); q=R[R.pencere=='2010-26'].pivot(index='sinyal',columns='cikis',values=['fark','t','n']); print(u,X.t.nunique(),len(X)); print(q.sort_values(('fark','60g'),ascending=False).to_string())
