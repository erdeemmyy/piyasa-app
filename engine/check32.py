"""#32b. Same inputs and pinned engine as tech32.py. python check32.py basket yahoo.csv
Reuse, not fresh validation. CEM-inspired diagnostic doi:10.1093/pan/mpr013.
Within each epoch compare accepted vs rejected using decision close to
frozen H1 in half ATR bins and to stop in whole ATR bins, weighted as
accepted. Require higher success in both epochs. No causal inference.
Separate $500 diagnostic: next open cash-sized fractional proxy, single
position by relative volume then ticker, no substitution, no leverage,
$1.50+10bp per side, zero interest, no dividends on stocks. Exit at next
open after first close beyond stop/H1 or at scheduled final close.
Require higher terminal NAV and no worse drawdown than unfiltered.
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
        flags=(x.Close>top)&(x.Volume>1.3*x.VMA)&(x.Close>x.EMA20)
        last={10:-1,40:-1}
        for i in flags.to_numpy().nonzero()[0]:
            if i<79: continue
            b=next((v for v in setup(x.iloc[:i+1],0) if v['side']=='LONG' and v['type']=='Kırılım'),None)
            if not b: continue
            day=x.index[i]
            epoch=int(day.year>=2016)
            for h in last:
                if i<=last[h] or i+h>=len(x) or (x.index[i+h].year>=2016)!=epoch: continue
                if spy.index.get_loc(x.index[i+h])-spy.index.get_loc(x.index[i-79])!=79+h: continue
                last[h]=i+h

                delay=int(h==40)
                bar=x.iloc[i+1]
                if delay and (bar.Low<=b['stop'] or bar.High>=b['t1']): continue
                accept=(bar.Close>top.iloc[i] if delay else
                        rng.iloc[i-5:i].mean()<rng.iloc[i-20:i-5].mean())
                j=i+delay
                path=x.iloc[j+1:i+h+1]
                p=x.Close.iloc[j]
                atr=x.ATR.iloc[i]
                rows.append(dict(symbol=name,sector=sector[name],mid=name in mid and day>=pd.Timestamp('2015-02-01'),
                    h=h,epoch=epoch,accept=bool(accept),goal=int(2*(b['t1']-p)/atr),
                    risk=int((p-b['stop'])/atr),win=hits(path,b['stop'],b['t1']),
                    start=x.index[j+1],end=x.index[i+h],vol=x.Volume.iloc[i]/x.VMA.iloc[i],
                    stop=b['stop'],target=b['t1']))
    return pd.DataFrame(rows),prices,spy

def compare(g):
    g=g.dropna(subset=['win'])
    pairs=[]
    for _,v in g.groupby(['goal','risk']):
        a,b=v[v.accept],v[~v.accept]
        if len(a) and len(b):
            pairs.append((len(a),a.win.sum(),len(a)*b.win.mean(),len(b)))
    n,u,v,m=np.sum(pairs,axis=0)
    return [int(n),int(g.accept.sum()),int(m),round(100*u/n,2),round(100*v/n,2),round(100*(u-v)/n,2)]

def account(g,prices,spy,guard):
    nav=pd.Series(500.,index=spy.index)
    free=spy.index[0]
    cash=500.
    pnl=[]
    invested=0
    for row in g.sort_values(['start','vol','symbol'],ascending=[True,False,True]).drop_duplicates('start').itertuples():
        if row.start<=free: continue
        d=prices[row.symbol].loc[row.start:row.end]
        assert len(d)==row.h-int(row.h==40) and not d[['Open','Close']].isna().any().any()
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
    return stats(nav),len(pnl),sum(v<0 for v in pnl),round(min(pnl),2),round(invested/len(nav)*100,1)

def stats(nav):
    r=nav.pct_change().dropna()
    return np.round([nav.iloc[-1],100*((nav.iloc[-1]/500)**(365.25/(nav.index[-1]-nav.index[0]).days)-1),
        100*(nav/nav.cummax()-1).min(),np.sqrt(252)*r.mean()/r.std()],3)

if __name__=='__main__':
    z,prices,spy=run()
    for title,g in [('tech',z[z.sector=='Tech']),('all',z),('mid',z[z.mid])]:
        for h in [10,40]:
            u=g[g.h==h]
            print(title,h,len(u),[compare(v) for _,v in u.groupby('epoch')])
            if title=='mid': continue
            for v in (u,u[u.accept]):
                for guard in (True,False):
                    print(guard,account(v,prices,spy,guard))
    q=np.floor((500-1.50)/(spy.iloc[1]*1.001)*1e6)/1e6
    nav=500-1.50-q*spy.iloc[1]*1.001+q*spy
    nav.iloc[0]=500
    nav.iloc[-1]-=1.50+.001*q*spy.iloc[-1]
    print('SPY adjusted',stats(nav))
    tech=pd.DataFrame({k:v.Close for k,v in prices.items() if sector[k]=='Tech'})
    assert tech.notna().all().all() and len(tech.columns)==16
    q=np.floor((500/16-1.50)/(tech.iloc[1]*1.001)*1e6)/1e6
    track=500-(q*tech.iloc[1]*1.001+1.50).sum()+(tech*q).sum(axis=1)
    track.iloc[0]=500
    track.iloc[-1]-=(1.50+tech.iloc[-1]*q*.001).sum()
    print('equal tech passive',stats(track),100*(track.iloc[-1]/500-1))
    assert len(z)==3122 and z.win.notna().all()

# Log #32b. #32 screening passed 2/10 Tech. Both fail financial gate.
# False = unconditional next open, True = skip outside stop-target (idealized).
# Primary unconditional Tech end base->filter 372.97->194.62 / 1617.42->906.34
# vs 1835.04 passive equal Tech, 968.47 adjusted SPY. Same direction
# guarded. Stop trading below $10. Simulated fractional access throughout.
# Matched Tech 10d +4.44/+11.54pp; 40d 0/+20pp on only 30/176 accepted.
# Mid neither passed matched gate. Full 10d base almost wiped out.
# Complete windows required like #32, excludes gaps and epoch-crossing trades.
# Post-selection and survivor bias. No deployment. Next: isolate turnover
# costs vs missed upside with matched gross and net exposure.
