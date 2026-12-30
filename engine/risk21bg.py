"""#21 trial 65 after 31bcad5a. Reused data, no tuning.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
OPENBLAS_NUM_THREADS=1 python engine/risk21bg.py yahoo.csv
BIS WP421 motivates distinguishing timely warnings from late signals.
Our hypothesis: excluding recent stress from training better estimates
risk before stress. Eligibility as #58, not a literal first peak.
Target any close t+2..21 <=95% of t+1. Require lower Brier AND ECE10
on eligible dates in BOTH 2019-21 and 2022-25 vs same pooled model.
Addons must also beat pooled and restricted VIX and RV. Five tests.
Separate #63 simulation, only eligible starts, plus unrestricted VIX
and hold. $500, next adjusted close proxy, six decimals, cash 0,
$1.50 +10bp/order. Median over 20 overlapping offsets.
"""
import sys
import pandas as pd
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from risk21be import forecast,account,score

def run(d):
    z,keys=forecast(d)
    z=z.loc['2019':].copy()
    s=d.SPY
    sectors=d['XLK XLF XLE XLV XLI XLY XLP XLU XLB'.split()]
    x=pd.DataFrame(dict(vix=np.log(d['^VIX']),rv=np.log(s.pct_change().rolling(20).std()),
        term=np.log(d['^VIX']/d['^VIX3M']),credit=np.log(d.HYG/d.IEF).diff(20),
        breadth=(sectors>sectors.rolling(50).mean()).mean(axis=1))).loc['2008-05-08':]
    clear=(s>.95*s.shift().rolling(20).max()).rolling(20).min().eq(1)
    end=s.index.to_series().shift(-21)
    y=(s.iloc[::-1].rolling(20).min().iloc[::-1].shift(-2)<=.95*s.shift(-1)).astype(int)
    assert clear[z.index].equals(z.clear) and y[z.index].equals(z.y)
    assert x.loc[:z.index[-1]].notna().all().all()
    for yr,te in z.groupby(z.index.year):
        tr=x.loc[(clear & (end<te.index[0])).reindex(x.index)]
        assert end[tr.index].max()<te.index[0] and clear[tr.index].all()
        for k in keys:
            cols=[k] if k in keys[:2] else ['vix',k]
            fit=make_pipeline(StandardScaler(),LogisticRegression()).fit(tr[cols],y[tr.index])
            z.loc[te.index,'pc'+k]=fit.predict_proba(x.loc[te.index,cols])[:,1]
    u=z[z.clear]
    parts=[u.loc[:'2021'],u.loc['2022':],u]
    print([(len(a),int(a.y.sum())) for a in parts])
    scores={}
    for k in keys+['c'+i for i in keys]:
        scores[k]=np.array([score(a,k)[:2] for a in parts])
        p=np.where(z.clear,z['p'+k],0)
        print(k,scores[k].flatten().round(6),account(z,p))
    print('original',account(z,z.pvix.values),'hold',account(z,np.zeros(len(z))))
    for k in keys:
        refs=[k]+([] if k in keys[:2] else ['vix','rv','cvix','crv'])
        print(k,all((scores['c'+k][:2]<scores[r][:2]).all() for r in refs))

if __name__=='__main__':
    run(pd.read_csv(sys.argv[1],index_col=0,parse_dates=True).sort_index().dropna(subset=['SPY']).round(6))

# 30 Dec 2026. Claude kitagawa_kontrol.py rerun matched #64
# (bin failed, .137836/.044285, $806.095). #65 failed 5/5.
# 57/514 and 90/586 positives, overlapping. Brier/ECE10/end
# pooled -> eligible training, same entry gate p>=.20, half 20 days
# VIX .118179/.026763/1347.38 -> .118445/.016910/1246.89
# RV .113914/.036284/1599.54 -> .114717/.025213/1264.205
# +term .118265/.023737/1206.325 -> .118896/.014636/1191.02
# +credit .118272/.026460/1277.83 -> .119569/.022100/1064.17
# +breadth .118662/.023369/1226.98 -> .120262/.023820/1123.715
# Unrestricted VIX 862.49, hold 1438.77. RV restricted lost
# protection (DD -33.72 vs -20.89). Next: decompose pooled RV
# advantage by episode vs matched time in cash, especially 2020.
