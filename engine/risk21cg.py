"""#21 SPY 91 | 2027-01-02. Frozen #90 historical reuse.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
OPENBLAS_NUM_THREADS=1 python engine/risk21cg.py yahoo.csv
Optional second argument Claude ilk_alarm.py with siblings.
Menchero (2004) Multiperiod Arithmetic Attribution motivates
reconciliation. Here telescope active wealth in terminal SPY dollars.
Does VIX+term save more on down days than it misses on up days?
Require gross advantage vs hold on >=15/20 starts in each era
2019-22 and 2023-25. 2026 diagnostic. No retuning. Gross shadow
uses continuous shares, resets only at actual target transitions.
Separate net ledger $500, zero cash yield, 6dp shares, $1.50+10bp
per order scenario. Adjusted t+1 proxy, no historical spreads.
Implementation gap includes compounding, rounding and fees vs passive.
"""
import contextlib,io,runpy,hashlib,sys
import numpy as np
import pandas as pd
from risk21ce import first,predict,measure,ledger,stats,schedule,groups
from risk21bb import spans

def link(p,st,hits):
    # During each spell cash C stays fixed. The change in wealth
    # measured in SPY shares is C*(1/P_new - 1/P_old).
    hold=500*p[-1]/p[1]
    units=500/p[1]
    effects=np.zeros(len(p))
    matched=np.zeros(len(p),bool)
    spells=0
    for a,b in spans(st):
        i,j=a+1,b+1
        cash=.5*units*p[i]
        effects[i+1:j+1]=cash*p[-1]*np.diff(1/p[i:j+1])
        if np.any((hits>i)&(hits<=j)):
            matched[i+1:j+1]=True
            spells+=1
        units=.5*units+cash/p[j]
    # Independent recursive account, fractions drift between changes.
    nav=500.
    w=1.
    for i,half in enumerate(st[:-2]):
        if i==0 or half!=st[i-1]:
            w=.5 if half else 1.
        stock=w*nav*p[i+2]/p[i+1]
        nav=stock+(1-w)*nav
        w=stock/nav
    np.testing.assert_allclose([units*p[-1],effects.sum()+hold],nav,rtol=0,atol=1e-8)
    return np.array([effects[effects>0].sum(),effects[effects<0].sum(),
                     effects[matched].sum(),effects[~matched].sum(),nav-hold,spells])

def run(d,mirror):
    np.testing.assert_allclose(link(np.array([100.,100.,80.,100.]),
        np.array([True,True,False,False]),np.array([2])),[62.5,-62.5,0,0,0,1],atol=1e-10)
    np.testing.assert_allclose(link(np.array([100.,100.,80.,100.]),
        np.array([True,False,False,False]),np.array([3])),[62.5,0,0,62.5,62.5,0],atol=1e-10)
    z=pd.concat([predict(d,y) for y in range(2019,2027)])
    keys=['vix','rv','term','credit','breadth']
    if mirror:
        X=mirror['X']
        for yr,b in z.groupby(z.index.year):
            dates=b.index[b.y.notna()]
            for k in keys:
                other=mirror['tahmin'](X[X.bit<b.index[0]],X.loc[dates],k)
                np.testing.assert_allclose(other,b.loc[dates,'p'+k],rtol=0,atol=1e-8)
    prob=[]
    for a,c in [('2019','2022'),('2023','2025'),('2026','2026')]:
        t=z.loc[a:c]
        q=t[t.clear & t.y.notna()]
        y=q.y.values
        _,g=groups(t.index.get_indexer(q.index),y)
        daily=measure(q,keys)[:,:2]
        pos=t.index.get_indexer(q.index)
        hits=[first(t.price.values,pos[h]) for h in g]
        assert all(i is not None and i>=21 for i in hits)
        print(a,c,len(q),'clusters',len(hits),'BS MCB raw')
        for k,r in zip(keys,daily):
            print(k,*r.round(7),sum(q['p'+k].iloc[h].ge(.2).any() for h in g))
        rows={}
        comparisons={}
        for j in range(20):
            b=t.iloc[j:]
            p=b.price.values
            for k in ['hold']+keys:
                flags=np.zeros(len(b),bool) if k=='hold' else (b.clear & b['p'+k].ge(.2)).values
                st=schedule(flags,True)[0]
                nav,n,fees=ledger(p,st)
                if mirror:
                    target=mirror['kural_agirlik'](flags[:-2])[0]
                    np.testing.assert_array_equal(target,1-.5*st[:-2])
                    alt,count,cost=mirror['defter2'](p[1:],target)
                    np.testing.assert_allclose(nav,alt,rtol=0,atol=1e-8)
                    assert count==n and abs(cost-fees)<1e-8
                rows.setdefault(k,[]).append(stats(nav,b.index)+[n,fees,np.diff(nav).min(),100*np.mean(np.diff(nav)<0)])
                if k=='hold':
                    passive=nav[-1]
                    continue
                x=link(p,st,np.array(hits)-j)
                net=nav[-1]-passive
                comparisons.setdefault(k,[]).append(np.r_[x,net-x[4],net])
        print('median avoided missed matched other grossDelta matchedSpells implDelta netDelta grossWins netWins')
        for k,vals in comparisons.items():
            v=np.array(vals)
            np.testing.assert_allclose(v[:,0]+v[:,1],v[:,2]+v[:,3],atol=1e-8)
            np.testing.assert_allclose(v[:,4]+v[:,6],v[:,7],atol=1e-8)
            print(k,*np.median(v,axis=0).round(5),sum(v[:,4]>1e-8),sum(v[:,7]>1e-8))
            if k=='term':
                prob.append(sum(v[:,4]>1e-8)>=15)
                print('term means for additive bridge',*v.mean(axis=0).round(5))
                for ref in ['rv','vix']:
                    paired=v-np.array(comparisons[ref])
                    print('term vs',ref,'gross net medians',*np.median(paired[:,[4,7]],axis=0).round(5))
        print('end CAGR DD Sharpe lossYears worstYear orders fees worstDayUSD lossDayPct')
        for k,v in rows.items():
            print(k,*np.median(v,axis=0).round(5))
        for k in keys:
            delta=np.array(rows[k])-rows['hold']
            print(k,'joint vs passive',sum((delta[:,0]>0)&(delta[:,2]>=-1e-9)&(delta[:,3]>0)))
    print('primary',all(prob[:2]))
