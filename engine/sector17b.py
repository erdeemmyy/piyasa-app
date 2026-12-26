"""26 Dec 2026 #17. python engine/sector17b.py yahoo.csv [path/to/sektor_teyit.py]
Alongside sector17.py (83604f7c). Optional Claude code and kucuk500.py from 4c9e6e64.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
Stivers & Sun (2010), Cross-Sectional Return Dispersion and Time Variation
in Value and Momentum Premiums. Adapt stock hypothesis to 9 sector ETFs.
Hypothesis: recent high dispersion weakens momentum. Delay band changes
when SD of 21-session returns exceeds median of previous quarterly SDs.
Prior observations from 2000, decisions 2010-25 (reused), no threshold sweep.
Require net terminal above ungated, static nine and SPY, Sharpe0 and DD
no worse than band, beat >=95% circular shifts of the 63 optional decisions.
Diagnostic shifts preserve trade opportunities not actual turnover, no p-value.
"""
from decimal import Decimal as D
import runpy,sys
import numpy as np
import pandas as pd
from sector17 import secs,rank,summary,simulate

def signals(y):
    if (not y.index.is_unique or not y.index.is_monotonic_increasing or
        not np.isfinite(y.values).all() or (y<=0).any().any()):
        raise ValueError('incomplete or invalid prices')
    times=y.groupby(y.index.to_period('Q')).head(1).index
    disp=(y[secs].shift(1)/y[secs].shift(22)).std(axis=1,skipna=False).loc[times]
    limit=disp.shift(1).expanding(min_periods=32).median()
    use=disp.loc['2010':'2025']
    threshold=limit.reindex(use.index)
    if use.isna().any() or threshold.isna().any():
        raise ValueError('insufficient history')
    score=rank(y)
    orders={d:sorted(secs,key=lambda x:(-score.at[d,x],x)) for d in use.index}
    return orders,(use<=threshold).to_numpy()[1:]

def gated(orders,mask):
    return {d:orders[d] for d,allow in zip(orders,[True,*mask],strict=True) if allow}

def annual(v):
    a=v.groupby(v.index.year).last()
    return a/a.shift(fill_value=500)-1

def main():
    raw=pd.read_csv(sys.argv[1],index_col=0,parse_dates=True)[['SPY']+secs]
    y=raw.loc['2000':'2025'].dropna(subset=['SPY']).round(6)
    d=y.loc['2010':]
    orders,mask=signals(y)
    assert len(d)==4024 and len(mask)==63
    # Verify a current or future price never changes the decision.
    for i,dt in enumerate(orders):
        hist=y.loc[:dt].iloc[:-1][secs]
        ranks=(hist.iloc[-1]/hist.iloc[-127]).sort_values(ascending=False)
        assert orders[dt]==list(ranks.index)
        if i:
            sample=[]
            for pos in np.flatnonzero(~hist.index.to_period('Q').duplicated()):
                if pos>=22:
                    sample.append((hist.iloc[pos-1]/hist.iloc[pos-22]).std())
            assert mask[i-1]==((hist.iloc[-1]/hist.iloc[-22]).std()<=np.median(sample))
    active=gated(orders,mask)
    print('allowed decisions incl first',len(active))
    rows={}
    curves={}
    variants={'spy':('spy',orders),'nine':('nine',orders),'band':('band',orders),'filter':('band',active)}
    for label,(mode,plan) in variants.items():
        v,n,c=simulate(d,plan,mode)
        curves[label]=v
        rows[label]=summary(v)+[n,c]
        print(label,np.round(rows[label],5))
        if mode=='band':
            print('no fixed/no costs',simulate(d,plan,mode,None,D(0))[0].iloc[-1],
                  simulate(d,plan,mode,None,D(0),D(0))[0].iloc[-1])
    assert [rows[k][0] for k in ('spy','nine','band')]==[3988.39,3250.16,2738.12]
    if len(sys.argv)>2:
        other=runpy.run_path(sys.argv[2])
        y2=other['oku'](sys.argv[1])
        independently_ranked=other['kararlar'](y2)
        assert orders==independently_ranked
        for label,(mode,plan) in variants.items():
            res=other['oyna'](y2,{dt:independently_ranked[dt] for dt in plan},
                dict(spy='spy',nine='dokuz',band='bant')[mode],'2010','2025',pay=D('.01'))
            assert float(res['son'])==rows[label][0] and res['emir']==rows[label][7]
        print('Claude check: ranks and four accounts OK, supplied filter')
    # Faster diagnostic using event rows only. NAV endpoints must match.
    event=d.loc[[*orders,d.index[-1]]]
    endpoints=[]
    for shift in range(len(mask)):
        plan=gated(orders,np.roll(mask,shift))
        endpoints.append(simulate(event,plan,'band')[0].iloc[-1])
    assert endpoints[0]==rows['filter'][0]
    fraction=np.mean(np.array(endpoints[1:])<endpoints[0])
    print('shifts beaten',sum(x<endpoints[0] for x in endpoints[1:]),len(endpoints)-1,'median',np.median(endpoints[1:]))
    a=pd.DataFrame({k:annual(v) for k,v in curves.items()})
    print('annual wins',a.lt(a['filter'],axis=0).sum().to_dict())
    print('subperiod growth factors',[(1+h).prod().round(4).to_dict() for h in (a.iloc[:8],a.iloc[8:])])
    print(pd.DataFrame(curves).groupby(d.index.year).last().round(2).to_string())
    f,b=rows['filter'],rows['band']
    print('pass',f[0]>max(rows[k][0] for k in ('spy','nine','band')) and f[4]>=b[4] and f[2]>=b[2] and fraction>=.95)
if __name__=='__main__':
    main()

# 2026-12-26 #17 log. 83604f7c retention alone failed vs both passive accounts.
# One new hypothesis, one failure (two consecutive sector candidates failed).
# Filter vs band 2534.02/2738.12, orders 68/90, fees 137.12/193.95.
# 7/16 calendar wins vs band, 6/16 vs SPY. Only 12/62 shifted masks beaten.
# First eight years growth 2.295 vs 2.198, last eight 2.209 vs 2.491.
# No costs 2938.95 vs 3274.10. Claude ledger check uses our filter dates.
# No live quotes, no cash yield. Adjusted-close proxies, 6dp shares, no top-ups.
# Next: does sector dispersion predict next-month realized index volatility
# conditional on VIX, rather than the relative ranking of sector returns?
