"""Üçüncü tur: (C) bilanço öncesi CALL alımı: iyi bilanço ihtimali (geçmiş sürpriz) + teknik olumlu filtreleri,
(D) piyasa dibi sinyalinden sonra 3 aylık CALL alımı (teknik olumlu filtreli).
Fiyatlama: Black-Scholes, IV = DoltHub IV (C) / hisse HV × (VIX / SPY HV) yaklaşımı (D). Maliyet varsayımı açıkça yazılır.
C ayrıca gerçek zincir fiyatlarıyla (bilanco_zincir.csv.gz) kontrol edilir.
Kullanım: python sina3.py close.pkl close_uzun.pkl eps.pkl"""
import os, sys, json, numpy as np, pandas as pd
from math import erf, sqrt, log, exp
HERE=os.path.dirname(os.path.abspath(__file__)); V=os.path.join(HERE,'veri')
ETF={'SPY','QQQ','IWM','GLD','SLV','TLT','XLE','XLF','EEM'}
N=np.vectorize(lambda x: 0.5*(1+erf(x/sqrt(2))))
def call(S,K,T,s):
    S,K,T,s=map(np.asarray,(S,K,T,s)); T=np.maximum(T,1e-6); s=np.maximum(s,1e-4)
    d1=(np.log(S/K)+0.5*s*s*T)/(s*np.sqrt(T)); return S*N(d1)-K*N(d1-s*np.sqrt(T))
def oz(s):
    s=pd.Series(s).dropna()
    return None if len(s)<15 else dict(n=int(len(s)),ort=round(s.mean(),1),medyan=round(s.median(),1),isabet=round((s>0).mean()*100),en_kotu=round(s.min()))
def yari(df,k):
    return {'2019-22' if df.date.min().year>=2019 else 'ilk yarı':oz(df[df.date<YARI][k]),'son yarı':oz(df[df.date>=YARI][k])}
def teknik(C):
    s50=C.rolling(50).mean(); s200=C.rolling(200).mean(); mom=C/C.shift(63)-1
    return (C>s50)&(s50>s200)&(mom>0)

def C_test(Cl,eps):
    global YARI; YARI=pd.Timestamp('2023-01-01')
    iv=pd.read_csv(os.path.join(V,'iv.csv.gz'),parse_dates=['date']).pivot_table(index='date',columns='t',values='iv')
    Cl.index=pd.to_datetime(Cl.index).tz_localize(None); iv=iv.reindex(index=Cl.index,columns=Cl.columns).ffill(limit=3); TK=teknik(Cl); idx=Cl.index
    e=eps.dropna(subset=['Reported EPS','EPS Estimate']).copy()
    e['ts']=pd.to_datetime(e['Earnings Date'],utc=True).dt.tz_convert('America/New_York')
    e['after']=e.ts.dt.hour>=12; e['gun']=e.ts.dt.tz_localize(None).dt.normalize()
    e['beat']=(e['Reported EPS']>e['EPS Estimate']).astype(int)
    e=e.sort_values('gun'); e['beat4']=e.groupby('t').beat.transform(lambda s: s.shift(1).rolling(4,min_periods=4).sum())
    rows=[]; H=21
    for _,r in e.iterrows():
        t=r.t
        if t not in Cl.columns or t in ETF: continue
        j=idx.searchsorted(r.gun)+(1 if r.after else 0); i=j-1
        if i<200 or j>=len(idx) or idx[i]<pd.Timestamp('2019-03-01'): continue
        S0,S1,v0,v1=Cl[t].iloc[i],Cl[t].iloc[j],iv[t].iloc[i],iv[t].iloc[j]
        if not(S0>0 and S1>0 and v0>0 and v1>0): continue
        p0=float(call(S0,S0,H/252,v0)); p1=float(call(S1,S0,(H-1)/252,v1))
        rows.append(dict(date=idx[i],t=t,call=(p1/p0-1)*100,hisse=(S1/S0-1)*100,tek=bool(TK[t].iloc[i]),beat4=r.beat4,beat=r.beat,sur=r['Surprise(%)']))
    df=pd.DataFrame(rows); M=10  # gidiş-dönüş maliyet varsayımı: primin %10'u (gerçek ATM call alış-satış farkı medyanı ~%10-12)
    df['call_net']=df.call-M
    out={'olay':int(len(df)),'maliyet_varsayimi_%':M}
    G={'hepsi':df.index==df.index,'teknik olumlu':df.tek,'son 4 bilançoda 4 beat':df.beat4==4,'teknik olumlu + 4 beat':df.tek&(df.beat4==4),
       'teknik olumsuz':~df.tek,'(bilgi) bilanço gerçekten beat':df.beat==1}
    for k,m in G.items(): out[k]={'call_net':yari(df[m],'call_net'),'hisse':yari(df[m],'hisse'),'beat_orani':round(df[m].beat.mean()*100)}
    # gerçek fiyat kontrolü
    p=os.path.join(V,'bilanco_zincir.csv.gz')
    if os.path.exists(p):
        Z=pd.read_csv(p); Z=Z[Z.ok==1].copy()
        for c in ('c0b','c0a','c1b','c1a'): Z[c]=pd.to_numeric(Z[c])
        Z=Z[(Z.c0a>0)]; Z['gercek_kotu']=(Z.c1b/Z.c0a-1)*100; Z['gercek_orta']=((Z.c1b+Z.c1a)/(Z.c0b+Z.c0a)-1)*100
        Z['date']=pd.to_datetime(Z.d0)
        Z=Z.merge(df[['date','t','tek','beat4']],on=['date','t'],how='left')
        out['gercek_fiyat']={k:{'orta':oz(Z[m].gercek_orta),'kotu':oz(Z[m].gercek_kotu)} for k,m in
                             {'hepsi':Z.index==Z.index,'teknik olumlu':Z.tek==True,'4 beat':Z.beat4==4,'teknik+4 beat':(Z.tek==True)&(Z.beat4==4)}.items()}
    return out

