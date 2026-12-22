"""20/40 günlük kırılım: ETF ve hisse kohortu ayrı. Sinyal t kapanışında (kapanış > önceki N günün en yükseği), alım t+1 açılışı; çıkış kapanış < önceki M günün en
düşüğü, satış t+1 açılışı (boşluk olduğu gibi). Okuma A: giriş 40 / çıkış 20. Okuma B: giriş 20 / çıkış 40. Komşular 18/36, 18/38, 22/44.
Hisse: evren (ATR/beta) + 20 g işlem tutarı ≥ 20 milyon $. 10 eşit parça (ETF ve hisse), maliyet %0,2 gidiş-dönüş, boşta bono; aynı gün fazla sinyal → rastgele (20 tohum)."""
import hizli as h, ortak as o, pandas as pd, numpy as np, sys, os
from numba import njit
ETF='SPY QQQ IWM DIA EFA EEM TLT IEF LQD HYG GLD SLV XLK XLF XLE XLV XLI XLY XLP XLU XLB SMH VNQ XBI'.split()
@njit(cache=True)
def don(O,H,L,C,gir,ok,cM):
    N=len(C); a=[]; j=0
    for j in range(N-1):
        if gir[j] and ok[j]:
            x=-1
            for i in range(j+1,N-1):
                if C[i]<cM[i]: x=i+1;break
            a.append((j,j+1,x if x>0 else N-1,1 if x>0 else 0))
    return a
def islem(D,T,giris,cikis,spy,etf,UY=None):
    R=[]
    for t in T:
        d=D[t]; O,H,L,C=[d[c].to_numpy(float) for c in('Open','High','Low','Close')]; hi=d.High.rolling(giris).max().shift(1).to_numpy(); lo=d.Low.rolling(cikis).min().shift(1).to_numpy()
        g=C>hi; g&=~np.r_[False,g[:-1]]; ok=np.arange(len(C))>=300
        if not etf: ok&=EV[t]
        if UY is not None: ok&=np.isin(d.index.to_numpy(),UY[t])
        for j,e,x,kap in don(O,H,L,C,g,ok,np.nan_to_num(lo)):
            sah=(C[e:e+5]<hi[j]).any(); r=(O[x] if kap else C[x])/O[e]*(.999/1.001)-1
            R.append((t,d.index[j],d.index[e],O[e],d.index[x],O[x] if kap else C[x],'acilis' if kap else 'kapanis',r,sah,x-e))
    return pd.DataFrame(R,columns='t gun giris_t giris_f cikis_t cikis_f cikis_an r sahte gun_say'.split())
def portf(E,X,yuva=10,tohum=0):
    X=X.assign(u=np.random.default_rng(tohum).random(len(X))).sort_values(['giris_t','u']); 
    # aynı hissede açık pozisyon varken yeni alım yok: ardışık çakışanları ele
    son={}; m=[]
    for k in X[['t','giris_t','cikis_t']].itertuples(): 
        a=son.get(k.t,pd.Timestamp('1900-01-01')); m.append(k.giris_t>=a); 
        if m[-1]: son[k.t]=k.cikis_t
    X=X[m].assign(sira=0,stop=lambda z:z.giris_f*.9,h1_t=pd.NaT,h1_f=np.nan,dur='normal'); X['sira']=X.groupby('giris_t').cumcount()
    c,a,T=E.pf(X,lambda k:0.01,yuva=yuva); return c,T[T.alindi==1]
