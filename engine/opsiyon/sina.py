"""Opsiyon algoritma adaylarını geçmiş veride sınar (kol/opsiyon). Motora bağlı değil.
Girdi: veri/iv.csv.gz (DoltHub IV/HV), veri/earnings.csv.gz, fiyatlar (Yahoo; close.pkl yolu argüman ya da indirme).
Yaklaşım: opsiyon fiyatı DoltHub'ın 30 günlük ATM IV'siyle Black-Scholes'tan hesaplanır (gerçek alış-satış fiyatı değil),
işlem maliyeti olarak primin %5'i düşülür. Yarılar: 2019-2022 (seçim) / 2023-2026 (örneklem dışı)."""
import sys, os, json, math, numpy as np, pandas as pd
from math import erf, sqrt, log
HERE=os.path.dirname(os.path.abspath(__file__)); V=os.path.join(HERE,'veri')
ETF={'SPY','QQQ','IWM','GLD','SLV','TLT','XLE','XLF','EEM'}
N=lambda x: 0.5*(1+erf(x/sqrt(2)))
H=21; T=H/252; MALIYET=0.05

def bs_atm(sig,T):  # ATM (K=S), r=0: call=put, fiyatın oranı olarak
    d=0.5*sig*sqrt(T); return 2*N(d)-1

def yukle(close_pkl=None):
    iv=pd.read_csv(os.path.join(V,'iv.csv.gz'),parse_dates=['date']).dropna()
    iv=iv[(iv.iv>0.03)&(iv.iv<3)]
    IV=iv.pivot_table(index='date',columns='t',values='iv'); HV=iv.pivot_table(index='date',columns='t',values='hv')
    C=pd.read_pickle(close_pkl) if close_pkl else None
    if C is None:
        import yfinance as yf; C=yf.download(list(IV.columns),start='2018-06-01',auto_adjust=True,progress=False)['Close']
    C.index=pd.to_datetime(C.index).tz_localize(None)
    C=C.reindex(columns=IV.columns)
    IV=IV.reindex(C.index).ffill(limit=3); HV=HV.reindex(C.index).ffill(limit=3)
    E=None
    p=os.path.join(V,'earnings.csv.gz')
    if os.path.exists(p): E=pd.read_csv(p,parse_dates=['date'])
    return C,IV,HV,E

def ozet(s):  # s: işlem başı getiri serisi (fiyatın oranı)
    s=pd.Series(s).dropna()
    if len(s)<20: return None
    return dict(n=int(len(s)),ort=round(s.mean()*100,3),isabet=round((s>0).mean()*100,1),en_kotu=round(s.min()*100,1))

def aylik(trades):  # trades: DataFrame date,pnl -> aylık eşit ağırlık portföy getirisi
    m=trades.groupby('date').pnl.mean()
    if len(m)<6: return None
    sh=m.mean()/m.std()*sqrt(12) if m.std()>0 else 0
    eq=m.cumsum(); dd=(eq-eq.cummax()).min()
    return dict(ay=int(len(m)),aylik_ort=round(m.mean()*100,2),sharpe=round(sh,2),max_dusus=round(dd*100,1))

def yarilar(df,f):
    a=df[df.date<'2023-01-01']; b=df[df.date>='2023-01-01']
    return {'2019-22':f(a),'2023-26':f(b)}

# ---------- Aday 1: prim satışı ----------
def aday1(C,IV,HV):
    R=np.log(C).diff(); rv20=R.rolling(20).std()*sqrt(252)
    lo=IV.rolling(252,min_periods=120).min(); hi=IV.rolling(252,min_periods=120).max(); rank=(IV-lo)/(hi-lo)
    ay_basi=C.index.to_series().groupby(C.index.to_period('M')).first().values
    rows=[]
    for d in ay_basi:
        i=C.index.get_loc(d)
        if i+H>=len(C): break
        S0=C.iloc[i]; S1=C.iloc[i+H]
        for t in C.columns:
            s0,s1,sg=S0[t],S1[t],IV.at[d,t]
            if not(s0>0 and s1>0 and sg>0): continue
            prem=bs_atm(sg,T)*(1-MALIYET)
            put=prem-max(1-s1/s0,0); stra=2*prem-abs(s1/s0-1)
            rows.append(dict(date=d,t=t,put=put,stra=stra,rank=rank.at[d,t],ivhv=sg/rv20.at[d,t] if rv20.at[d,t]>0 else np.nan,
                             iv=sg,etf=t in ETF,trend=C[t].iloc[i]>C[t].iloc[max(0,i-200):i].mean()))
    df=pd.DataFrame(rows); out={}
    filtre={'hep':df.index==df.index,'IV sırası>=0.5':df['rank']>=0.5,'IV sırası>=0.8':df['rank']>=0.8,'IV/HV>=1.2':df.ivhv>=1.2,
            'IV sırası<0.3':df['rank']<0.3,'trend(200g üstü)':df.trend,'trend + IV/HV>=1.2':df.trend&(df.ivhv>=1.2),'yalnız ETF':df.etf}
    for ad,m in filtre.items():
        for k in ('put','stra'):
            x=df[m][['date',k]].rename(columns={k:'pnl'})
            out[f'{k} | {ad}']=dict(islem=yarilar(x,lambda z: ozet(z.pnl)),portfoy=yarilar(x,aylik))
    return out