def D_test(CL):
    global YARI; YARI=pd.Timestamp('2013-01-01')
    CL.index=pd.to_datetime(CL.index).tz_localize(None); spy=CL['SPY']; vix=CL['^VIX']
    dd=spy/spy.rolling(252,min_periods=60).max()-1; s20=spy.rolling(20).mean()
    panik=((dd<=-0.10)&(vix>=30)).rolling(20,min_periods=1).max().astype(bool)
    sinyal=panik&(spy>s20)&~(panik&(spy>s20)).shift(1,fill_value=False)
    gun=list(sinyal[sinyal].index); ayik=[]
    for g in gun:
        if not ayik or (g-ayik[-1]).days>60: ayik.append(g)
    R=np.log(CL).diff(); hv=R.rolling(20).std()*sqrt(252); oran=(vix/100)/hv['SPY']
    TK=teknik(CL); idx=CL.index; H=63; rows=[]
    stk=[t for t in CL.columns if t not in ETF and t!='^VIX']
    for g in ayik:
        i=idx.get_loc(g)
        if i+H>=len(idx): continue
        for t in stk:
            S0,S1,h=CL[t].iloc[i],CL[t].iloc[i+H],hv[t].iloc[i]
            if not(S0>0 and S1>0 and h>0): continue
            sg=float(h*max(oran.iloc[i],0.8))
            p0=float(call(S0,S0,0.25,sg)); pay=max(S1-S0,0)
            rows.append(dict(date=g,t=t,call=(pay/p0-1)*100-6,hisse=(S1/S0-1)*100,tek=bool(TK[t].iloc[i])))
    df=pd.DataFrame(rows)
    out={'sinyal_gunleri':[str(x.date()) for x in ayik],'kural':'S&P 500 son 20 günde zirveden en az %10 aşağıda ve VIX>=30 olmuş, kapanış 20 günlük ortalamanın üstüne dönmüş','maliyet_%':6,
         'not':'IV yaklaşımı: hisse 20g HV × (VIX / SPY 20g HV); 3 aylık ATM call vadeye kadar tutulur'}
    for k,m in {'hepsi':df.index==df.index,'teknik olumlu':df.tek,'teknik olumsuz':~df.tek}.items():
        x=df[m]; ev=x.groupby('date')[['call','hisse']].mean()
        out[k]={'islem':{'call':oz(x.call),'hisse':oz(x.hisse)},'sinyal_basi_ort':ev.round(1).reset_index().astype(str).values.tolist()}
    return out

if __name__=='__main__':
    Cl=pd.read_pickle(sys.argv[1]); CL=pd.read_pickle(sys.argv[2]); eps=pd.read_pickle(sys.argv[3])
    S=dict(C=C_test(Cl,eps),D=D_test(CL)); json.dump(S,open(os.path.join(V,'sonuc3.json'),'w'),ensure_ascii=False,indent=1,default=str)
    print(json.dumps(S,ensure_ascii=False,indent=1,default=str))
