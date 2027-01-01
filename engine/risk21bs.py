"""#21 SPY 77 | 2027-01-01. Same sample as 76.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
OPENBLAS_NUM_THREADS=1 python engine/risk21bs.py yahoo.csv
Optional second argument: Claude ilk_alarm.py with siblings.
https://www.cboe.com/tradable_products/vix/term_structure
Hypothesis: near vs 3M stress distinguishes persistent loss from
temporary volatility. Predict negative net 500 USD standalone round
trip (next adjusted close to 20 sessions later). Require VIX + term
to beat VIX, RV and historical rate on Brier and CORP MCB in both
2019-22 and 2023-25 on clear days. Other additions descriptive.
Secondary barrier task unchanged. Economic gate: veto current RV
reductions unless predicted net loss >=50%, require higher end,
Sharpe0 and shallower DD jointly on >=15/20 starts vs RV 2019-25.
2026 diagnostic. No tuning. Independent labels reset $500, portfolio
never resets within a period. Cash 0%, 6dp, $1.50 + 10bp/order.
"""
import sys, hashlib, io, contextlib, runpy
import numpy as np
import pandas as pd
from risk21br import fit, forecast, predict, measure, ledger, stats, schedule

def run(d,other):
    hist,keys=forecast(d)
    z=pd.concat([hist.loc['2019':],predict(d,2026)])
    s=d.SPY
    assert z.index.equals(s.loc['2019':].index)
    etf=d['XLK XLF XLE XLV XLI XLY XLP XLU XLB'.split()]
    x=pd.DataFrame(dict(vix=np.log(d['^VIX']),rv=np.log(s.pct_change().rolling(20).std()),
        term=np.log(d['^VIX']/d['^VIX3M']),credit=np.log(d.HYG/d.IEF).diff(20),
        breadth=etf.gt(etf.rolling(50).mean()).mean(axis=1))).loc['2008-05-08':]
    assert np.isfinite(x).all().all() and etf.loc[x.index].notna().all().all()
    end=s.index.to_series().shift(-21)
    loss=pd.Series(np.nan,index=s.index)
    for i in range(s.index.get_loc(x.index[0]),len(s)-21):
        p=s.values[i:i+22]
        nav,n,fee=ledger(p,np.zeros(22,bool))
        assert n==2
        loss.iloc[i]=float(nav[-1]<500)
        if other:
            alt=other['defter2'](p[1:],np.ones(20))
            np.testing.assert_allclose(nav,alt[0],rtol=0,atol=1e-8)
            assert alt[1:]==(n,fee)
    net=z[['clear']].copy()
    net['y']=loss[z.index]
    assert net.y.isna().equals(z.y.isna())
    for year,b in z.groupby(z.index.year):
        tr=x.index[end[x.index]<b.index[0]]
        assert end[tr].max()<b.index[0] and loss[tr].notna().all()
        net.loc[b.index,'prate']=loss[tr].mean()
        for k in keys:
            cols=[k] if k in ('vix','rv') else ['vix',k]
            net.loc[b.index,'p'+k]=fit(x.loc[tr,cols],loss[tr]).predict_proba(x.loc[b.index,cols])[:,1]
    passed=[]
    for a,b in [('2019','2022'),('2023','2025'),('2019','2025'),('2026','2026')]:
        q=net.loc[a:b].dropna(subset=['y'])
        q=q[q.clear]
        h=z.loc[q.index]
        print(a,b,'clear, barrier, net loss, barrier without net loss, net loss without barrier',
              len(q),int(h.y.sum()),int(q.y.sum()),sum(h.y>q.y),sum(q.y>h.y))
        # Descriptive checks, no rule changes. Offset by actual SPY sessions.
        gross=s.shift(-21)[q.index]/s.shift(-1)[q.index]-1
        missed=(q.y>h.y)
        print('nonnegative gross but negative net',sum((gross>=0)&q.y.eq(1)),
              'of which no barrier',sum((gross>=0)&missed))
        idx=s.index.get_indexer(q.index)
        rates=[]
        for j in range(20):
            use=(idx%20==j)&q.y.eq(1)
            if use.any():
                rates.append(missed[use].mean())
        print('no barrier share among losses, offsets n min median max',
              len(rates),np.round([min(rates),np.median(rates),max(rates)],4))
        m=measure(q,keys+['rate'])[:,:2]
        for k,r in zip(keys+['rate'],m):
            print(k,'net BS MCB',*r.round(6))
        print('barrier BS MCB',measure(h,keys)[:,:2].round(6).tolist())
        passed.append((m[keys.index('term')]<m[[keys.index('vix'),keys.index('rv'),-1]].min(0)).all())
    print('primary',passed[0] and passed[1])
    for t in (z.loc[:'2025'],z.loc['2026':]):
        base=(t.clear & t.prv.ge(.2)).values
        models={'hold':np.zeros(len(t),bool),'current':base}
        for k in keys:
            models[k]=base & net.loc[t.index,'p'+k].ge(.5).values
        print('raw RV dates, term retained',base.sum(),models['term'].sum())
        print(t.index[0].date(),'end CAGR DD Sharpe lossYears worstYear orders fees worstDayUSD lossDayPct')
        for k,f in models.items():
            rows=[]
            for j in range(20):
                b=t.iloc[j:]
                nav,n,fees=ledger(b.price.values,schedule(f[j:],True)[0])
                if other:
                    w=other['kural_agirlik'](f[j:-2])[0]
                    check,count,cost=other['defter2'](b.price.values[1:],w)
                    np.testing.assert_allclose(nav,check,rtol=0,atol=1e-8)
                    assert n==count and abs(fees-cost)<1e-7
                rows.append(stats(nav,b.index)+[n,fees,np.diff(nav).min(),100*np.mean(np.diff(nav)<0)])
            arr=np.array(rows)
            print(k,*np.median(arr,axis=0).round(4),'negative starts',sum(arr[:,0]<500))
            if k=='current':
                ref=arr
            if k=='term':
                better=arr[:,[0,2,3]]>ref[:,[0,2,3]]+1e-9
                print('term wins',*better.sum(0),'joint',better.all(1).sum())