# ---------- Aday 2: IV verisinden hisse sinyali ----------
def aday2(C,IV,HV):
    R=np.log(C).diff(); rv20=R.rolling(20).std()*sqrt(252)
    stk=[t for t in C.columns if t not in ETF]
    feats={'IV-HV (yüksek al)':(IV-rv20)[stk],'IV/HV (yüksek al)':(IV/rv20)[stk],
           'IV 1 ay değişim (yüksek al)':(IV-IV.shift(21))[stk],'IV sırası (yüksek al)':((IV-IV.rolling(252,120).min())/(IV.rolling(252,120).max()-IV.rolling(252,120).min()))[stk]}
    fwd=(C.shift(-H)/C-1)[stk]
    ay_basi=C.index.to_series().groupby(C.index.to_period('M')).first().values[:-1]
    out={}
    for ad,F in feats.items():
        rows=[]
        for d in ay_basi:
            f=F.loc[d].dropna(); r=fwd.loc[d].reindex(f.index).dropna(); f=f.reindex(r.index)
            if len(f)<30: continue
            q=pd.qcut(f.rank(method='first'),5,labels=False)
            rows.append(dict(date=d,ust=r[q==4].mean(),alt=r[q==0].mean(),hepsi=r.mean()))
        df=pd.DataFrame(rows); df['ls']=df.ust-df.alt; df['ust_fazla']=df.ust-df.hepsi; df['alt_fazla']=df.alt-df.hepsi
        res={}
        for k in ('ls','ust_fazla','alt_fazla'):
            res[k]=yarilar(df[['date',k]].rename(columns={k:'pnl'}),aylik)
        out[ad]=res
    return out

# ---------- Aday 3: bilanço öncesi beklenen hareket ----------
def aday3(C,IV,HV,E,O=None):
    if E is None or E.empty: return {'hata':'bilanço takvimi yok'}
    R=np.log(C).diff(); rv20=R.rolling(20).std()*sqrt(252); idx=C.index; rows=[]
    for _,e in E.iterrows():
        t=e.t
        if t not in C.columns or t in ETF: continue
        w=str(e.get('when') or '').lower()
        j=idx.searchsorted(e.date)          # tepki günü: önce-açılış ise o gün, sonra-kapanış ise ertesi gün
        if j>=len(idx): continue
        if 'after' in w: j+=1
        i=j-1
        if i<25 or j+1>=len(idx): continue
        d0=idx[i]; s0,s1=C[t].iloc[i],C[t].iloc[j]; sg,rv=IV.at[d0,t],rv20[t].iloc[i-1]
        if not(s0>0 and s1>0 and sg>0 and rv>0): continue
        ev=sg**2*T-rv**2*(H-1)/252                    # olay varyansı (yaklaşık)
        if ev<=0: continue
        im=sqrt(ev)*sqrt(2/math.pi)                     # beklenen mutlak hareket
        rm=abs(s1/s0-1)
        rows.append(dict(date=d0,t=t,im=im,rm=rm))
    df=pd.DataFrame(rows).sort_values('date')
    df['gecmis']=df.groupby('t').rm.transform(lambda s: s.shift(1).rolling(8,min_periods=3).mean())
    df['sat']=df.im*(1-MALIYET)-df.rm      # bilanço straddle satışı (1 gün), fiyatın oranı
    out={'hep sat':yarilar(df.rename(columns={'sat':'pnl'}),lambda z: ozet(z.pnl))}
    m=df.im>df.gecmis*1.2
    out['beklenen > geçmiş×1.2 ise sat']=yarilar(df[m].rename(columns={'sat':'pnl'}),lambda z: ozet(z.pnl))
    m=df.im<df.gecmis*0.8
    out['beklenen < geçmiş×0.8 ise al']=yarilar(df[m].assign(pnl=-df.sat[m]-2*MALIYET*df.im[m]),lambda z: ozet(z.pnl))
    out['olay sayısı']=int(len(df)); out['ort beklenen %']=round(df.im.mean()*100,2); out['ort gerçek %']=round(df.rm.mean()*100,2)
    return out

