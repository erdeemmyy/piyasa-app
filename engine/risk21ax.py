"""#21 after 154d8d95. Reused data. Simulation only.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
python engine/risk21ax.py yahoo.csv [trusted Claude yavas_kural_kontrol.py per risk21au]
NBER w15205 motivates cost-aware trading, custom rule below.
Skip midpoint unless prior fully resolved $500 same-direction
alarm replays average positive incremental terminal dollars.
Year gate: paired median end beats rank AND hold, DD no deeper
than rank, jointly >=6/9 non-2020 years per fund. Always skip
and fixed descriptive. 230 sessions from next adjusted close proxy,
$1.50+10bp/order, 6dp, no yield, no borrowing. No tuning.
"""
import contextlib
import hashlib
import io
import runpy
import sys
import pandas as pd
import numpy as np
from risk21ar import omit, plan, signals, replay, stats, test_cent


def filter_mid(p,h,w,z):
    result=w.copy()
    mask=z.copy()
    past=[]
    decisions=[]
    for i,_ in omit(h):
        m=i+10
        if m>=len(p)-1:
            break
        side=np.sign(w[m]-w[i])
        samples=[gain for end,direction,gain in past if end<m and direction==side]
        keep=bool(samples and sum(samples)>0)
        decisions.append((m,len(samples),keep))
        if not keep:
            result[m:m+10]=w[i]
            mask[m]=False
        # Offline outcome table. Include return to full at i+21,
        # liquidate both at i+22. Strict end<m above purges future labels.
        if i+22<len(p):
            x=p[i:i+23]
            u=w[i:i+23].copy()
            u[20:]=1.
            reb=np.zeros(23,bool)
            reb[10]=True
            yes=replay(x,u,reb)[0][-1]
            u[10:20]=u[0]
            no=replay(x,u,np.zeros(23,bool))[0][-1]
            past.append((i+22,side,round(100*(yes-no))))
    return result,mask,decisions


def main(file,mirror):
    test_cent()
    with open(file,'rb') as f:
        assert hashlib.sha256(f.read()).hexdigest()=='d4a44131124efe2fd40ca47460f8962af5cbb5bbcbed84e942219204cdf67856'
    d=pd.read_csv(file,index_col=0,parse_dates=True).sort_index().dropna(subset=['SPY']).loc['2011':'2025'].round(6)
    flags=signals(d)[0].rv
    rv=d.SPY.pct_change().rolling(20).std().loc[flags.index].values
    h,w,z=plan(flags.values,rv,[])
    no=np.zeros(231,bool)
    skip=w.copy()
    for m in np.flatnonzero(z):
        skip[m:m+10]=w[m-1]
    for sym in ['RSP','IWM']:
        prices=d[sym].loc[flags.index].values
        assert np.isfinite(prices).all() and (prices>0).all()
        gated,mask,events=filter_mid(prices,h,w,z)
        used=[]
        for m,n,keep in events:
            # At decision time, future execution price is unavailable.
            prefix=prices[:m+2].copy()
            prefix[-1]*=2
            assert filter_mid(prefix,h[:m+2],w[:m+2],z[:m+2])[2][-1]==(m,n,keep)
            if flags.index[m].year>=2016:
                used.append((str(flags.index[m].date()),n,keep))
        print(sym,used)
        rows={k:[] for k in ['hold','fixed','rank','skip','gate']}
        matches=0
        for year in range(2016,2026):
            for i in np.flatnonzero(flags.index.year==year)[:20]:
                s=slice(i,i+231)
                b=flags.index[s]
                assert len(b)==231 and b[-1].year==year
                p=prices[s]
                for k,u,m in [('hold',np.ones(231),no),('fixed',1-.5*h[s],no),
                              ('rank',w[s],z[s]),('skip',skip[s],no),('gate',gated[s],mask[s])]:
                    v,n,c,e=replay(p,u,m)
                    if mirror:
                        cash,orders=mirror(p[1:],u[:-2],m[:-2])
                        matches+=int(n==orders and float(cash)==v[-1])
                    rows[k].append(stats(v,b)+[n,c,e])
        print('matches',matches,'end CAGR DD dollarDD Sharpe losses orders fees exposure')
        other=np.arange(10)!=4
        for k,r in rows.items():
            a=rows[k]=np.array(r)
            sub=a[np.repeat(other,20)]
            print(k,np.median(sub,axis=0).round(4).tolist(),sum(sub[:,0]<500),sub[:,0].min(),sub[:,2].min(),
                  '2020',np.median(a[80:100],axis=0)[:3])
        x=rows['gate']
        diff=np.c_[x[:,0]-rows['rank'][:,0],x[:,0]-rows['hold'][:,0],
                   x[:,2]-rows['rank'][:,2],x[:,0]-rows['skip'][:,0]]
        yr=np.round(np.median(diff.reshape(10,20,4),axis=1),8)
        print(yr.round(3))
        v=yr[other]
        print('wins rank hold DD joint',sum(v[:,0]>0),sum(v[:,1]>0),sum(v[:,2]>=0),
              sum((v[:,0]>0)&(v[:,1]>0)&(v[:,2]>=0)))


if __name__=='__main__':
    mirror=None
    if len(sys.argv)>2:
        with contextlib.redirect_stdout(io.StringIO()):
            mirror=runpy.run_path(sys.argv[2])['hesap500_genel']
    main(sys.argv[1],mirror)

# 29 Dec 2026 log. Claude confirmed #55 timing 7/9, corrected control
# 821a7060. #56 one new failed hypothesis. Joint 0/9 both. End wins
# vs rank 4/9 each, vs hold 1/9 RSP and 2/9 IWM. Median fees rank to
# gate $9.62 to 8.10 and 9.555 to 8.03. Median DD worsened both.
# 2020 paired median vs rank -80.245/-77.155 USD. 2000 terminal and
# order matches. Only 2-11 same-side samples per decision, 4/16 and
# 1/16 retained on full timeline, overlapping accounts. Reused data.
# risk21ag repeated Brier/ECE VIX .126406/.02639 RV .126472/.03842
# term .127142/.03228 credit .126514/.02766 breadth .126675/.02385,
# three previous Brier failures. Next: separate risk-reducing sales
# from buys in counterfactual attribution before learning any rule.
