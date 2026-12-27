"""#21 28 Dec 2026. Reuse 2016-25. Alongside d302c0d7.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
python engine/risk21ac.py yahoo.csv
See doi:10.1371/journal.pbio.3002758 for non-wrapping shifts.
Descriptive, not a significance test or a trading strategy. Hold half-state
paths fixed, compare actual pre-breach counts and paired excess vs VIX
to all cyclic alignments and +/-63 sessions without wrap on common events.
Require strictly above both empirical 95th percentiles in both designs
for >=15/20 starts. Only term primary. No independent holdout or tuning.
No shifted fills. Original simulation: $500 next adjusted close proxy,
6dp, $1.50 + 10bp/order, no interest or borrowing. Overlapping starts.
"""
from risk21ab import events,evaluate,test_readonly
from risk21z import run
from risk21y import schedule,ledger
from decimal import Decimal as D, ROUND_DOWN, ROUND_HALF_EVEN
import pandas as pd
from risk21l import score
import sys,contextlib,io,runpy
from pathlib import Path
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline

def main():
    test_readonly()
    original=sys.argv
    try:
        sys.argv=original[:2]
        with contextlib.redirect_stdout(io.StringIO()):
            core=runpy.run_path(str(Path(__file__).with_name('risk21d.py')))
    finally:
        sys.argv=original
    s,x,h=core['s'],core['x'].copy(),core['z'].copy()
    end=s.index.to_series().shift(-21)
    label=(s.rolling(20).min().shift(-21)<=.95*s.shift(-1)).astype(int)
    x['until']=end
    x['target']=label
    keys=['vix','rv','term','credit','breadth']
    x=x.loc['2008-05-08':]
    assert x.index[252].strftime('%F')=='2009-05-08'
    for yr in range(2013,2026):
        test=x[x.index.year==yr]
        tr=x[x.until<test.index.min()]
        assert tr.until.max()<test.index.min() and test.until.notna().all()
        for k in keys:
            cols=[k] if k in keys[:2] else ['vix',k]
            def fit(b):
                return make_pipeline(StandardScaler(),LogisticRegression()).fit(b[cols],b.target)
            long=fit(tr)
            ref=x.loc[:test.index[-1]].tail(252+len(test))
            assert ref.index[252:].equals(test.index)
            # Rescored history is used only for the current threshold.
            p=long.predict_proba(ref[cols])[:,1]
            history=np.lib.stride_tricks.sliding_window_view(p,253)[:,:252]
            h.loc[test.index,'p'+k]=p[252:]
            h.loc[test.index,'pR'+k]=(p[252:]>=np.quantile(history,.8,axis=1)).astype(float)
            if k in keys[:2]:
                assert long[-1].coef_[0,0]>0
                raw=ref[k]
                direct=(raw>=raw.shift().rolling(252).quantile(.8)).iloc[252:]
                np.testing.assert_array_equal(direct,h.loc[test.index,'pR'+k])
    for k in keys:
        p=h['p'+k]
        q=p.shift().rolling(252).quantile(.8)
        assert q.loc['2016':].notna().all()
        h['pA'+k]=(p>=q).astype(float)
    z=h.loc['2016':].copy()
    z['y']=label.loc[z.index]
    assert len(z)==2514 and z.y.sum()==374
    train=h.loc['2013':'2015','pRrv']
    assert train.notna().all() and train.index.max()<z.index.min()
    fixed=1-.5*schedule(train.values,True)[0][:-2].mean()
    print('fixed',fixed)
    for k in keys: print(k,score(z,k).round(7))
    pairs,down=events(s,z.index)
    peaks,hits=pairs.T
    assert (np.diff(hits)>20).all()
    px=s.loc[z.index].values
    manual=[i for i in range(20,len(px)) if px[i]<=.95*max(px[i-20:i])]
    assert [i for i in manual if i>=40 and not any(i-20<=v<i for v in manual)]==hits.tolist()
    assert z.index[hits[5]]==pd.Timestamp('2020-02-25')
    assert z.index[peaks[5]]==pd.Timestamp('2020-02-19')
    print('events',len(hits),[(str(z.index[a].date()),str(z.index[b].date())) for a,b in pairs])
    stats={}
    outcomes={k:[] for k in keys}
    for j in range(20):
        b=z.iloc[j:]
        paths={}
        for k in keys:
            f=b['pR'+k].eq(1).to_numpy()
            paths[k]=schedule(f,True)[0][:-2].astype(int)
            outcomes[k].append(evaluate(b,s,f,peaks-j,hits-j))
        n=len(b)-2
        # decision i at close, reduced position at i+1, return at i+2
        sites=hits-j-2
        assert sites.min()>=0 and sites.max()<n
        for radius in (0,63):
            loc=sites if not radius else sites[(sites>=radius)&(sites<n-radius)]
            shifts=np.arange(n) if not radius else np.arange(-radius,radius+1)
            ix=loc[None,:]-shifts[:,None]
            if radius:
                assert ix.min()>=0 and ix.max()<n
            else:
                ix%=n
            counts={k:w[ix].sum(axis=1) for k,w in paths.items()}
            if j==0:
                print('radius events',radius,len(loc))
            for k,c in counts.items():
                obs=c[radius]
                diff=c-counts['vix']
                assert obs==paths[k][loc].sum()
                if not radius:
                    assert np.isclose(c.mean(),len(loc)*paths[k].mean())
                    assert obs==outcomes[k][-1][9]
                if j==0 and k=='term':
                    np.testing.assert_array_equal(c,[np.roll(paths[k],i)[loc].sum() for i in shifts])
                cut=np.quantile(c,.95,method='higher')
                dcut=np.quantile(diff,.95,method='higher')
                stats.setdefault((radius,k),[]).append([obs,c.mean(),cut,(c>=obs).mean(),
                    diff[radius],diff.mean(),dcut,(diff>=diff[radius]).mean(),
                    int(obs>cut and diff[radius]>dcut)])
    print('obs mean q95 shareGE extra extraMean extraQ95 extraShareGE pass')
    for key,v in stats.items():
        print(key,np.median(v,axis=0).round(5).tolist())
    print('joint',sum(a[-1]*b[-1] for a,b in zip(stats[0,'term'],stats[63,'term'])))
    for k in ['hold','cal']:
        outcomes[k]=[run(z.iloc[j:],s,k,fixed) for j in range(20)]
    for k,v in outcomes.items():
        print(k,np.median(v,axis=0).round(4).tolist())
if __name__=='__main__': main()

# 28 Dec. Previous 0225d7d failed both gates. Reran Claude ea80be46,
# fixed immutable flags in d302c0d7, pandas 2.2.3 CoW on/off identical.
# New primary robustness gate failed 0/20. Cyclic 11/19 vs mean 7.82,
# 9.129% >=11. Term minus VIX +2 vs mean +.455, 13.489% >=2.
# Local +/-63 on 18 interior events 10 vs 8.055, 34.646% >=10,
# paired 7.087% >=2. Descriptive shares, no p-values. No shifted trades.
# Brier/ECE term .127142/.032278 vs VIX .126406/.026391.
# Actual term $1438.595/-17.22%, VIX 1292.155/-20.84, hold 2101.285/-33.72.
# Next: separate incremental coverage from simple reaction by matching
# on drawdown known at signal time. No fresh holdout or live changes.
