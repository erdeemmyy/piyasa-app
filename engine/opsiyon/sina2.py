"""İkinci tur sınama: (A) bilanço öncesi straddle alımı, (B) put eğimi sinyali. Girdi: veri/bilanco_once.csv.gz, veri/egim.csv.gz, Yahoo kapanışları.
Kullanım: python sina2.py [close.pkl]"""
import os, sys, json, numpy as np, pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); V=os.path.join(HERE,'veri')
ETF={'SPY','QQQ','IWM','GLD','SLV','TLT','XLE','XLF','EEM'}
def yarilar(df,f): return {'2019-22':f(df[df.date<'2023-01-01']),'2023-26':f(df[df.date>='2023-01-01'])}
def ozet(s):
    s=pd.Series(s).dropna()
    return None if len(s)<10 else dict(n=int(len(s)),ort=round(s.mean(),2),medyan=round(s.median(),2),isabet=round((s>0).mean()*100,1),en_kotu=round(s.min(),1))

def A():
    Z=pd.read_csv(os.path.join(V,'bilanco_once.csv.gz')); Z=Z[Z.ok==1].copy()
    for c in ('c0b','c0a','p0b','p0a','c1b','c1a','p1b','p1a','iv0','iv1'): Z[c]=pd.to_numeric(Z[c])
    Z=Z[(Z.c0a>0)&(Z.p0a>0)&(Z.c1b>=0)&(Z.p1b>=0)]
    a0=Z.c0a+Z.p0a; b0=Z.c0b+Z.p0b; a1=Z.c1a+Z.p1a; b1=Z.c1b+Z.p1b; m0=(a0+b0)/2; m1=(a1+b1)/2
    Z['fark']=(a0-b0)/m0*100
    Z['orta']=(m1-m0)/m0*100                                   # % prim
    Z['ceyrek']=((m1-(a1-b1)/4)-(m0+(a0-b0)/4))/m0*100
    Z['kotu']=(b1-a0)/m0*100                                   # alışta ask, satışta bid
    Z['date']=pd.to_datetime(Z.d0); out={'olay':int(len(Z)),'yillar':Z.date.dt.year.value_counts().sort_index().to_dict(),'fark_medyan_%':round(Z.fark.median(),1)}
    for k in ('orta','ceyrek','kotu'): out[k]=yarilar(Z,lambda x: ozet(x[k]))
    L=Z[Z.fark<=Z.fark.median()]
    for k in ('orta','ceyrek','kotu'): out['likit yarı '+k]=yarilar(L,lambda x: ozet(x[k]))
    return out

def B(C):
    E=pd.read_csv(os.path.join(V,'egim2.csv.gz'),parse_dates=['date']).dropna()
    E=E[~E.t.isin(ETF)&(E.p25d.abs().between(0.15,0.35))]
    E['egim']=E.p25-E.catm; E['cp']=E.catm-E.patm
    C.index=pd.to_datetime(C.index).tz_localize(None); idx=C.index; res={}
    for h in (21,63,126):
        rows=[]
        for d,g in E.groupby('date'):
            i=idx.searchsorted(d)
            if i+h>=len(idx): continue
            r=(C.iloc[i+h]/C.iloc[i]-1).reindex(g.t).values
            gg=g.assign(r=r).dropna(subset=['r'])
            if len(gg)<30: continue
            for f in ('egim','cp'):
                q=pd.qcut(gg[f].rank(method='first'),5,labels=False)
                rows.append(dict(date=d,f=f,ust=gg.r[q==4].mean(),alt=gg.r[q==0].mean(),hep=gg.r.mean()))
        df=pd.DataFrame(rows)
        for f in ('egim','cp'):
            x=df[df.f==f].copy(); x['ls']=x.alt-x.ust if f=='egim' else x.ust-x.alt   # egim: düz - dik ; cp: pahalı call - pahalı put
            x['dik_fazla']=(x.ust-x.hep) if f=='egim' else (x.alt-x.hep)              # en kötü beklenen dilimin ortalamaya göre farkı
            def m(z,k):
                s=z[k]*100
                if len(s)<6: return None
                return dict(ay=int(len(s)),ort=round(s.mean(),2),t=round(s.mean()/s.std()*np.sqrt(len(s)),2) if s.std()>0 else 0,isabet=round((s>0).mean()*100))
            res[f'{f} {h}g']={k:yarilar(x,lambda z,k=k: m(z,k)) for k in ('ls','dik_fazla')}
    return res

if __name__=='__main__':
    C=pd.read_pickle(sys.argv[1]) if len(sys.argv)>1 else None
    if C is None:
        import yfinance as yf; from dolt_cek import EVREN; C=yf.download(EVREN,start='2018-06-01',auto_adjust=True,progress=False)['Close']
    S=dict(A=A(),B=B(C)); json.dump(S,open(os.path.join(V,'sonuc2.json'),'w'),ensure_ascii=False,indent=1,default=str)
    print(json.dumps(S,ensure_ascii=False,indent=1,default=str))
