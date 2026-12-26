"""#21 26 Dec 2026. Reuse 2016-25. Alongside 2f319446.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
python engine/risk21p.py yahoo.csv [trusted bb51b16 engine/algoritma/dusus20/denetim/hesap500.py]
Motivation Daniel & Moskowitz NBER w20439, panic rebounds. Our SPY
hypothesis is distinct from their momentum portfolios. Expect >50%
of gross upside forgone in half-weight spells starting after a negative
20-session return. Require this in >=15/20 starts under both attribution
orders. Candidate: veto the VIX cut on negative trailing 20-day return.
Require net end and DD both better vs rank in >=15/20 starts.
Overlapping grids. No new probabilities or tuning. No cash interest.
Adjusted close proxies, next close, 6dp shares, $1.50+10bp assumed.
"""
from risk21n import ledger,stats,measure
import contextlib,io,runpy,sys
from pathlib import Path
import numpy as np

def attribute(p,w,down):
    # Combine adjacent unchanged targets. No resetting weights mid-spell.
    cuts=np.flatnonzero(np.diff(np.r_[0,w,0]))
    r=p[cuts[1:]]/p[cuts[:-1]]-1
    spy=1+r
    rule=1+w[cuts[:-1]]*r
    after=down[cuts[:-1]]
    def prefix(a):
        return np.r_[1,np.cumprod(a[:-1])]
    def suffix(a):
        return prefix(a[::-1])[::-1]
    # Replace rule factors with passive factors chronologically and
    # backwards. Each telescope sums to the same gross terminal gap.
    gap=500*(spy-rule)
    parts=[]
    for d in [gap*prefix(spy)*suffix(rule),gap*prefix(rule)*suffix(spy)]:
        assert np.isclose(d.sum(),500*(p[-1]/p[0]-rule.prod()))
        missed=np.maximum(d,0)
        avoided=np.maximum(-d,0)
        parts.append([missed.sum(),avoided.sum(),missed[after].sum(),
                      avoided[after].sum(),missed[after].sum()>.5*missed.sum()])
    half=w[cuts[:-1]]==.5
    days=np.diff(cuts)
    for row in parts:
        row.extend([half.sum(),(half&after).sum(),days[half].sum(),days[half&after].sum()])
    return np.array(parts)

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
    h['down']=s.lt(s.shift(20))
    h['pveto']=h.prank*(~h.down)
    z=h.loc['2016':]
    assert len(z)==2514
    np.testing.assert_allclose(attribute(np.array([100,110,120]),np.array([.5,.5]),np.array([True,False])),
                               [[50,0,50,0,1,1,1,2,2]]*2)
    rows=[]
    for j in range(20):
        f=z.iloc[j:]
        p=s.loc[f.index].values[1:]
        n=len(p)-1
        rec={}
        for dt,b in f.down.iloc[:n:20].items():
            i=s.index.get_loc(dt)
            assert b==(s.iloc[i]<s.iloc[i-20])
        for k in ['hold','rank','veto']:
            flags=np.zeros(n) if k=='hold' else f['p'+k].values[:n]
            w=np.repeat(np.where(flags[::20],.5,1.),20)[:n]
            v,fee,count=ledger(p,w)
            free=ledger(p,w,True)[0][-1]
            result=np.r_[stats(v,f.index),count]
            ref=measure(core['simulate'],f,s,k,optional['hesap'] if optional else None)
            np.testing.assert_allclose(result,ref,atol=1e-8,rtol=0)
            rec[k]=np.r_[result,free]
            if k=='rank':
                rec['parts']=attribute(p,w,f.down.values[:n])
        rows.append(rec)
    a,b,c,t=[np.array([r[k] for r in rows]) for k in ['hold','rank','veto','parts']]
    for name,m in zip(['hold','rank','veto'],[a,b,c]):
        print(name,'median end CAGR DD dollarDD Sharpe0 worstYear negativeYears orders free',np.median(m,axis=0).round(5))
    net=a[:,0]-b[:,0]
    free=a[:,-1]-b[:,-1]
    x=t.mean(axis=1)
    residual=free-x[:,0]+x[:,1]
    assert abs(residual).max()<.50 and np.isclose(net.mean(),497.391)
    print('mean missed avoided afterDownMissed afterDownAvoided',x[:,:4].mean(axis=0))
    print("spells afterSpells days afterDays",x[:,5:].sum(axis=0))
    print('order means',t.mean(axis=0))
    print('net gap extra friction rounding',net.mean(),(net-free).mean(),residual.mean())
    print('both orders majority',np.all(t[:,:,4]>0,axis=1).sum())
    for name,m in [('rank',b),('hold',a)]:
        wins=c[:,[0,2]]>m[:,[0,2]]
        print('veto vs',name,'end DD joint',wins.sum(axis=0),wins.all(axis=1).sum())
    if optional: print('60 external checks passed')
if __name__=='__main__': main()

# 26 Dec log. 2f319446 failed 2 gates. Claude af0f7ac mean gap replicated.
# Gross gap attribution in terminal USD averaged across grids and both
# substitution orders: missed 505.816 less avoided 98.428, plus rounding
# .004 and extra friction 89.9995 = 497.391. After declines 463.557 missed
# (majority 20/20 both orders), but 8180/9480 half days belong to those
# spells (post hoc, overlapping). Not evidence of predictive power.
# New policy failed 1/1: 19/20 higher end, zero DD wins vs rank.
# Median end/DD 1934.49/-33.72 vs rank 1577.015/-26.55 and SPY
# 2101.285/-33.72. 60 ledger checks. Next: test time-matched recovery
# exposure using predeclared market breadth confirmation. No fresh holdout.
