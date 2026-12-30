"""#62 after 5babfe0d. Reused data, 20 overlapping starts per period.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
OPENBLAS_NUM_THREADS=1 python engine/risk21bd.py yahoo.csv
Inspired by ElusiveCAPM_May2026 table 13 (profiles.ucalgary.ca).
Our placebo preserves contiguous durations, order and initial/final
state (pin initial half spell if present). Uniform positive compositions of full days. Ex post
benchmark, not a tradable schedule or a formal significance test.
Does #58 SPY filter time IWM? Require strict end and Sharpe0 ranks
both >95% and DD no deeper than passive on same >=15/20 starts in
BOTH 2016-19 and 2021-25. Synchronized SPY spread descriptive.
Next adjusted close proxy, $500, zero cash yield, 6dp, $1.50+10bp.
"""
import numpy as np
import pandas as pd
import sys
from risk21bb import forecast,schedule,spans,path

from decimal import Decimal as D, ROUND_DOWN, ROUND_UP, ROUND_HALF_EVEN
corrections=0

# risk21y with a cash affordability guard after rounding
def affordable(u,f,cash):
    # Independent integer-cent half-even check for the rounded fee.
    def debit(units):
        cents=round(units*f*100)
        fee,rem=divmod(cents,1000)
        return cents+150+fee+int(rem>500 or (rem==500 and fee%2))
    assert debit(u)==cash*100+1
    units=u-(D('.01')/f).quantize(D('.000001'),rounding=ROUND_UP)
    assert 0<units<u and debit(units)<=cash*100
    return units

def ledger(p,half):
    global corrections
    cash,q=D(500),D(0)
    def cents(v):
        return v.quantize(D('.01'),rounding=ROUND_HALF_EVEN)
    nav=np.full(len(p),500.)
    fees=D(0)
    changes=np.r_[1,np.flatnonzero(np.diff(half[:-2]))+2,len(p)-1]
    for i,j in zip(changes,np.r_[changes[1:],len(p)]):
        f=D(str(p[i]))
        w=D(0) if i==len(p)-1 else D('.5') if half[i-1] else D(1)
        gap=w*(cash+q*f-D('1.50'))-q*f
        u=(gap/(f*(1+w*D('.001').copy_sign(gap)))).quantize(D('.000001'),rounding=ROUND_DOWN)
        gross=cents(abs(u)*f)
        fee=cents(D('1.50')+gross*D('.001'))
        if u>0 and gross+fee>cash:
            assert w==1 and gross+fee-cash<=D('.01')
            corrections+=1
            u=affordable(u,f,cash)
            gross=cents(u*f)
            fee=cents(D('1.50')+gross*D('.001'))
        fees+=fee
        cash-=gross.copy_sign(u)+fee
        q+=u
        assert cash>=0 and q>=0 and gross>fee
        nav[i:j]=float(cash)+float(q)*p[i:j]
    assert q==0
    return nav,len(changes),float(fees)

def random_state(n,lengths,rng,opening):
    full=n-2-sum(lengths)
    cuts=np.sort(rng.choice(full-1,len(lengths)-int(opening),replace=False))+1
    if opening:
        cuts=np.r_[0,cuts]
    alt=np.zeros(n,bool)
    for start,size in zip(cuts+np.cumsum(lengths)-lengths,lengths):
        alt[start:start+size]=True
    assert alt[0]==opening and not alt[-3]
    assert np.array_equal(np.diff(spans(alt)).ravel(),lengths)
    return alt

def run(b,j):
    rng=np.random.default_rng([62,b.index[0].year,j])
    st=schedule((b.rv & b.clear).values,True)[0]
    assert not st[-3]
    lengths=np.diff(spans(st)).ravel()
    years=np.flatnonzero(np.diff(b.index.year))
    ends=np.r_[0,years,len(b)-1]
    p,s=b.IWM.values,b.SPY.values
    assert (np.isfinite(p)&(p>0)&np.isfinite(s)&(s>0)).all()
    exponent=365.25/(b.index[-1]-b.index[1]).days
    def results(state,check=False):
        nav,n,fees=ledger(p,state)
        spy,m,_=ledger(s,state)
        assert n==m
        if check:
            np.testing.assert_array_equal(nav,path(p,state,True)[0])
        r=np.diff(nav)/nav[:-1]
        annual=np.diff(nav[ends])/nav[ends[:-1]]
        assert np.isclose(np.prod(1+annual),nav[-1]/500)
        return [nav[-1],100*((nav[-1]/500)**exponent-1),100*min(nav/np.maximum.accumulate(nav)-1),
                r.mean()/r.std(ddof=1)*np.sqrt(252),sum(annual<0),100*min(annual),n,fees,
                100*np.log(nav[-1]/spy[-1])]
    hold=np.array(results(np.zeros_like(st)))
    rv=results(schedule(b.rv.values,True)[0])
    obs=np.array(results(st,True))
    sim=np.array([results(random_state(len(st),lengths,rng,st[0]),i==0) for i in range(999)])
    assert np.all(sim[:,6]==obs[6])
    rank=(sim[:,[0,3,8]]<obs[[0,3,8]]).mean(0)*100
    passed=min(rank[:2])>95 and obs[2]>=hold[2]
    summary=np.array([hold,rv,obs,np.median(sim,axis=0)])
    summary[:,8]-=hold[8]
    return summary,rank,passed

def main():
    assert affordable(D(1),D('254.995'),D('256.75'))==D('0.999960')
    d=pd.read_csv(sys.argv[1],index_col=0,parse_dates=True).sort_index().dropna(subset=['SPY']).round(6)
    z,_=forecast(d)
    z=z.join(d[['SPY','IWM']])
    for lo,hi in [('2016','2019'),('2021','2025')]:
        rows,ranks,passes=zip(*(run(z.loc[lo:hi].iloc[j:],j) for j in range(20)))
        print(lo,'hold RV filter random: end CAGR DD Sharpe0 lossYears worstYear orders fees spread')
        print(np.median(rows,axis=0).round(4))
        print('end Sharpe spread ranks min median max',np.percentile(ranks,[0,50,100],axis=0).round(3),'pass',sum(passes))
    print('one cent corrections',corrections)
if __name__=='__main__':
    main()

# 30 Dec 2026 log. #61 Claude 6332cef7 rerun matched -2.46965/+8.55137.
# #62 one failed timing hypothesis. 39960 matched schedules. Median
# end/Sharpe percentiles 60.210/62.513 and 90.591/90.791. 0/20 both.
# Hold/RV/filter/random end 857.835/761.965/844.18/838.535 and
# 616.635/586.605/640.485/581.465. First attempt assumed full open,
# fixed by pinning initial half spell. Prior ledger aborted on rounding.
# Three full buys guarded across paired runs. Integer replay checked.
# Next: switch to forecast calibration under changing base rates.
