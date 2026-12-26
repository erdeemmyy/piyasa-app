"""#21 26 Dec 2026. Reuse 2016-25. Alongside f12f7ea5.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
python engine/risk21n.py yahoo.csv [trusted bb51b16 engine/algoritma/dusus20/denetim/hesap500.py]
Motivation Moreira & Muir NBER w22208. Test existing dynamic VIX timing.
Require higher end AND shallower DD than respective rotation medians
in >=15/20 starts. Rotate complete 20-session target blocks only, keep
partial tail fixed. Same days at half target, actual weights drift.
Rotations are retrospective diagnostics only. Secondary same-order subset.
Causal 90/10 initial mix from nominal 20% frequency x 50% cut, no resets.
No risk matching claim. Adjusted close proxies, cash earns zero.
"""
import contextlib,io,runpy,sys
from pathlib import Path
from decimal import Decimal as D, ROUND_DOWN
import numpy as np
from risk21i import measure

def ledger(price,w,free=False):
    # price starts on execution close. w covers every subsequent return.
    assert len(w)==len(price)-1
    change=np.flatnonzero(np.diff(np.r_[0,w,0]))
    cash,q,fees=D(500),D(0),D(0)
    nav=np.empty(len(price))
    fixed,rate=(D(0),D(0)) if free else (D('1.50'),D('.001'))
    for i,j in zip(change,np.r_[change[1:],len(price)]):
        p=D(str(price[i]))
        t=D(str(w[i])) if i<len(w) else D(0)
        gap=t*(cash+q*p-fixed)-q*p
        u=(gap/p/(1+rate*t*(1 if gap>0 else -1))).quantize(D('.000001'),rounding=ROUND_DOWN)
        gross=(abs(u)*p).quantize(D('.01'))
        cost=(fixed+rate*gross).quantize(D('.01'))
        cash+=(-gross if u>0 else gross)-cost
        fees+=cost
        q+=u
        assert cash>=0 and q>=0 and gross>cost
        nav[i:j]=float(cash)+float(q)*price[i:j]
    assert q==0
    return np.r_[500.,nav],float(fees),len(change)

def stats(v,idx):
    yr=v[np.r_[idx.year[:-1]!=idx.year[1:],True]]
    y=yr/np.r_[500.,yr[:-1]]-1
    r=np.diff(v)/v[:-1]
    peak=np.maximum.accumulate(v)
    return np.array([v[-1],100*((v[-1]/500)**(365.25/(idx[-1]-idx[1]).days)-1),
        (v/peak-1).min()*100,(v-peak).min(),252**.5*r.mean()/r.std(ddof=1),
        y.min()*100,(y<0).sum()])

def main():
    optional=runpy.run_path(sys.argv[2]) if len(sys.argv)>2 else None
    original=sys.argv
    try:
        sys.argv=original[:2]
        with contextlib.redirect_stdout(io.StringIO()):
            core=runpy.run_path(str(Path(__file__).with_name('risk21d.py')))
    finally:
        sys.argv=original
    s,x,h=core['s'],core['x'].copy(),core['z'].copy()
    h['prank']=(h.pvix>=h.pvix.shift().rolling(252).quantile(.8)).astype(float)
    z=h.loc['2016':]
    assert len(z)==2514
    rows=[]
    for j in range(20):
        frame=z.iloc[j:]
        p=s.loc[frame.index].values[1:]
        n=len(p)-1
        blocks=np.where(frame.prank.values[:n:20],.5,1.)
        w=np.repeat(blocks,20)[:n]
        rec={}
        for k,weights in [('hold',np.ones(n)),('mix',np.full(n,.9)),('rank',w)]:
            v,fee,orders=ledger(p,weights)
            rec[k]=np.r_[stats(v,frame.index),orders,fee]
            if k!='mix':
                ref=measure(core['simulate'],frame,s,k,optional['hesap'] if optional else None)
                np.testing.assert_allclose(rec[k][:8],ref,atol=1e-8,rtol=0)
        # Post hoc, measure local drawdowns on existing NAV segments,
        # without bridging the gap or restarting the trading strategy.
        def split(nav):
            return [100*(a/np.maximum.accumulate(a)-1).min()
                    for a in [nav[frame.index.year<2020],nav[frame.index.year>=2021]]]
        actual=split(v)
        rot=[]
        for shift in range(1,n//20):
            alt=w.copy()
            alt[:20*(n//20)]=np.repeat(np.roll(blocks[:n//20],shift),20)
            assert alt.sum()==w.sum()
            v,fee,orders=ledger(p,alt)
            rot.append([v[-1],100*(v/np.maximum.accumulate(v)-1).min(),orders,*split(v)])
        rot=np.array(rot)
        same=rot[rot[:,2]==rec['rank'][7]]
        assert len(same)
        rec['rot']=np.median(rot[:,:2],axis=0)
        rec['same']=np.median(same[:,:2],axis=0)
        rec['split_gap']=actual-np.median(rot[:,3:],axis=0)
        rec['half']=(w==.5).mean()
        rec['drag']=ledger(p,w,True)[0][-1]-rec['rank'][0]
        rows.append(rec)
    for k in rows[0]:
        a=np.array([r[k] for r in rows])
        print(k,'first median',a[0].round(5),np.median(a,axis=0).round(5))
    rank=np.array([r['rank'][[0,2]] for r in rows])
    for k in ['rot','same','mix','hold']:
        base=np.array([r[k] if k in ['rot','same'] else r[k][[0,2]] for r in rows])
        wins=rank>base
        print(k,'wins end DD joint median paired diff',wins.sum(axis=0),wins.all(axis=1).sum(),np.median(rank-base,axis=0))
    print("pre2020 and 2021+ DD wins", (np.array([r["split_gap"] for r in rows])>0).sum(axis=0))
    if optional: print('40 original ledger checks passed')
if __name__=='__main__': main()

# Log 26 Dec. f12f7ea5 failed 11 forecast comparisons and 5 policies.
# Claude 414a76e rerun reproduced 48/47 and zero leakage perturbation.
# Timing failed 1/1 primary gate, joint 4/20 (same orders 3/20).
# DD better 20/20 but post hoc local DD wins 15/20 before 2020 and
# 6/20 in 2021-25. Median paired end gap -132.35, DD +7.17 pp.
# 40 cross checks. Median end VIX 1577.015, 90/10 1940.995, SPY
# 2101.285. Median end drag vs free 100.87 incl compounding.
# Overlapping grids, rotations not independent. No probability changes.
# Next: attribute drag to fixed fees vs spread at constant signals.
