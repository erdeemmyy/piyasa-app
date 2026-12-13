"""Motorun günlük (aylık pencere) kripto kurulumlarını geçmişte birebir üretir ve sınar; filtreleri karşılaştırır."""
import sys, numpy as np, pandas as pd, multiprocessing as mp
import os; K=os.path.dirname(os.path.abspath(__file__)); os.makedirs(os.path.join(K,'veri'),exist_ok=True); os.makedirs(os.path.join(K,'sonuclar'),exist_ok=True)
sys.path.insert(0,os.path.join(K,'..','..','engine'))
import trade_engine as TE
AG={'Open':'first','High':'max','Low':'min','Close':'last','Volume':'sum'}
VERI=os.environ.get('KVERI','gunluk'); D=pd.read_pickle(os.path.join(K,'veri',VERI+'.pkl'))
MAL=0.003; SURE=30; RNG=np.random.default_rng(7)
BTC=D['BTC'].Close; B200=BTC.rolling(200).mean(); B50=BTC.rolling(50).mean()
# kesitsel momentum sırası (28 gün), yalnız likit (20g ort. hacim >= 1M$) coinler arasında
CL=pd.DataFrame({c:d.Close for c,d in D.items()}); VO=pd.DataFrame({c:d.Volume for c,d in D.items()}).rolling(20).mean()
RT=CL.pct_change(fill_method=None); KOR=RT.rolling(60,min_periods=40).corr(RT['BTC']); RS28=(CL/CL.shift(28)).div(CL.BTC/CL.BTC.shift(28),axis=0)-1
M28=CL/CL.shift(28)-1; M28=M28.where(VO>=1e6); RANK=M28.rank(axis=1,pct=True)

def cik(d,i0,giris,stop,hedef,iz=False,atr=None):
    """i0: giriş mumu indeksi. Döner (getiri, gün)."""
    O,H,L,C=d.Open.values,d.High.values,d.Low.values,d.Close.values; n=len(d); st=stop; tepe=giris
    for k in range(i0,min(n,i0+(60 if iz else SURE))):
        if L[k]<=st: px=min(O[k],st) if k>i0 else st; return px/giris-1-MAL,k-i0+1
        if not iz and H[k]>=hedef: return hedef/giris-1-MAL,k-i0+1
        if iz: tepe=max(tepe,C[k]); st=max(st,tepe-3*atr)
    k=min(n,i0+(60 if iz else SURE))-1
    if k>=n-1 and k-i0+1<(60 if iz else SURE): return None
    return C[k]/giris-1-MAL,k-i0+1

def coin(c):
    d0=D[c]; d=TE.ind(d0); out=[]; mesgul=-1; n=len(d); idx=d.index
    hac=d.Volume.rolling(20).mean().values
    for i in range(260,n-1):
        if hac[i]<1e6 or i<=mesgul: continue
        dd=d.iloc[max(0,i-400):i+1]
        wk=TE.ind(d0.iloc[max(0,i-500):i+1].resample('W-FRI').agg(AG).dropna())
        for s in TE.setup(dd,TE.trend(wk),2.0,'günlük'):
            if s['side']!='LONG' or s.get('t2') is None or s['type']=='Geri çekilme': continue
            if s['t2']<s['t1']: s['t1'],s['t2']=s['t2'],s['t1']
            if s['t2']/s['entry']-1<0.10: continue
            # giriş
            if s['pending']:
                j=next((k for k in range(i+1,min(n,i+6)) if d.High.values[k]>=s['entry']),None)
                if j is None: continue
                g=max(d.Open.values[j],s['entry'])
            else: j=i+1; g=d.Open.values[j]
            if g<=s['stop']: continue
            stp=g*(s['stop']/s['entry']); hdf=g*(s['t2']/s['entry'])
            r=cik(d,j,g,stp,hdf); r2=cik(d,j,g,stp,hdf,iz=True,atr=s['atr'])
            if r is None: continue
            # rastgele kıyas: aynı coin, aynı stop/hedef yüzdesi, 10 rastgele gün (aynı dönem yarısı)
            yari=idx[i].year<=2021; havuz=[k for k in range(260,n-SURE-1) if (idx[k].year<=2021)==yari and hac[k]>=1e6]
            rs=[cik(d,k+1,d.Open.values[k+1],d.Open.values[k+1]*stp/g,d.Open.values[k+1]*hdf/g) for k in RNG.choice(havuz,10)] if havuz else []
            rs=[x[0] for x in rs if x]
            t=idx[i]
            out.append(dict(coin=c,t=t,yil=t.year,tip=s['type'],skor=s['score'],rr=s['rr'],ret=r[0],gun=r[1],ret_iz=r2[0] if r2 else np.nan,
                rast=np.mean(rs) if rs else np.nan,btc200=bool(BTC.get(t,np.nan)>B200.get(t,np.nan)),btc50=bool(BTC.get(t,np.nan)>B50.get(t,np.nan)),
                coin200=bool(d.Close.values[i]>d.SMA200.values[i]),mom=RANK.at[t,c] if t in RANK.index else np.nan,kor=KOR.at[t,c] if t in KOR.index else np.nan,rs28=RS28.at[t,c] if t in RS28.index else np.nan,hac=hac[i]))
            mesgul=j+r[1]-1; break
    return out

if __name__=='__main__':
    with mp.Pool(4) as p: R=sum(p.map(coin,list(D)),[])
    T=pd.DataFrame(R); T.to_csv(os.path.join(K,'sonuclar','islemler.csv' if VERI=='gunluk' else f'islemler_{VERI}.csv'),index=False); print(len(T),'işlem')
