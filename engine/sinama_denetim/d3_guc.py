"""Güç sınaması: havuzdaki rastgele %30 kuruluma BİLİNEN gerçek üstünlük (δ R) eklenir; Sınama 43 ölçütü (t≥1,64, 10 plasebodan ≥9, düşüş, 2017+, eski dönem)
bu üstünlüğü yüzde kaç yakalıyor? Yanında olay düzeyi ölçü: aynı gün bayraklı−bayraksız ortalama R, aya kümelenmiş t."""
import d2_gurultu as d, hizli as h, ortak as o, pandas as pd, numpy as np, sys
from concurrent.futures import ProcessPoolExecutor
KUME=len(sys.argv)>2 and sys.argv[2]=='kume'; P=d.P; SUT=d.sut; H0=d.CH[SUT]
OR={}
for L in ('2h','2a'):
    q=d.OK[L]; risk=(q.giris_f-q.stop); x=np.where(q.h1_f.notna(),(q.h1_f.astype(float)+q.cikis_f)/2,q.cikis_f); OR[L]=((x-q.giris_f)/risk-.002*q.giris_f/risk)
def calis(Y,L,OKm,key='hk'):
    S=(o.PM.sec_hafta if L=='2h' else o.PM.sec_ay)(Y,key=key); T=S.join(OKm,on='rid',how='inner'); T['sira']=T.groupby('gun').cumcount(); return d.E.pf(T,h.r2h if L=='2h' else h.r2a)[0]
ay=H0.gun.dt.to_period('M').astype('int64').to_numpy()
def pla(f,r):
    df=pd.DataFrame(dict(a=ay,u=r.random(len(f)))); k=pd.Series(f).groupby(ay).transform('sum').to_numpy(); return (df.groupby('a').u.rank().to_numpy()<=k)
_G={}
def gecmis_kor(KP,g,q0,hafta=104,az=52):
    """Yalnız q0'dan ÖNCEKİ kapanışlarla haftalık getiri korelasyonu; en az `az` hafta geçmişi olmayan hisse gruba giremez."""
    n=int(np.searchsorted(g.to_numpy(),np.datetime64(q0))); X=KP[:n][::-1][::5][:hafta+1][::-1]
    if len(X)<az+1: return np.array([],int),None
    with np.errstate(all='ignore'): R=X[1:]/X[:-1]-1
    si=np.flatnonzero(np.isfinite(R).sum(0)>=az); R=R[:,si]; R=np.nan_to_num(R-np.nanmean(R,axis=0)); s=np.sqrt((R**2).sum(0)); s[s==0]=np.inf; R=R/s; return si,R.T@R
def grup(KP,g,q0,r):
    """Çeyrek başında sabitlenen grup: rastgele lider + geçmişte ona en çok benzeyen hisseler (geçmişi olanların %30'u)."""
    if q0 not in _G: _G[q0]=gecmis_kor(KP,g,q0)
    si,C=_G[q0]
    if len(si)<10: return np.array([],int)
    return si[np.argsort(-C[r.integers(len(si))],kind='stable')[:int(round(.30*len(si)))]]
def kume(r):
    """Kümelenmiş işaret: çeyrek başlamadan, yalnız geçmiş fiyatla kurulan grup; o çeyrekte gruptaki hisselerin bütün kurulumları işaretli."""
    c=H0.gun.dt.to_period('Q'); si=H0.t.map(d.E.ti).to_numpy(); f=np.zeros(len(H0),bool); cv=c.astype('int64').to_numpy()
    for q in sorted(c.unique()): m=np.flatnonzero(cv==q.ordinal); f[m]=np.isin(si[m],grup(d.E.KP,d.E.g,q.start_time,r))
    return f
def bir(a):
    L,bic,dl,s=a; r=np.random.default_rng(9000+s); f=kume(r) if KUME else r.random(len(H0))<.30; ok=d.OK[L].copy(); fl=pd.Series(f,index=H0.rid).reindex(ok.index).to_numpy()
    ok['cikis_f']=np.maximum(ok.cikis_f+dl*(ok.giris_f-ok.stop)*fl*np.where(ok.h1_f.notna(),2,1),ok.cikis_f*.01)
    def aday(ff):
        Y=H0[ff] if bic=='yalniz' else H0.assign(k2=H0.hk+1e6*ff); return calis(Y,L,ok,'hk' if bic=='yalniz' else 'k2')
    b=calis(H0,L,ok); c=aday(f); m={k:h.ist(c,*P[k])[0]-h.ist(b,*P[k])[0] for k in P}; t=d.nwt(c,b,*P['ANA']); dd=h.ist(c,*P['ANA'])[1]-h.ist(b,*P['ANA'])[1]
    ca=h.ist(c,*P['ANA'])[0]; pl=sum(h.ist(aday(pla(f,r)),*P['ANA'])[0]>=ca for _ in range(10))
    gec=m['ANA']>0 and t>=1.64 and pl<=1 and dd>=-5 and m['YAK']>0 and m['ESK']>=-3
    X=H0.assign(f=f,ay=ay)[H0.dur!='kapali'].join(OR[L].rename('R'),on='rid').dropna(subset=['R']); X=X[X.gun>='2010-01-01']; X['R']=X.R.clip(-3,8)+dl*X.f
    X=X.assign(R=X.R-X.groupby('gun').R.transform('mean')); X['fd']=X.f-X.groupby('gun').f.transform('mean'); g=X.groupby('ay').apply(lambda z:pd.Series(dict(a=(z.fd*z.R).sum(),b=(z.fd**2).sum())),include_groups=False)
    be=g.a.sum()/g.b.sum(); u=g.a-be*g.b; te=be/(np.sqrt((u**2).sum())/g.b.sum())
    return L,bic,dl,gec,m['ANA'],t,pl,te
if __name__=='__main__':
    n=int(sys.argv[1]); J=[(L,b,dl,s) for L in ('2h','2a') for b in (('yalniz',) if KUME else ('yalniz','one')) for dl in (0,.05,.1,.2,.4) for s in range(n)]
    with ProcessPoolExecutor(4) as ex: R=pd.DataFrame(list(ex.map(bir,J,chunksize=2)),columns=['L','bicim','delta','gecti','fark','t','plasebo_iyi','t_olay'])
    R.to_pickle('d3_kume.pkl' if KUME else 'd3.pkl'); R['olay_t2']=R.t_olay>=2; R['t164']=R.t>=1.64
    print(R.groupby(['L','bicim','delta']).agg(n=('t','size'),gecti=('gecti','mean'),t164=('t164','mean'),fark=('fark','mean'),fark_sd=('fark','std'),olay_t2=('olay_t2','mean')).round(2).to_string())
