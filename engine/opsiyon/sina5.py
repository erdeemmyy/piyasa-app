"""Beşinci tur (literatür 2): aylık ATM straddle getirilerinde kesit sinyalleri.
G1 Goyal-Saretto (2009): log(HV/IV) yüksek → straddle al, düşük → sat.
G2 Heston ve ark. (2023) opsiyon momentumu: geçmiş 6-12 ay straddle getirisi yüksek → al, düşük → sat.
G3 Cao-Han (2013): idiyosenkratik oynaklık yüksek → opsiyon pahalı (sat), düşük → al.
Straddle: ay başı ATM, 1 ay vade (21 işlem günü), fiyat = 2×BS_ATM(DoltHub IV), vadede ödeme |S1/S0-1|. Getiri prime göre.
Maliyet: straddle başına gidiş-dönüş MAL (varsayılan %8; ölçülen medyan alış-satış farkı ~%8-12). Uzun-kısa portföy iki bacak öder.
Kullanım: python sina5.py close.pkl"""
import os, sys, json, numpy as np, pandas as pd
from math import erf, sqrt
HERE=os.path.dirname(os.path.abspath(__file__)); V=os.path.join(HERE,'veri')
ETF={'SPY','QQQ','IWM','GLD','SLV','TLT','XLE','XLF','EEM'}
H=21; T=H/252
def atm(s): d=0.5*s*sqrt(T); return 2*(0.5*(1+erf(d/sqrt(2))))-1
atmv=np.vectorize(atm)
def main(close):
    C=pd.read_pickle(close); C.index=pd.to_datetime(C.index).tz_localize(None); C=C.dropna(how='all').ffill(limit=3)
    D=pd.read_csv(os.path.join(V,'iv.csv.gz'),parse_dates=['date'])
    IV=D.pivot_table(index='date',columns='t',values='iv').reindex(index=C.index,columns=C.columns).ffill(limit=5)
    R=np.log(C).diff(); hv12=R.rolling(252,min_periods=120).std()*sqrt(252)
    # idiyosenkratik oynaklık: son 21 gün, SPY'ye göre artık
    b=R.rolling(63).cov(R['SPY']).div(R['SPY'].rolling(63).var(),axis=0); res=R.sub(b.mul(R['SPY'],axis=0)); ivol=res.rolling(21).std()*sqrt(252)
    ab=C.index.to_series().groupby(C.index.to_period('M')).first().values
    stk=[t for t in C.columns if t not in ETF]
    rows=[]
    for d in ab:
        i=C.index.get_loc(d)
        if i+H>=len(C): break
        s0=C.iloc[i][stk]; s1=C.iloc[i+H][stk]; v=IV.loc[d,stk]
        ok=(s0>0)&(s1>0)&(v>0.03)
        p=pd.Series(atmv(v.where(ok,0.3).values),index=stk); r=(abs(s1/s0-1)/(2*p)-1).where(ok)
        for t in stk:
            if ok[t]: rows.append(dict(date=d,t=t,r=r[t],gs=np.log(hv12.at[d,t]/v[t]) if hv12.at[d,t]>0 else np.nan,ivol=ivol.at[d,t]))
    df=pd.DataFrame(rows).sort_values(['t','date'])
    df['mom']=df.groupby('t').r.transform(lambda s: s.shift(2).rolling(11,min_periods=6).mean())   # 12-2 ay
    out={'aylar':int(df.date.nunique()),'straddle_hepsi_ort_%':round(df.r.mean()*100,1)}
    for MAL in (0.0,0.08):
        for ad,f,yon in (('G1 HV/IV (Goyal-Saretto)','gs',1),('G2 opsiyon momentumu','mom',1),('G3 idiyosenkratik oynaklık (Cao-Han)','ivol',-1)):
            L=[]
            for d,g in df.dropna(subset=[f]).groupby('date'):
                if len(g)<30: continue
                q=pd.qcut(g[f].rank(method='first'),5,labels=False)
                ust=g.r[q==4].mean(); alt=g.r[q==0].mean()
                ls=(ust-alt) if yon>0 else (alt-ust); L.append(dict(date=d,ls=ls-2*MAL,uzun=(ust if yon>0 else alt)-MAL,kisa=-(alt if yon>0 else ust)-MAL))
            x=pd.DataFrame(L)
            def oz(z,k):
                s=z[k]*100
                return None if len(s)<6 else dict(ay=int(len(s)),ort=round(s.mean(),1),t=round(s.mean()/s.std()*sqrt(len(s)),2),isabet=round((s>0).mean()*100))
            out[f'{ad} | maliyet %{int(MAL*100)}']={k:{'2019-22':oz(x[x.date<'2023'],k),'2023-26':oz(x[x.date>='2023'],k)} for k in ('ls','uzun','kisa')}
    json.dump(out,open(os.path.join(V,'sonuc5.json'),'w'),ensure_ascii=False,indent=1)
    for k,v in out.items():
        if isinstance(v,dict):
            print(k); [print('   ',kk,vv) for kk,vv in v.items()]
        else: print(k,v)
if __name__=='__main__': main(sys.argv[1])