if __name__=='__main__':
    with open(sys.argv[1],'rb') as f:
        assert hashlib.sha256(f.read()).hexdigest()=='d4a44131124efe2fd40ca47460f8962af5cbb5bbcbed84e942219204cdf67856'
    other=None
    if len(sys.argv)>2:
        with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
            other=runpy.run_path(sys.argv.pop())
    run(pd.read_csv(sys.argv[1],index_col=0,parse_dates=True).sort_index().dropna(subset=['SPY']).round(6),other)

# Günlük 77 | 76 kredi 0/4, 3 yanlış alarm, Claude b813cfde teyit etti.
# 76–77 iki birincil hipotez, iki başarısızlık. Diğer kollar betimsel.
# 1100 sakin günde 439 net zarar, 297'sinde %5 eşiği hiç görülmedi.
# Bu 297'nin 91'i brüt kayıp göstermedi. 20 ayrı başlangıçta medyan
# eşiksiz zarar payı %66,21. Gruplar birbirinden bağımsız değil.
# Vade veto kuralı 74 günün tümünü eledi, pasife döndü. Eşik ayarlanmadı.
# Sonraki soru: sabit 500 USD gidiş dönüş yerine mevcut pozisyonu
# yarıya indirip geri alma maliyeti sonrası kaçınılan kayıp ne kadar?
# numpy 2.3.5 pandas 2.2.3 sklearn 1.8.0. Ayarlı fiyatlar işlem vekili.
# 2019 2022 clear, barrier, net loss, barrier without net loss, net loss without barrier 564 92 244 0 152
# nonnegative gross but negative net 50 of which no barrier 49
# no barrier share among losses, offsets n min median max 20 [0.4    0.6182 0.8333]
# vix net BS MCB 0.247973 0.002512
# rv net BS MCB 0.248658 0.003198
# term net BS MCB 0.24975 0.006736
# credit net BS MCB 0.248114 0.006134
# breadth net BS MCB 0.246305 0.003383
# rate net BS MCB 0.247871 0.00241
# barrier BS MCB [[0.140908, 0.00499], [0.133642, 0.008059], [0.141332, 0.005489], [0.141138, 0.00518], [0.141679, 0.005644]]
# 2023 2025 clear, barrier, net loss, barrier without net loss, net loss without barrier 536 55 195 5 145
# nonnegative gross but negative net 43 of which no barrier 42
# no barrier share among losses, offsets n min median max 20 [0.4286 0.7778 0.9   ]
# vix net BS MCB 0.233622 0.007254
# rv net BS MCB 0.23342 0.023668
# term net BS MCB 0.234257 0.005543
# credit net BS MCB 0.233826 0.005965
# breadth net BS MCB 0.234816 0.011579
# rate net BS MCB 0.23335 0.002602
# barrier BS MCB [[0.094264, 0.002674], [0.093155, 0.004581], [0.093992, 0.003568], [0.094212, 0.002631], [0.094442, 0.002654]]
# 2019 2025 clear, barrier, net loss, barrier without net loss, net loss without barrier 1100 147 439 5 297
# nonnegative gross but negative net 93 of which no barrier 91
# no barrier share among losses, offsets n min median max 20 [0.5    0.6621 0.8261]
# vix net BS MCB 0.24098 0.001449
# rv net BS MCB 0.241233 0.0017
# term net BS MCB 0.242201 0.00369
# credit net BS MCB 0.241152 0.003315
# breadth net BS MCB 0.240707 0.005006
# rate net BS MCB 0.240795 0.000978
# barrier BS MCB [[0.118179, 0.002887], [0.113914, 0.0039], [0.118265, 0.002777], [0.118272, 0.002921], [0.118662, 0.003089]]
# 2026 2026 clear, barrier, net loss, barrier without net loss, net loss without barrier 186 32 125 3 96
# nonnegative gross but negative net 24 of which no barrier 23
# no barrier share among losses, offsets n min median max 20 [0.6    0.8    0.8571]
# vix net BS MCB 0.291997 0.093954
# rv net BS MCB 0.292753 0.089967
# term net BS MCB 0.291745 0.092402
# credit net BS MCB 0.292636 0.08923
# breadth net BS MCB 0.292731 0.093502
# rate net BS MCB 0.294286 0.073884
# barrier BS MCB [[0.134629, 0.022702], [0.146319, 0.007144], [0.130985, 0.026119], [0.134165, 0.023842], [0.134912, 0.019507]]
# primary False
# raw RV dates, term retained 74 0
# 2019-01-02 end CAGR DD Sharpe lossYears worstYear orders fees worstDayUSD lossDayPct
# hold 1438.77 16.4352 -33.7173 0.8701 1.0 -18.1754 2.0 4.945 -65.8549 44.2951 negative starts 0
# current 1599.54 18.2254 -20.8906 1.0793 1.0 -11.5553 22.0 44.045 -73.2056 44.4095 negative starts 0
# vix 1438.77 16.4352 -33.7173 0.8701 1.0 -18.1754 2.0 4.945 -65.8549 44.2951 negative starts 0
# rv 1438.77 16.4352 -33.7173 0.8701 1.0 -18.1754 2.0 4.945 -65.8549 44.2951 negative starts 0
# term 1438.77 16.4352 -33.7173 0.8701 1.0 -18.1754 2.0 4.945 -65.8549 44.2951 negative starts 0
# term wins 0 0 0 joint 0
# credit 1438.77 16.4352 -33.7173 0.8701 1.0 -18.1754 2.0 4.945 -65.8549 44.2951 negative starts 0
# breadth 1438.77 16.4352 -33.7173 0.8701 1.0 -18.1754 2.0 4.945 -65.8549 44.2951 negative starts 0
# raw RV dates, term retained 5 0
# 2026-01-02 end CAGR DD Sharpe lossYears worstYear orders fees worstDayUSD lossDayPct
# hold 509.6 2.1274 -11.4595 0.2111 0.0 1.92 2.0 4.01 -24.5255 50.6608 negative starts 0
# current 512.265 2.7168 -11.4595 0.2482 0.0 2.453 4.0 7.55 -24.6531 50.6608 negative starts 0
# vix 509.6 2.1274 -11.4595 0.2111 0.0 1.92 2.0 4.01 -24.5255 50.6608 negative starts 0
# rv 509.6 2.1274 -11.4595 0.2111 0.0 1.92 2.0 4.01 -24.5255 50.6608 negative starts 0
# term 509.6 2.1274 -11.4595 0.2111 0.0 1.92 2.0 4.01 -24.5255 50.6608 negative starts 0
# term wins 0 0 0 joint 0
# credit 509.6 2.1274 -11.4595 0.2111 0.0 1.92 2.0 4.01 -24.5255 50.6608 negative starts 0
# breadth 509.6 2.1274 -11.4595 0.2111 0.0 1.92 2.0 4.01 -24.5255 50.6608 negative starts 0
