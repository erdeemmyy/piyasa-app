"""Dördüncü tur: 3 aylık ATM call stratejileri ve takip (çıkış) kuralları.
Stratejiler: dip dönüşü (2000-26, IV ≈ hisse HV × VIX/SPY HV), trend (teknik olumlu, aylık, 2019-26, DoltHub IV).
Takip kuralları günlük BS yeniden fiyatlamayla sınanır: hiç dokunma / kademeli sat (+%50'de yarı, +%100'de kalanın yarısı) / stop (−%50) /
21 gün kala kapat / kademeli al (−%30'da yarım ekle, 45+ gün varsa). Maliyet: gidiş-dönüş primin %6'sı.
Kullanım: python sina4.py close_uzun.pkl"""
import os, sys, json, numpy as np, pandas as pd
from math import erf, sqrt
HERE=os.path.dirname(os.path.abspath(__file__)); V=os.path.join(HERE,'veri')
ETF={'SPY','QQQ','IWM','GLD','SLV','TLT','XLE','XLF','EEM','^VIX'}
from math import erf as _erf
_N=np.vectorize(lambda x: 0.5*(1+_erf(x/sqrt(2))))
class norm:
    cdf=staticmethod(_N)
def call(S,K,T,s):
    T=np.maximum(T,1e-6); s=np.maximum(s,1e-4); d1=(np.log(S/K)+0.5*s*s*T)/(s*np.sqrt(T)); return S*norm.cdf(d1)-K*norm.cdf(d1-s*np.sqrt(T))
H=63; MAL=0.06
KURAL=['tut','kademeli_sat','stop50','kapat21','kademeli_sat+stop','kademeli_al']
def yol(S,sig):
    """S: giriş günü dahil H+1 fiyat, sig: aynı günlerin IV'si. Döner: her kural için getiri (% ilk prim, maliyet dahil)."""
    K=S[0]; T=np.array([(H-i)/252 for i in range(H+1)]); P=call(S,K,T,sig); P[-1]=max(S[-1]-K,0); p0=P[0]
    out={}
    for k in KURAL:
        adet=1.0; nakit=0.0; maliyet=p0; sat1=sat2=al=False
        for i in range(1,H+1):
            r=P[i]/p0-1
            if k in('kademeli_sat','kademeli_sat+stop'):
                if not sat1 and r>=0.5: nakit+=0.5*adet*P[i]; adet*=0.5; sat1=True
                elif sat1 and not sat2 and r>=1.0: nakit+=0.5*adet*P[i]; adet*=0.5; sat2=True
            if k in('stop50','kademeli_sat+stop') and r<=-0.5: nakit+=adet*P[i]; adet=0; break
            if k=='kapat21' and H-i<=21: nakit+=adet*P[i]; adet=0; break
            if k=='kademeli_al' and not al and r<=-0.3 and H-i>=45: adet+=0.5; maliyet+=0.5*P[i]; al=True
        nakit+=adet*P[-1] if adet>0 else 0
        out[k]=(nakit/maliyet-1-MAL)*100
    return out
def oz(s):
    s=pd.Series(s).dropna()
    return None if len(s)<15 else dict(n=int(len(s)),ort=round(s.mean(),1),medyan=round(s.median(),1),isabet=round((s>0).mean()*100),p10=round(s.quantile(.1)),p90=round(s.quantile(.9)))
def teknik(C):
    s50=C.rolling(50).mean(); s200=C.rolling(200).mean(); return (C>s50)&(s50>s200)&(C/C.shift(63)-1>0)

if __name__=='__main__':
    CL=pd.read_pickle(sys.argv[1]); CL.index=pd.to_datetime(CL.index).tz_localize(None)
    spy=CL['SPY']; vix=CL['^VIX']; R=np.log(CL).diff(); hv=R.rolling(20).std()*sqrt(252); oran=((vix/100)/hv['SPY']).clip(lower=0.8)
    TK=teknik(CL); stk=[t for t in CL.columns if t not in ETF]; idx=CL.index
    # dip sinyalleri (sina3 ile aynı)
    dd=spy/spy.rolling(252,min_periods=60).max()-1; s20=spy.rolling(20).mean()
    panik=((dd<=-0.10)&(vix>=30)).rolling(20,min_periods=1).max().astype(bool); sg=panik&(spy>s20)&~(panik&(spy>s20)).shift(1,fill_value=False)
    ayik=[]
    for g in sg[sg].index:
        if not ayik or (g-ayik[-1]).days>60: ayik.append(g)
    IVD=pd.read_csv(os.path.join(V,'iv.csv.gz'),parse_dates=['date']).pivot_table(index='date',columns='t',values='iv').reindex(index=idx,columns=CL.columns).ffill(limit=5)
    res={}
    for ad,gunler,ivkaynak,filt in (('dip',ayik,'vekil',None),('trend',list(idx.to_series().groupby(idx.to_period('M')).first().loc['2019-03':].values),'dolt','tek')):
        rows=[]
        for g in gunler:
            i=idx.get_loc(pd.Timestamp(g))
            if i+H>=len(idx): continue
            for t in stk:
                if filt and not TK[t].iloc[i]: continue
                S=CL[t].iloc[i:i+H+1].values
                if np.isnan(S).any() or S[0]<=0: continue
                if ivkaynak=='vekil': sig=(hv[t].iloc[i:i+H+1]*oran.iloc[i:i+H+1]).values
                else: sig=IVD[t].iloc[i:i+H+1].values
                if np.isnan(sig).any() or (sig<=0).any(): continue
                o=yol(S,sig); o.update(date=idx[i],t=t,hisse=(S[-1]/S[0]-1)*100); rows.append(o)
        df=pd.DataFrame(rows); yari=pd.Timestamp('2013-01-01') if ad=='dip' else pd.Timestamp('2023-01-01')
        res[ad]={'sinyal':len(gunler),'islem':len(df)}
        for k in KURAL+['hisse']:
            res[ad][k]={'hepsi':oz(df[k]),'ilk':oz(df[df.date<yari][k]),'son':oz(df[df.date>=yari][k])}
    json.dump(res,open(os.path.join(V,'sonuc4.json'),'w'),ensure_ascii=False,indent=1,default=str)
    for ad,v in res.items():
        print(ad,v['sinyal'],v['islem'])
        for k in KURAL+['hisse']: print(f"  {k:20s} {v[k]['hepsi']}  ilk {v[k]['ilk'] and v[k]['ilk']['ort']} son {v[k]['son'] and v[k]['son']['ort']}")
