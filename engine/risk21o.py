"""#21 26 Dec 2026. Reuse 2016-25. Alongside 2d4535d3.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
python engine/risk21o.py yahoo.csv [trusted bb51b16 engine/algoritma/dusus20/denetim/hesap500.py]
https://www.getmidas.com/ucretler/ and investor.gov mutual-funds-ETFs.pdf
$1.50 per execution scenario, 10bp assumed one-way friction, no quotes.
Is cost the main obstacle? Require beating passive at zero costs on
>=15/20 starts. Attribute compounded drag by averaging marginal losses
over both orders of adding fixed and proportional costs. Compare like
with like, no new probabilities. Secondary candidate: persistence of
high risk over the decision cycle may suppress transient costly exits.
Strict majority of past 20 inclusive, tie full SPY. Require fewer orders,
higher net end and smaller DD together vs rank in >=15/20 starts.
Adjusted closes, no cash yield, no borrowing, next close. Dependent grids.
"""
from risk21n import stats,ledger as original_ledger,measure
import contextlib,io,runpy,sys
from pathlib import Path
from decimal import Decimal as D, ROUND_DOWN
import numpy as np
def ledger(price,w,fixed,rate):
    # price starts on execution close. w covers every subsequent return.
    assert len(w)==len(price)-1
    change=np.flatnonzero(np.diff(np.r_[0,w,0]))
    cash,q,fees=D(500),D(0),D(0)
    nav=np.empty(len(price))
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
    h['pvote']=(h.prank.rolling(20).sum()>10).astype(float)
    z=h.loc['2016':]
    assert len(z)==2514
    costs=[(D(0),D(0)),(D('1.50'),D(0)),(D(0),D('.001')),(D('1.50'),D('.001'))]
    rows=[]
    for j in range(20):
        frame=z.iloc[j:]
        p=s.loc[frame.index].values[1:]
        n=len(p)-1
        rec={}
        for k in ['hold','rank','vote']:
            flags=np.zeros(n) if k=='hold' else frame['p'+k].values[:n]
            if k=='vote':
                for dt,f in zip(frame.index[:n:20],flags[::20]):
                    assert f==(sum(h.prank.loc[:dt].tail(20))>=11)
            w=np.repeat(np.where(flags[::20],.5,1.),20)[:n]
            paths=[ledger(p,w,*c) for c in costs]
            for i in [0,3]:
                assert np.array_equal(paths[i][0],original_ledger(p,w,free=i==0)[0])
            v,paid,orders=paths[-1]
            assert all(o==orders for _,_,o in paths)
            ref=measure(core['simulate'],frame,s,k,optional['hesap'] if optional else None)
            net=np.r_[stats(v,frame.index),orders]
            np.testing.assert_allclose(net,ref,atol=1e-8,rtol=0)
            a,b,c,d=[path[-1] for path,_,_ in paths]
            # Independent frictionless check with continuous shares and no rounding.
            cuts=np.flatnonzero(np.diff(np.r_[0,w,0]))
            exact=500*np.prod(1+w[cuts[:-1]]*(p[cuts[1:]]/p[cuts[:-1]]-1))
            assert abs(a-exact)<.50
            fixed=((a-b)+(c-d))/2
            variable=((a-c)+(b-d))/2
            assert np.isclose(fixed+variable,a-d)
            rec[k]=np.r_[net,paid,a,b,c,fixed,variable,a-d,1-w.mean()]
        rows.append(rec)
    print('end CAGR DD dollarDD Sharpe0 worstYear negativeYears orders paid free fixedOnly variableOnly fixedDrag variableDrag totalDrag meanCashTarget')
    data={k:np.stack([r[k] for r in rows]) for k in rows[0]}
    for k,t in data.items():
        print(k,'first',t[0].round(4),'median',np.median(t,axis=0).round(4))
    a,b,c=data.values()
    assert a[0,0]==1986.41 and b[0,0]==1887.65
    for name,m in [('rank',b),('vote',c)]:
        gaps=(m-a)[:,[9,10,11,0]]
        print(name,'vs passive free fixedOnly variableOnly net wins', (gaps>0).sum(axis=0),
              'median paired gaps',np.median(gaps,axis=0))
    print("rank mean fixed, variable, total drag",b[:,12:15].mean(axis=0))
    good=np.stack([c[:,7]<b[:,7],c[:,0]>b[:,0],c[:,2]>b[:,2]])
    print('vote vs rank fewer higher shallower joint',good.sum(axis=1),good.all(axis=0).sum())
    if optional: print('60 external checks passed')
if __name__=='__main__': main()

# Log 26 Dec. 2d4535d failed timing 4/20, Claude 9059cdc replicated.
# Two gates failed. At zero costs rank beats SPY 1/20 (net 0/20),
# median paired gap -445.045 vs net -541.655. Mean rank compounded
# drag 102.0095 = fixed 78.012 + proportional 23.9975. Vote vs rank
# fewer orders 20, higher end 13, shallower DD 6, joint 6/20.
# Median net end/DD SPY 2101.285/-33.72%, rank 1577.015/-26.55%,
# vote 1645.545/-33.38%. 60 external checks. No fresh holdout.
# Next: separate forgone rebounds from avoided declines in reduced blocks.