if __name__=='__main__':
    with open(sys.argv[1],'rb') as f:
        assert hashlib.sha256(f.read()).hexdigest()=='d4a44131124efe2fd40ca47460f8962af5cbb5bbcbed84e942219204cdf67856'
    mirror=None
    if len(sys.argv)>2:
        with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
            mirror=runpy.run_path(sys.argv.pop())
    run(pd.read_csv(sys.argv[1],index_col=0,parse_dates=True).sort_index().dropna(subset=['SPY']).round(6),mirror)

# Günlük 91 | 90 eş süreli kıyas 0/20. Claude d247afc5 düzeltilmiş
# betiğin 13/13 satırı aynı. 91 başarısız, 76–91 birincil 12 başarısız,
# 4 geçti. Düşüş ve yükseliş katkıları dönem sonu SPY dolarında.
# Eşleşme = savunma aralığı #89 ilk ihlal seansını kapsıyor.
# Maliyet etkisi pasife göre fark, yalnızca ödenen ücret değil.
# 360 net yol ve tahminler Claude ilk_alarm.py ile eşleşti.
# Sonraki soru: İlk ihlali kapsamayan savunma günlerinin öncesinde
# sektörlerin çoğu endeksten güçlü mü? VIX'e göre ek bilgi ölçülsün.
# 2019 2022 564 clusters 10 BS MCB raw
# vix 0.1409076 0.00499 6
# rv 0.1336422 0.0080591 6
# term 0.1413318 0.005489 4
# credit 0.1411384 0.0051797 5
# breadth 0.1416794 0.0056444 4
# median avoided missed matched other grossDelta matchedSpells implDelta netDelta grossWins netWins
# vix 774.54656 -708.73527 22.74074 43.07054 65.81128 5.0 -52.57628 13.235 20 20
# rv 600.0021 -481.31598 29.83101 88.85511 118.68612 3.0 -31.73864 86.95 20 20
# term 636.52187 -651.5823 -16.17885 1.11842 -15.06043 5.0 -45.67414 -60.74 0 0
# term means for additive bridge 640.05218 -655.19613 -16.26858 1.12462 -15.14396 5.0 -45.71504 -60.859
# term vs rv gross net medians -133.74655 -147.69
# term vs vix gross net medians -80.87171 -73.975
# credit 683.21759 -663.77416 -23.67999 43.12343 19.44343 4.0 -46.19343 -26.75 20 0
# breadth 741.1289 -748.75986 1.75612 -9.38708 -7.63096 5.0 -55.75904 -63.39 0 0
# end CAGR DD Sharpe lossYears worstYear orders fees worstDayUSD lossDayPct
# hold 774.945 11.74681 -33.71727 0.60505 1.0 -18.41465 2.0 4.275 -57.09442 45.60966
# vix 788.18 12.22726 -20.89063 0.75064 1.0 -11.24921 28.0 53.385 -32.50657 45.91072
# rv 861.895 14.8064 -20.89063 0.85068 1.0 -11.75271 17.0 32.61 -40.28063 45.71001
# term 714.205 9.45842 -24.5631 0.59285 1.0 -16.71048 25.0 46.28 -32.50239 45.91072
# credit 748.195 10.75599 -23.07359 0.66249 1.0 -15.7516 26.0 49.445 -30.87265 45.91072
# breadth 711.555 9.35533 -20.89977 0.60114 1.0 -14.05723 30.0 55.985 -33.06436 46.11142
# vix joint vs passive 20
# rv joint vs passive 20
# term joint vs passive 0
# credit joint vs passive 0
# breadth joint vs passive 0
# 2023 2025 536 clusters 6 BS MCB raw
# vix 0.0942637 0.0026735 0
# rv 0.0931548 0.0045814 1
# term 0.0939922 0.0035679 1
# credit 0.0942116 0.002631 0
# breadth 0.0944416 0.002654 0
# median avoided missed matched other grossDelta matchedSpells implDelta netDelta grossWins netWins
# vix 213.33234 -263.08404 -1.57186 -48.17984 -49.7517 2.0 -30.2733 -80.025 0 0
# rv 73.23546 -53.86307 26.78257 -7.41018 19.3724 1.0 -10.64622 8.725 20 20
# term 225.0071 -264.57061 26.66164 -66.22515 -39.56351 3.0 -30.46149 -70.025 0 0
# term means for additive bridge 225.76151 -265.45767 26.75103 -66.44719 -39.69616 3.0 -30.48684 -70.183
# term vs rv gross net medians -58.93591 -78.75
# term vs vix gross net medians 10.18819 10.0
# credit 213.33234 -263.08404 -1.57186 -48.17984 -49.7517 2.0 -30.2733 -80.025 0 0
# breadth 194.11974 -238.18114 -1.62024 -42.44116 -44.0614 2.0 -26.2436 -70.305 0 0
# end CAGR DD Sharpe lossYears worstYear orders fees worstDayUSD lossDayPct
# hold 886.675 21.35412 -18.75524 1.34285 0.0 17.40302 2.0 4.39 -40.61063 42.61751
# vix 806.65 17.53051 -19.13422 1.20579 0.0 11.03582 16.0 30.275 -38.59041 42.88598
# rv 895.4 21.75761 -18.8517 1.38524 0.0 15.90368 6.0 11.715 -41.0099 42.75175
# term 816.65 18.02058 -17.49628 1.23839 0.0 12.41233 16.0 30.355 -39.37206 42.75175
# credit 806.65 17.53051 -19.13422 1.20579 0.0 11.03582 16.0 30.275 -38.59041 42.88598
# breadth 816.37 18.00691 -19.13422 1.22758 0.0 12.37379 14.0 26.595 -38.59041 42.75175
# vix joint vs passive 0
# rv joint vs passive 0
# term joint vs passive 0
# credit joint vs passive 0
# breadth joint vs passive 0
# 2026 2026 186 clusters 2 BS MCB raw
# vix 0.1346287 0.0227015 1
# rv 0.1463185 0.0071438 0
# term 0.1309849 0.0261192 2
# credit 0.1341654 0.0238416 1
# breadth 0.1349121 0.0195069 1
# median avoided missed matched other grossDelta matchedSpells implDelta netDelta grossWins netWins
# vix 46.94945 -40.624 10.9845 -4.65905 6.32545 1.0 -7.08641 -0.76 20 0
# rv 16.56825 -10.47367 0.0 6.09459 6.09459 0.0 -3.43627 2.66 20 20
# term 102.29472 -94.41601 20.68562 -12.80691 7.87871 2.0 -13.76194 -5.89 20 0
# term means for additive bridge 102.41441 -94.52648 20.70983 -12.8219 7.88793 2.0 -13.76393 -5.876
# term vs rv gross net medians 1.78412 -8.54
# term vs vix gross net medians 1.55326 -5.12
# credit 46.94945 -40.624 10.9845 -4.65905 6.32545 1.0 -7.08641 -0.76 20 0
# breadth 46.94945 -40.624 10.9845 -4.65905 6.32545 1.0 -7.08641 -0.76 20 0
# end CAGR DD Sharpe lossYears worstYear orders fees worstDayUSD lossDayPct
# hold 509.6 2.12738 -11.45953 0.21108 0.0 1.92 2.0 4.01 -24.5255 50.66084
# vix 508.84 1.95972 -11.45953 0.20482 0.0 1.768 6.0 11.04 -24.48894 50.66084
# rv 512.265 2.71683 -11.45953 0.24823 0.0 2.453 4.0 7.55 -24.65308 50.66084
# term 503.715 0.83094 -11.1188 0.12779 0.0 0.743 10.0 18.13 -18.68614 51.54197
# credit 508.84 1.95972 -11.45953 0.20482 0.0 1.768 6.0 11.04 -24.48894 50.66084
# breadth 508.84 1.95972 -11.45953 0.20482 0.0 1.768 6.0 11.04 -24.48894 50.66084
# vix joint vs passive 0
# rv joint vs passive 20
# term joint vs passive 0
# credit joint vs passive 0
# breadth joint vs passive 0
# primary False