def olcu(c,r,a='2010-01-01',z='2026-12-31'):
    c=c[(c.index>=a)&(c.index<=z)]; g=c.pct_change().dropna(); y=(c.index[-1]-c.index[0]).days/365.25; yil=(c.iloc[-1]/c.iloc[0])**(1/y)-1; dd=c/c.cummax()-1; tp=c.cummax(); su=(dd<0); 
    blok=(~su).cumsum(); top=su.groupby(blok).apply(lambda q:(q.index[-1]-q.index[0]).days if q.any() else 0).max()
    q=dict(yillik=100*yil,dusus=100*dd.min(),toparlanma_ay=top/30.4,calmar=yil/-dd.min(),sharpe=g.mean()/g.std()*252**.5,sortino=g.mean()/np.sqrt((np.minimum(g,0)**2).mean())*252**.5)
    if r is not None:
        r=np.sort(np.asarray(r)); k=max(1,int(len(r)*.05)); q.update(islem=len(r),kazanan=100*(r>0).mean(),odeme=r[r>0].mean()/-r[r<=0].mean(),ort=100*r.mean(),medyan=100*np.median(r),ort_en_iyi5siz=100*r[:-k].mean())
    return q
def ozet(E,X,ad,yuva=10,ns=20):
    L=[]
    for s in range(ns):
        c,T=portf(E,X,yuva,s); T=T[T.giris_t>='2010-01-01']; q=olcu(c,T.r); q['sahte%']=100*T.sahte.mean(); q['sahte_ort']=100*T.r[T.sahte].mean(); k=T.groupby('t').kar.sum().sort_values(); q['ilk5_hisse_pay']=100*k[-5:].sum()/k.sum() if k.sum()>0 else np.nan; L.append(q)
    return pd.Series(pd.DataFrame(L).median(),name=ad)
if __name__=='__main__':
    if not os.path.exists('etf.pkl'):
        import yfinance as yf
        x=yf.download(ETF,start='1996-01-01',end='2026-12-19',auto_adjust=True,group_by='ticker',progress=False); pd.to_pickle({t:x[t].dropna(subset=['Close'])[['Open','High','Low','Close','Volume']] for t in ETF},'etf.pkl')
    D=pd.read_pickle('etf.pkl'); EE=h.Ev('etf',dict(D)); 
    if 'SPY' not in EE.ti: # Ev SPY/QQQ'yu dışlar; ETF kohortunda ekle
        EE.T=list(D); EE.ti={t:i for i,t in enumerate(EE.T)}; EE.KP=np.column_stack([D[t].Close.reindex(EE.g).to_numpy() for t in EE.T]).astype(float)
    S=[]; CIF=((40,20),(20,40),(20,20),(40,40),(18,36),(36,18),(18,38),(38,18),(22,44),(44,22))
    for g,c in CIF: S.append(ozet(EE,islem(D,ETF,g,c,None,True),f'ETF giriş{g}/çıkış{c}',10,20))
    al=pd.DataFrame({t:D[t].Close for t in ETF}).reindex(EE.g).pct_change(); S+=[pd.Series(olcu((1+al.mean(axis=1)).cumprod(),None),name='ETF eşit ağırlık al-tut'),pd.Series(olcu(D['SPY'].Close,None),name='SPY al-tut')]
    print(pd.DataFrame(S).round(2).to_string()); pd.DataFrame(S).to_csv('d6_etf.csv')
    for u in sys.argv[1:]:
        E=h.Ev(u); EV={}; UY=None; X0=pd.read_pickle(f'x_{u}.pkl')[['t','gun']]; T=sorted(X0.t.unique()); gr=X0.groupby('t').gun
        for t,q in gr: EV[t]=E.D[t].index.isin(q)
        S=[]
        for g,c in CIF: S.append(ozet(E,islem(E.D,T,g,c,E.spy,False),f'{u} hisse giriş{g}/çıkış{c}',10,20))
        U=pd.DataFrame({t:E.D[t].Close.reindex(E.g).pct_change(fill_method=None).where(pd.Series(EV[t],index=E.D[t].index).reindex(E.g,fill_value=False).shift(1,fill_value=False)) for t in T}); S.append(pd.Series(olcu((1+U.mean(axis=1).fillna(0)).cumprod(),None),name=f'{u} evren eşit ağırlık al-tut (günlük dengeleme, maliyetsiz)'))
        print(pd.DataFrame(S).round(2).to_string()); pd.DataFrame(S).to_csv(f'd6_{u}.csv')
