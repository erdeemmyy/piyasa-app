"""#32c. python volume32.py basket yahoo.csv. Same pinned engine and
inputs as tech32.py and check32.py. Reused 2013-18. Inspired by
https://qullamaggie.com/my-3-timeless-setups-that-have-made-me-tens-of-millions/
Proxy only. Test removing 1.3x volume conditional on narrowing ranges
and rising lows. Require more wins and no lower hit rate, terminal NAV or
worse DD in BOTH epochs per horizon (Tech primary). Diagnostic all sectors.
Event counts overlap. Same next-open single-position portfolio, rank by
prior 63d return, no volume in ranking. Same costs as check32.
"""
from tech32 import sector,mid,hits,ind,setup
import pandas as pd
import numpy as np
from pathlib import Path
import sys
def run():
    spy=pd.read_csv(sys.argv[2],index_col=0,parse_dates=True).SPY.dropna().loc['2013-02-08':'2018-02-07']
    rows=[]
    prices={}
    for f in sorted(Path(sys.argv[1]).glob('*_data.csv'))+[Path('NVDA.csv')]:
        name=f.stem.split('_')[0]
        if name not in sector: raise ValueError(name)
        raw=pd.read_csv(f,index_col=0)
        raw.index=pd.to_datetime(raw.index,format='%d-%m-%Y' if name=='NVDA' else '%Y-%m-%d')
        d=raw.rename(columns=str.title).reindex(spy.index)
        cols=['Open','High','Low','Close','Volume']
        good=d[cols].gt(0).all(axis=1)&(d.High>=d[['Open','Close']].max(axis=1))&(d.Low<=d[['Open','Close']].min(axis=1))
        x=ind(d.loc[good,cols])
        prices[name]=d
        if len(x)<91: continue
        top=x.High.shift().rolling(20).max()
        rng=(x.High-x.Low)/x.Close

        quality=(rng.rolling(5).mean().shift()<rng.rolling(15).mean().shift(6)) & (
            x.Low.rolling(5).min().shift()>x.Low.rolling(15).min().shift(6))
        liquid=(x.Close*x.Volume).rolling(20).mean().shift()>=20e6
        flags=(x.Close>top)&(x.Close>x.EMA20)&liquid&(x.Close>=5)&(x.Open<1.10*x.Close.shift())
        strength=x.Close.pct_change(63).shift()
        for i in np.flatnonzero(flags.to_numpy()):
            if i<79: continue
            high=x.Volume.iloc[i]>1.3*x.VMA.iloc[i]
            if not high and not quality.iloc[i]: continue
            b=next((v for v in setup(x.iloc[:i+1],0) if v['side']=='LONG' and v['type']=='Kırılım'),None)
            if not b: continue
            epoch=int(x.index[i].year>=2016)
            for h in [10,40]:
                if i+h>=len(x) or (x.index[i+h].year>=2016)!=epoch: continue
                if spy.index.get_loc(x.index[i+h])-spy.index.get_loc(x.index[i-79])!=79+h: continue
                path=x.iloc[i+1:i+h+1]
                win,deep=[hits(path,b['stop'],b[k]) for k in ('t1','t2')]
                inv=b['t2']<=b['t1']
                if inv and h==10: print('inverted',name,x.index[i].date(),b['entry'],b['stop'],b['t1'],b['t2'])
                only=deep==1 and win!=1
                if only: assert inv
                win=hits(path,b['stop'],min(b['t1'],b['t2']))
                assert deep!=1 or win==1
                rows.append(dict(symbol=name,sector=sector[name],h=h,epoch=epoch,
                    inv=inv,only=only,high=bool(high),quality=bool(quality.iloc[i]),win=win,deep=deep,
                    start=x.index[i+1],end=x.index[i+h],strength=strength.iloc[i],
                    stop=b['stop'],target=b['t1']))
    return pd.DataFrame(rows),prices,spy