# ---------- Aday 3 doğrulama: gerçek zincir fiyatlarıyla ----------
def aday3_gercek(C):
    p=os.path.join(V,'bilanco_zincir.csv.gz')
    if not os.path.exists(p): return {'hata':'zincir verisi yok'}
    Z=pd.read_csv(p); Z=Z[Z.ok==1].copy()
    for c in ('c0b','c0a','p0b','p0a','c1b','c1a','p1b','p1a','K'): Z[c]=pd.to_numeric(Z[c])
    Z=Z[(Z.c0b>0)&(Z.p0b>0)&(Z.c1a>0)&(Z.p1a>0)]
    Z['m0']=(Z.c0b+Z.c0a+Z.p0b+Z.p0a)/2; Z['S0']=Z.K+(Z.c0b+Z.c0a)/2-(Z.p0b+Z.p0a)/2
    Z['beklenen']=Z.m0/Z.S0
    Z['sat_kotu']=((Z.c0b+Z.p0b)-(Z.c1a+Z.p1a))/Z.S0                  # alışta bid, kapanışta ask
    Z['sat_orta']=(Z.m0-(Z.c1b+Z.c1a+Z.p1b+Z.p1a)/2)/Z.S0
    idx=C.index; mv=[]
    for _,z in Z.iterrows():
        try:
            i=idx.get_indexer([pd.Timestamp(z.d0)])[0]; j=idx.get_indexer([pd.Timestamp(z.d1)])[0]
            mv.append(abs(C[z.t].iloc[j]/C[z.t].iloc[i]-1) if i>=0 and j>=0 else np.nan)
        except Exception: mv.append(np.nan)
    Z['gercek']=mv; Z=Z.dropna(subset=['gercek']).sort_values('d0')
    Z['gecmis']=Z.groupby('t').gercek.transform(lambda s: s.shift(1).rolling(8,min_periods=3).mean())
    Z['date']=pd.to_datetime(Z.d0); out={'olay':int(len(Z)),'ort beklenen %':round(Z.beklenen.mean()*100,2),'ort gerçek %':round(Z.gercek.mean()*100,2)}
    def oz(z,k): 
        r=yarilar(z.assign(pnl=z[k]),lambda x: ozet(x.pnl))
        for h in r.values():
            if h: h['prim_basi_%']=round(float((z[k]/z.beklenen).mean()*100),1) if len(z) else None
        return r
    out['hep sat (kötü fiyat)']=oz(Z,'sat_kotu'); out['hep sat (orta fiyat)']=oz(Z,'sat_orta')
    for e in (1.0,1.2,1.5):
        m=Z.beklenen>Z.gecmis*e; out[f'beklenen>geçmiş×{e} sat (kötü fiyat)']=oz(Z[m],'sat_kotu')
        m=Z.beklenen<Z.gecmis/e; out[f'beklenen<geçmiş/{e} AL (kötü fiyat)']=oz(Z[m].assign(al=((Z.c1b+Z.p1b)-(Z.c0a+Z.p0a))[m]/Z.S0[m]),'al') if m.any() else None
    return out

if __name__=='__main__':
    C,IV,HV,E=yukle(sys.argv[1] if len(sys.argv)>1 else None)
    print('veri',C.shape,IV.notna().sum().sum(),'IV gözlem', None if E is None else len(E),'bilanço',file=sys.stderr)
    S=dict(aday1=aday1(C,IV,HV),aday2=aday2(C,IV,HV),aday3=aday3(C,IV,HV,E),aday3_gercek=aday3_gercek(C))
    json.dump(S,open(os.path.join(V,'sonuc.json'),'w'),ensure_ascii=False,indent=1,default=str)
    print(json.dumps(S,ensure_ascii=False,indent=1,default=str))
