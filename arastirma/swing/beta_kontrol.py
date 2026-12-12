import numpy as np, pandas as pd
from swing import veri, gostergeler as g
p1=veri.panel_yukle('data/evren1.pkl'); p2=veri.panel_yukle('data/evren2.pkl')
spy=p1['Close']['SPY']
C=pd.concat([p1['Close'].drop(columns=['SPY','QQQ','IWM','DIA','^VIX']),p2['Close']],axis=1)
H=pd.concat([p1['High'].drop(columns=['SPY','QQQ','IWM','DIA','^VIX']),p2['High']],axis=1)
L=pd.concat([p1['Low'].drop(columns=['SPY','QQQ','IWM','DIA','^VIX']),p2['Low']],axis=1)
C=C.loc['1999':]; spy=spy.reindex(C.index); H=H.reindex(C.index); L=L.reindex(C.index)
r=C.pct_change(fill_method=None); m=spy.pct_change()
cov=(r.mul(m,axis=0)).rolling(252,min_periods=200).mean()-r.rolling(252,min_periods=200).mean().mul(m.rolling(252,min_periods=200).mean(),axis=0)
beta=cov.div(m.rolling(252,min_periods=200).var(ddof=0),axis=0)
vol=r.rolling(60).std()*np.sqrt(252)
mx=r.rolling(21).max()
mom=g.momentum_12_1(C); sma200=g.sma(C,200)
trend=spy>g.sma(spy,200)
rows=[]
for H_ in [5,21]:
    fr=C.shift(-H_)/C-1; fm=spy.shift(-H_)/spy-1
    dates=C.index[(C.index>='2001-01-01')][::H_]
    dates=[d for d in dates if d<=C.index[-H_-1]]
    for d in dates:
        b=beta.loc[d].dropna(); f=fr.loc[d].reindex(b.index).dropna(); b=b[f.index]
        if len(b)<100: continue
        q=pd.qcut(b.rank(method='first'),5,labels=[1,2,3,4,5])
        for k in range(1,6):
            rows.append(dict(H=H_,d=d,trend=bool(trend.loc[d]),piyasa_yukari=bool(fm.loc[d]>0),q=k,beta=b[q==k].mean(),ret=f[q==k].mean(),spy=fm.loc[d],donem='2001-18' if d.year<=2018 else '2019-26'))
D=pd.DataFrame(rows)
pd.set_option('display.width',200)
for H_ in [5,21]:
    x=D[D.H==H_]
    print(f'\n=== {H_} gun ileri, beta quintile ===')
    agg=lambda y:pd.Series(dict(beta=y.beta.mean(),ort=y.ret.mean()*100,sharpe=y.ret.mean()/y.ret.std()*np.sqrt(252/H_),isabet=(y.ret>0).mean()*100,n=len(y)))
    print('tum'); print(x.groupby('q').apply(agg).round(2).to_string())
    print('donem'); print(x.groupby(['donem','q']).apply(agg)[['ort','sharpe']].unstack(0).round(2).to_string())
    print('SPY>SMA200 trend'); print(x.groupby(['trend','q']).apply(agg)[['ort','sharpe']].unstack(0).round(2).to_string())
    print('ex-post piyasa yonu (islenebilir degil)'); print(x.groupby(['piyasa_yukari','q']).apply(agg)['ort'].unstack(0).round(2).to_string())
# short adaylari: 21g ileri
rows=[]
fr=C.shift(-21)/C-1; fm=spy.shift(-21)/spy-1
for d in [d for d in C.index[C.index>='2001-01-01'][::21] if d<=C.index[-22]]:
    f=fr.loc[d]; ok=f.notna()&mom.loc[d].notna()&mx.loc[d].notna()
    if ok.sum()<100: continue
    mo=mom.loc[d][ok]; f=f[ok]; below=(C.loc[d][ok]<sma200.loc[d][ok]); mxx=mx.loc[d][ok]; v=vol.loc[d][ok]
    def add(nm,mask):
        if mask.sum()>=5: rows.append(dict(d=d,grup=nm,ret=f[mask].mean()-fm.loc[d],abs=f[mask].mean(),n=mask.sum(),trend=bool(trend.loc[d]),donem='2001-18' if d.year<=2018 else '2019-26'))
    add('hepsi',ok[ok])
    add('mom_alt20',mo<=mo.quantile(.2))
    add('mom_alt20_SMA200alti',(mo<=mo.quantile(.2))&below)
    add('mom_alt20_SMA200alti_MAXust',(mo<=mo.quantile(.2))&below&(mxx>=mxx.quantile(.6)))
    add('vol_ust20',v>=v.quantile(.8))
    add('mom_ust20',mo>=mo.quantile(.8))
S=pd.DataFrame(rows)
print('\n=== 21g ileri getiri, SPY uzerine fark (%), short adaylari ===')
print(S.groupby(['grup','donem']).ret.mean().mul(100).unstack().round(2).to_string())
print('SPY trend ayrimi (tum donem)'); print(S.groupby(['grup','trend']).ret.mean().mul(100).unstack().round(2).to_string())
print('mutlak getiri, trend ayrimi'); print(S.groupby(['grup','trend'])['abs'].mean().mul(100).unstack().round(2).to_string())
print('short icin SPY ustu fark < 0 olan ay orani'); print(S.groupby(['grup']).ret.apply(lambda s:(s<0).mean()*100).round(1).to_string())
D.to_csv('sonuclar/beta_kontrol.csv',index=False); S.to_csv('sonuclar/short_kontrol.csv',index=False)
