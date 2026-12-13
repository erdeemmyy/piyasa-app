"""Geçici araştırma: BIST günlük (aylık pencere) kurulumları geçmişte üretilir; genel kararı ALMA / ↓↓↓ olanlar ayrı mı kötü?
Çelişki kolu: ARTMS genel kararı ALMA, ZD ↓↓↓, Kural 1/5 iken 1. kurulum. Soru: bu tür kurulumlar elenmeli/Riskli'ye mi inmeli?"""
import sys, os, numpy as np, pandas as pd, multiprocessing as mp, warnings
warnings.filterwarnings('ignore')
E=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,E)
import trade_engine as TE, wl_analyze as WA, wl_status as WS, ts_feat as TF
AG={'Open':'first','High':'max','Low':'min','Close':'last','Volume':'sum'}; MAL=0.002; SURE=40
def cik(d,i0,g,st,hd):
    O,H,L,C=d.Open.values,d.High.values,d.Low.values,d.Close.values; n=len(d)
    for k in range(i0,min(n,i0+SURE)):
        if L[k]<=st: return (min(O[k],st) if k>i0 else st)/g-1-MAL,k-i0+1
        if H[k]>=hd: return (max(O[k],hd) if k>i0 else hd)/g-1-MAL,k-i0+1
    k=min(n,i0+SURE)-1
    if k-i0+1<SURE: return None
    return C[k]/g-1-MAL,k-i0+1
def hisse(a):
    t,d0=a; out=[]
    try:
        d=TE.ind(d0); n=len(d); idx=d.index; mesgul=-1; hac=(d.Close*d.Volume).rolling(20).mean().values
        for i in range(260,n-1):
            if i<=mesgul or hac[i]<1e7: continue
            if idx[i].year<2016: continue
            dd=d.iloc[max(0,i-400):i+1]
            wk=TE.ind(d0.iloc[max(0,i-500):i+1].resample('W-FRI').agg(AG).dropna())
            for s in TE.setup(dd,TE.trend(wk),2.0,'günlük'):
                if s['side']!='LONG' or s.get('t1') is None or s.get('t2') is None: continue
                if s['t2']<s['t1']: s['t1'],s['t2']=s['t2'],s['t1']
                if s['t2']/s['entry']-1<0.10: continue
                if s['pending']:
                    j=next((k for k in range(i+1,min(n,i+6)) if d.High.values[k]>=s['entry']),None)
                    if j is None: continue
                    g=max(d.Open.values[j],s['entry'])
                else: j=i+1; g=d.Open.values[j]
                if g<=s['stop']: continue
                stp=g*(s['stop']/s['entry']); hdf=g*(s['t2']/s['entry']); r=cik(d,j,g,stp,hdf)
                if r is None: continue
                try:
                    A=WA.analyze(t,d0.iloc[:i+1]); gen=WS.general(A,A['price'])[0]; m=TF.mtf(d0.iloc[:i+1],A)
                    cls=A['cls']; ms=m['score']
                except Exception as ex: cls=gen=None; ms=np.nan
                c=d.Close.values; ust200=bool(c[i]>d.SMA200.values[i]) if d.SMA200.values[i]==d.SMA200.values[i] else None
                mom=c[i-21]/c[i-252]-1 if i>=252 else np.nan; d52=c[i]/np.max(c[i-251:i+1])-1
                out.append(dict(t=t,tarih=idx[i],yil=idx[i].year,tip=s['type'],skor=s['score'],rr=s['rr'],ret=r[0],R=r[0]/(1-s['stop']/s['entry']),gun=r[1],
                                cls=cls,genel=gen,mtf=ms,ust200=ust200,mom=mom,d52=d52))
                mesgul=j+r[1]-1; break
    except Exception as ex: print('hata',t,ex)
    return out
if __name__=='__main__':
    import yfinance as yf, bist_kaynak
    T=[x for x in list(bist_kaynak.tv_evren())[:220]]
    P=yf.download(T,start='2014-06-01',auto_adjust=True,group_by='ticker',progress=False,threads=True)
    L=[]
    for t in T:
        try:
            d=P[t].dropna(subset=['Close'])
            if d.index.tz is not None: d.index=d.index.tz_localize(None)
            r=d.Close.pct_change().abs()
            if len(d)>600 and (r>0.25).sum()==0: L.append((t,d))
        except Exception: pass
    print('hisse:',len(L),flush=True)
    with mp.Pool(4) as p: R=sum(p.map(hisse,L),[])
    D=pd.DataFrame(R); print('işlem:',len(D))
    def oz(x,ad):
        if not len(x): print(f'  {ad:40s} yok'); return
        print(f"  {ad:40s} n={len(x):5d} ort %{x.ret.mean()*100:5.2f} · ort R {x.R.mean():+.2f} · kazanan %{(x.ret>0).mean()*100:4.0f} · 2016-20 %{x[x.yil<=2020].ret.mean()*100:5.2f} · 2021-25 %{x[x.yil>2020].ret.mean()*100:5.2f}")
    oz(D,'hepsi')
    for g,x in D.groupby('genel'): oz(x,'genel='+str(g))
    for g,x in D.groupby('cls'): oz(x,'cls='+str(g))
    for g,x in D.groupby('mtf'): oz(x,'mtf='+str(g))
    oz(D[D.ust200==True],'200g üstü'); oz(D[D.ust200==False],'200g altı')
    oz(D[(D.mom>0)&(D.d52>=-0.10)],'momentum+zirve uygun'); oz(D[~((D.mom>0)&(D.d52>=-0.10))],'momentum+zirve uymuyor')
    A=D[D.genel=='ALMA']; oz(D[D.genel!='ALMA'],'ALMA hariç'); oz(D[D.mtf>-3],'↓↓↓ hariç'); oz(D[(D.genel!='ALMA')&(D.mtf>-3)],'ALMA ve ↓↓↓ hariç')
    # sıralama etkisi: her hafta en yüksek puanlı 15 kurulum (motorun listesi gibi)
    D['hafta']=pd.to_datetime(D.tarih).dt.to_period('W')
    for ad,f in (('bugünkü',D.index==D.index),('ALMA hariç',D.genel!='ALMA'),('ALMA+↓↓↓ hariç',(D.genel!='ALMA')&(D.mtf>-3))):
        S=D[f].sort_values(['hafta','skor','rr'],ascending=[True,False,False]).groupby('hafta').head(15); oz(S,'haftalık ilk 15, '+ad)
    for tip,x in D.groupby('tip'): oz(x,'tip='+tip)
