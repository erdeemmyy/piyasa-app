"""#21 trial 66, 30 Dec 2026. Reuse #65, no holdout or tuning.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
OPENBLAS_NUM_THREADS=1 python engine/risk21bh.py yahoo.csv
BIS d516 https://www.bis.org/bcbs/publ/d516.htm motivates disruption tests.
Own scenario: a single missed actionable notification. Replay it one session
later even if the gate has closed. Compare with dropping it. No price outage.
Require strictly higher worst median final wealth AND shallower worst median
drawdown vs drop, separately per model. Descriptive stress, not inference.
20 overlapping starts, $500 each, cash 0, next adjusted close proxy, 6dp,
$1.50 +10bp/order. No change to probability model. Control: uninterrupted.
"""
import numpy as np
import pandas as pd
import sys
from risk21be import forecast, account, score, schedule

def recover(flags, i, replay):
    out=flags.copy()
    out[i]=False
    if replay and i+1<len(flags)-2:
        out[i+1]=True
    assert np.array_equal(out[:i],flags[:i])
    assert np.array_equal(out[i+2:],flags[i+2:])
    return out

def starts(flags):
    resume=0
    for i in np.flatnonzero(flags[:-2]):
        if i>=resume:
            yield i
            resume=i+20

def run(d):
    z,keys=forecast(d)
    z=z.loc['2019':]
    assert z.price.gt(0).all() and z.clear.sum()==1100
    print(z.index[[1,-1]],'end CAGR DD Sharpe0 losingYears worstYear orders fees')
    print('hold',account(z,np.zeros(len(z))),'unrestricted',account(z,z.pvix.values))
    for k in keys:
        f=(z.clear & (z['p'+k]>=.2)).to_numpy()
        days=sorted({i+j for j in range(20) for i in starts(f[j:])})
        assert days
        for j in range(20):
            w=np.zeros(len(f)-j,bool)
            for i in starts(f[j:]):
                w[i:i+20]=True
            np.testing.assert_array_equal(w[:-2],schedule(f[j:],True)[0][:-2])
        base=account(z,f)
        print(k,'Brier ECE',score(z[z.clear],k)[:2],len(days),base)
        values=[]
        for replay in (False,True):
            results=np.array([account(z,recover(f,i,replay)) for i in days])
            worst=results.min(axis=0)[[0,2]]
            values.append(results)
            print('replay' if replay else 'drop',worst,
                  [str(z.index[days[results[:,c].argmin()]].date()) for c in [0,2]],
                  'deepest scenario',results[results[:,2].argmin()])
        diff=values[1]-values[0]
        print('pass',bool((values[1].min(0)[[0,2]]>values[0].min(0)[[0,2]]).all()),
              'wealth win/tie/loss',[(np.sign(diff[:,0])==a).sum().item() for a in [1,0,-1]])
        # Post hoc: remove the known Feb 24 outage scenario, not the market day.
        keep=[str(z.index[i].date())!='2020-02-24' for i in days]
        ex=[v[keep].min(0)[[0,2]] for v in values]
        print('excluding Feb24',k,*ex,bool((ex[1]>ex[0]).all()))
        for i in days:
            if str(z.index[i].date())=='2020-02-24':
                print('Feb24',*[v[days.index(i),:3] for v in values])

if __name__=='__main__':
    run(pd.read_csv(sys.argv[1],index_col=0,parse_dates=True).sort_index().dropna(subset=['SPY']).round(6))