def account(g,prices,spy,guard):
    nav=pd.Series(500.,index=spy.index)
    free=spy.index[0]
    cash=500.
    pnl=[]
    invested=0
    for row in g.sort_values(['start','strength','symbol'],ascending=[True,False,True]).drop_duplicates('start').itertuples():
        if row.start<=free: continue
        d=prices[row.symbol].loc[row.start:row.end]
        assert len(d)==row.h and not d[['Open','Close']].isna().any().any()
        p=d.Open.iloc[0]
        if guard and not row.stop<p<row.target: continue
        if cash<10: break
        q=np.floor((cash-1.50)/(p*1.001)*1e6)/1e6
        if q<=0: break
        rest=cash-q*p*1.001-1.50
        assert rest>=-1e-8
        j=np.flatnonzero((d.Close<=row.stop)|(d.Close>=row.target))
        early=len(j)>0 and j[0]+1<len(d)
        k=j[0]+1 if early else len(d)-1
        sell=d.Open.iloc[k] if early else d.Close.iloc[k]
        free=d.index[k]
        nav.loc[d.index[:k]]=rest+q*d.Close.iloc[:k]
        new=rest+q*sell*.999-1.50
        assert new>=0
        pnl.append(new-cash)
        cash=new
        nav.loc[free:]=cash
        invested+=k+int(not early)
    return stats(nav),len(pnl),sum(v<0 for v in pnl),round(min(pnl,default=0),2),round(invested/len(nav)*100,1)

def stats(nav):
    r=nav.pct_change().dropna()
    return np.round([nav.iloc[-1],100*((nav.iloc[-1]/500)**(365.25/(nav.index[-1]-nav.index[0]).days)-1),
        100*(nav/nav.cummax()-1).min(),np.sqrt(252)*r.mean()/r.std()],3)


if __name__=='__main__':
    z,prices,spy=run()
    print('issues',z.groupby('h')[['inv','only']].sum())
    for name,group in [('Tech',z[z.sector=='Tech']),('All',z),('CleanTech',z[(z.sector=='Tech')&~z.inv]),('CleanAll',z[~z.inv])]:

        for h in (10,40):
            passes=[]
            for ep in [0,1,2]:
                u=group[group.h==h]
                cal=spy
                if ep!=2:
                    u=u[u.epoch==ep]
                    cal=spy[(spy.index.year>=2016)==bool(ep)]
                metrics=[]
                for label,v in [('volume',u[u.high]),('both',u[u.quality & u.high]),('quality',u[u.quality])]:
                    stat,n,loss,worst,exposure=account(v,prices,cal,False)
                    metrics.append([v.win.sum(),v.win.mean(),stat[0],stat[2]])
                    print(name,h,ep,label,len(v),v.win.count(),int(v.win.sum()),int(v.deep.sum()),
                          '%.1f'%(100*v.win.mean()),stat.round(2).tolist(),n,int(loss),float(worst),float(exposure))
                a,b=np.array(metrics[1:])
                passes.append(b[0]>a[0] and (b[1:]>=a[1:]).all())
            print('pass',all(passes[:2]))
import trade_engine as te
import pandas as pd
from unittest.mock import patch
from tech32 import hits

def test():
    x=pd.DataFrame(dict(Open=[99.]*80,Close=[99.]*79+[100.],
                        High=[99.5]*79+[101.],Low=[98.]*80,Volume=[100]*79+[200]))
    with patch.object(te,'_pivots',return_value=[(5,'H',120.)]):
        b=next(s for s in te.setup(te.ind(x),0) if s['type']=='Kırılım')
    print(b['entry'],b['stop'],b['t1'],b['t2'])
    assert b['entry']<b['t2']<b['t1']
    d=pd.DataFrame([dict(Open=100.,High=110.,Low=99.)])
    assert hits(d,b['stop'],b['t1'])==0 and hits(d,b['stop'],b['t2'])==1
    assert hits(d,b['stop'],min(b['t1'],b['t2']))==1

if __name__=='__main__':
    test()

# Prior #32b tech filters 0/2 financial. #32c 0/2 tech and 0/2 pooled.
# 40d technology both vs quality alone 76/225 ->398/967, $704.93 ->816.34.
# 2013-15 $974.26 ->582.54, 2016-18 $341.53 ->690.96, each from $500.
# All sectors $246.60 ->100.47. Inverted/flat H2 31/28 windows;
# excluding those leaves tech unchanged. Next: intraday delay vs daily gate.
