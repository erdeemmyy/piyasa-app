"""#32 shadow research, supersedes learn32 standalone outcomes.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
python engine/breakout32.py yahoo.csv
George & Hwang doi:10.1111/j.1540-6261.2004.00695.x motivates
52-week proximity. Reused data. Require higher H1-inclusive success
and no lower H2 in both epochs separately for each horizon.
Close proxy only, no fills. Missing volume, intraday highs/lows,
live resistance and actual stops. R = max(distance to 3-close low
or EMA20, whichever farther, plus .2 mean absolute 14d change,
.6 mean absolute change). Engine fallback targets 1.5R/2.5R.
"""
from learn32 import initial, update, predict, features
import sys
import pandas as pd

WINDOWS={'haftalik':10,'aylik':40}

def labels(h1,h2):
    if any(type(v) not in (bool,type(None)) for v in (h1,h2)):
        raise ValueError('verified flags only')
    if h2 is True:
        return True,True
    if h1 is False:
        return False,False
    return h1,h2

def empty():
    return {k:(initial(),initial()) for k in WINDOWS}

def settle(state,key,rows):
    """Call once per final batch, grouped by initial AL date and horizon.
    Returns replacement weights and aggregate increments. Caller commits
    both with deletion of expired records in one transaction.
    """
    base,conditional=state[key]
    total=won=known2=won2=0
    a,b=[],[]
    for x,net,h1,h2 in rows:
        hit,deep=labels(h1,h2)
        total+=int(hit is not None)
        won+=int(hit is True)
        known2+=int(deep is not None)
        won2+=int(deep is True)
        a.append((x,net,hit))
        if hit:
            b.append((x,None,deep))
    new=dict(state)
    new[key]=(update(base,a),update(conditional,b))
    return new,(won,total,won2,known2)

def probabilities(state,key,x):
    base,conditional=state[key]
    loss,hit=predict(base,x)
    return loss,hit,hit*predict(conditional,x)[1]

def tests():
    x=features(.1,2,.1)
    s=empty()
    t,c=settle(s,'haftalik',[(x,-1,True,True),(x,1,True,False),
                             (x,2,False,False),(x,None,None,None)])
    assert c==(2,3,1,3)
    assert t['aylik']==s['aylik'] and t['haftalik']!=s['haftalik']
    u,c=settle(t,'aylik',[(x,None,None,True)])
    assert c==(1,1,1,1) and u['haftalik']==t['haftalik']
    assert probabilities(u,'aylik',x)[2]>probabilities(t,'aylik',x)[2]
    assert labels(True,None)==(True,None)
    assert labels(False,True)==(True,True)

def study(d):
    for key,h in WINDOWS.items():
        passed=True
        for start,end in [(2010,2017),(2018,2025)]:
            rows=[]
            for name in 'XLK XLF XLE XLV XLI XLY XLP XLU XLB'.split():
                s=d[name]
                ema=s.ewm(span=20,adjust=False).mean()
                scale=s.diff().abs().rolling(14).mean()
                hi=s.shift().rolling(252).max()
                signals=(s>s.shift().rolling(20).max()) & (s>ema)
                last=-1
                for i in signals.to_numpy().nonzero()[0]:
                    if i<=last or s.index[i].year<start or i+h>=len(s) or s.index[i+h].year>end:
                        continue
                    p=s.iloc[i]
                    r=max(p-min(s.iloc[i-2:i+1].min(),ema.iloc[i])+.2*scale.iloc[i],.6*scale.iloc[i])
                    assert r>0 and pd.notna(hi.iloc[i])
                    peak=0
                    for v in s.iloc[i+1:i+h+1]:
                        if v<=p-r:
                            break
                        peak=max(peak,(v-p)/r)
                    rows.append((p>hi.iloc[i],peak>=1.5,peak>=2.5))
                    last=i+h
            z=pd.DataFrame(rows,columns=['high','success','h2'])
            sub=z[z.high]
            for tag,g in [('base',z),('high',sub)]:
                print(key,start,tag,len(g),int(g.success.sum()),int(g.h2.sum()),
                      round(100*g.success.mean(),2),round(100*g.h2.mean(),2))
            passed &= sub.success.mean()>z.success.mean() and sub.h2.mean()>=z.h2.mean()
        print(key,'pass',passed)

if __name__=='__main__':
    tests()
    d=pd.read_csv(sys.argv[1],index_col=0,parse_dates=True).sort_index().dropna(subset=['SPY'])
    assert d.index.is_unique and d.loc['2008':'2025','XLK XLF XLE XLV XLI XLY XLP XLU XLB'.split()].notna().all().all()
    study(d)

# Log #32. Prior 2R threshold withdrawn by user. Two failed horizon
# tests. Base -> subset n/success/H2, first nonoverlapping base event
# per ETF then lock horizon, so subset is conditional not a rescan.
# 10d 2010-17 788/124/22 -> 382/46/10, 2018-25 765/118/33 -> 301/32/9.
# 40d 2010-17 335/158/94 -> 125/51/31, 2018-25 325/159/94 -> 93/39/24.
# Correlated sectors. Next: test pre-breakout range contraction on
# stock OHLCV with frozen actual targets, controlling for target distance.