# #65 failed 5/5. Claude 212bf657 rerun RV .2072/.1902 confirmed.
# #66 sklearn 1.8.0 numpy 2.3.5 pandas 2.2.3. 0/5 fail primary.
# 25 wins / 59 ties / 18 losses in 102 dependent scenarios.
# Secondary exclusion 1/5 fails (credit ties). Crisis stays in price path.
# Next: execution outage during existing protection, not lost notification.
# Raw output below, minima can be from distinct dates.
# DatetimeIndex(['2019-01-03', '2025-12-31'], dtype='datetime64[ns]', name='Date', freq=None) end CAGR DD Sharpe0 losingYears worstYear orders fees
# hold [ 1.43877e+03  1.64352e+01 -3.37173e+01  8.70100e-01  1.00000e+00
#  -1.81754e+01  2.00000e+00  4.94500e+00] unrestricted [ 8.62490e+02  8.15640e+00 -2.08955e+01  7.09100e-01  1.00000e+00
#  -1.67684e+01  4.80000e+01  8.93650e+01]
# vix Brier ECE [0.11817932 0.02676289] 23 [ 1.34738e+03  1.53379e+01 -2.08906e+01  9.68200e-01  1.00000e+00
#  -1.09911e+01  4.20000e+01  8.32050e+01]
# drop [1179.765   -33.7173] ['2020-02-24', '2020-02-24'] deepest scenario [ 1.179765e+03  1.315050e+01 -3.371730e+01  7.707000e-01  1.000000e+00
#  -1.112780e+01  4.000000e+01  7.729000e+01]
# replay [1331.43    -21.0613] ['2020-08-25', '2020-02-24'] deepest scenario [ 1.332555e+03  1.515390e+01 -2.106130e+01  9.584000e-01  1.000000e+00
#  -1.100320e+01  4.200000e+01  8.300500e+01]
# pass True wealth win/tie/loss [5, 15, 3]
# excluding Feb24 vix [1277.83    -23.0736] [1331.43    -20.8906] True
# Feb24 [1179.765    13.1505  -33.7173] [1332.555    15.1539  -21.0613]
# rv Brier ECE [0.11391377 0.03628359] 11 [ 1.59954e+03  1.82254e+01 -2.08906e+01  1.07930e+00  1.00000e+00
#  -1.15553e+01  2.20000e+01  4.40450e+01]
# drop [1407.155   -33.7173] ['2020-02-24', '2020-02-24'] deepest scenario [ 1.407155e+03  1.606200e+01 -3.371730e+01  8.847000e-01  1.000000e+00
#  -1.171310e+01  2.000000e+01  3.926500e+01]
# replay [1581.62    -21.0613] ['2022-08-05', '2020-02-24'] deepest scenario [ 1.58255e+03  1.80437e+01 -2.10613e+01  1.07020e+00  1.00000e+00
#  -1.15673e+01  2.20000e+01  4.39300e+01]
# pass True wealth win/tie/loss [2, 7, 2]
# excluding Feb24 rv [1517.25    -22.1087] [1581.62    -20.8906] True
# Feb24 [1407.155    16.062   -33.7173] [1582.55     18.0437  -21.0613]
# term Brier ECE [0.11826453 0.02373733] 22 [ 1.206325e+03  1.351410e+01 -2.456310e+01  8.555000e-01  1.000000e+00
#  -1.649480e+01  4.000000e+01  7.739500e+01]
# drop [1057.445   -33.7173] ['2020-02-24', '2020-02-24'] deepest scenario [ 1.057445e+03  1.138130e+01 -3.371730e+01  6.765000e-01  1.000000e+00
#  -1.651820e+01  3.800000e+01  7.196500e+01]
# replay [1191.17    -25.1822] ['2025-02-27', '2021-11-26'] deepest scenario [ 1.193635e+03  1.334120e+01 -2.518220e+01  8.454000e-01  1.000000e+00
#  -1.649640e+01  4.000000e+01  7.728500e+01]
# pass True wealth win/tie/loss [5, 13, 4]
# excluding Feb24 term [1182.18    -25.4894] [1191.17    -25.1822] True
# Feb24 [1057.445    11.3813  -33.7173] [1193.14     13.3345  -24.5647]
# credit Brier ECE [0.11827228 0.02646011] 22 [ 1.27783e+03  1.44602e+01 -2.30736e+01  9.08300e-01  1.00000e+00
#  -1.54985e+01  4.00000e+01  7.88100e+01]
# drop [1119.225   -33.7173] ['2020-02-24', '2020-02-24'] deepest scenario [ 1.119225e+03  1.229520e+01 -3.371730e+01  7.220000e-01  1.000000e+00
#  -1.558930e+01  3.800000e+01  7.306500e+01]
# replay [1262.735  -23.7  ] ['2020-08-25', '2021-11-26'] deepest scenario [ 1.264345e+03  1.428520e+01 -2.370000e+01  8.981000e-01  1.000000e+00
#  -1.550570e+01  4.000000e+01  7.869000e+01]
# pass True wealth win/tie/loss [4, 14, 4]
# excluding Feb24 credit [1262.735  -23.7  ] [1262.735  -23.7  ] False
# Feb24 [1119.225    12.2952  -33.7173] [1263.82     14.2783  -23.075 ]
# breadth Brier ECE [0.11866168 0.02336854] 24 [ 1.22698e+03  1.37922e+01 -2.08998e+01  8.82500e-01  1.00000e+00
#  -1.37896e+01  4.20000e+01  8.08850e+01]
# drop [1074.82    -33.7173] ['2020-02-24', '2020-02-24'] deepest scenario [ 1.07482e+03  1.16429e+01 -3.37173e+01  6.95900e-01  1.00000e+00
#  -1.38835e+01  4.00000e+01  7.54250e+01]
# replay [1213.535   -21.1877] ['2020-02-24', '2021-11-26'] deepest scenario [ 1.214065e+03  1.361870e+01 -2.118770e+01  8.721000e-01  1.000000e+00
#  -1.379590e+01  4.200000e+01  8.079000e+01]
# pass True wealth win/tie/loss [9, 10, 5]
# excluding Feb24 breadth [1164.505   -24.4987] [1214.065   -21.1877] True
# Feb24 [1074.82     11.6429  -33.7173] [1213.535    13.6114  -21.0701]
