"""#21 SPY 76, 2027-01-01. Reused data.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
OPENBLAS_NUM_THREADS=1 python engine/risk21br.py yahoo.csv
Gilchrist & Zakrajsek doi:10.1257/aer.102.4.1692 motivates credit
stress, not a replication. HYG/IEF relative change also embeds rates.
First 5% breach after 20 clear sessions. Does credit improve prediction
of another 5% close loss vs next close over 20 sessions? Fit only on
past first breaches. Primary credit must beat both event VIX and RV
in Brier and MCB in 2019-22 AND 2023-25. Term, breadth descriptive.
2026 diagnostics only. Preserve #75 RV rule, allow one extra trigger
on first breach if event probability >=.20. No shorter cooldown.
Separate economic requirement: improve net end, DD and Sharpe0 on
>=15/20 starts vs RV in 2019-25. No optimization.
"""
import sys, hashlib
import pandas as pd
import numpy as np
from risk21bp import fit, forecast, predict, measure, ledger, stats, schedule

def events(d,z,keys):
    s=d.SPY
    etf=d['XLK XLF XLE XLV XLI XLY XLP XLU XLB'.split()]
    breach=s<=.95*s.shift().rolling(20).max()
    first=breach & breach.shift().rolling(20).sum().eq(0)
    ix=np.flatnonzero(first)
    assert np.all(np.diff(ix)>=21)
    x=pd.DataFrame(dict(vix=np.log(d['^VIX']),rv=np.log(s.pct_change().rolling(20).std()),
        term=np.log(d['^VIX']/d['^VIX3M']),credit=np.log(d.HYG/d.IEF).diff(20),
        breadth=etf.gt(etf.rolling(50).mean()).mean(axis=1))).loc['2008-05-08':]
    x=x.loc[first.reindex(x.index)]
    assert np.isfinite(x).all().all()
    end=s.index.to_series().shift(-21)
    y=(s.shift(-21).rolling(20).min()<=.95*s.shift(-1)).astype(float).where(end.notna())
    out=z.loc[first.reindex(z.index),['y']].copy()
    assert not z.clear.loc[out.index].any()
    np.testing.assert_allclose(out.y,y[out.index])
    out['terminal']=(s.shift(-21)/s.shift(-1)-1)[out.index]
    for year,b in out.groupby(out.index.year):
        tr=x.index[end[x.index]<z.loc[str(year)].index[0]]
        assert end[tr].max()<z.loc[str(year)].index[0] and y[tr].nunique()==2
        print(year,'train',len(tr),int(y[tr].sum()))
        out.loc[b.index,'prate']=y[tr].mean()
        for k in keys:
            cols=[k] if k in ['vix','rv'] else ['vix',k]
            out.loc[b.index,'p'+k]=fit(x.loc[tr,cols],y[tr]).predict_proba(x.loc[b.index,cols])[:,1]
    return out

def run(d):
    other=None
    if len(sys.argv)>2:
        import runpy, contextlib, io
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            other=runpy.run_path(sys.argv.pop())
    hist,keys=forecast(d)
    old=hist.loc['2019':]
    recent=predict(d,2026)
    cols=['clear','price','y','prv']
    z=pd.concat([old[cols],recent[cols]])
    e=events(d,z,keys)
    s=d.SPY.to_numpy()
    last=-100
    dates=[]
    for i in range(20,len(s)):
        if s[i]<=.95*max(s[i-20:i]):
            dt=d.index[i]
            if i-last>20 and dt in z.index:
                dates.append(dt)
                if i+21<len(s):
                    assert e.at[dt,'y']==any(v<=.95*s[i+1] for v in s[i+2:i+22])
            last=i
    assert dates==list(e.index)
    print(e.round(5).to_string())
    passed=[]
    for a,b in [('2019','2022'),('2023','2025'),('2019','2025'),('2026','2026')]:
        q=e.loc[a:b].dropna(subset=['y'])
        print(a,b,len(q),'loss event',q.y.sum(),'positive terminal',sum(q.terminal>0))
        if not len(q):
            raise ValueError("No mature events")
        scores=measure(q,keys+['rate'])[:,:2]
        for k,r in zip(keys+['rate'],scores):
            print(k,'BS MCB',*r.round(6))
        passed.append((scores[keys.index('credit')]<scores[:2].min(axis=0)).all())
    print('forecast pass',all(passed[:2]) and len(passed)>=2)
    for t in (old,recent):
        base=(t.clear & t.prv.ge(.2)).values
        models={'hold':np.zeros(len(t),bool),'current':base}
        for k in keys:
            models[k]=base | e['p'+k].reindex(t.index).ge(.2).values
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
            if k=='credit':
                better=arr[:,[0,2,3]]>ref[:,[0,2,3]]
                print('credit wins',*better.sum(0),'joint',better.all(1).sum())

if __name__=='__main__':
    with open(sys.argv[1],'rb') as f:
        assert hashlib.sha256(f.read()).hexdigest()=='d4a44131124efe2fd40ca47460f8962af5cbb5bbcbed84e942219204cdf67856'
    run(pd.read_csv(sys.argv[1],index_col=0,parse_dates=True).sort_index().dropna(subset=['SPY']).round(6))


# Günlük 76 | Önceki 75'te sakin dönem filtresini kaldırmak iki dönemde de 0/20.
# Yeni birincil hipotez 1, başarısız 1. Vade ve genişlik keşif amaçlı.
# 2019–25 aynı geçmişte kredi alarmı dört ek düşüşü de kaçırdı.
# 3 yanlış alarm, net son değer farkı -118,205 USD. Başlangıçlar bağımlı.
# 2026 yalnız iki olay. Dokuz sektör genişliği ve HYG/IEF vekil.
# Ayarlı kapanış simülasyonu, sonraki kapanış, 1,50 USD + 10 bp/emir,
# 6 ondalık adet, nakit faizi sıfır, başlangıç 500 USD, ek para yok.
# Claude ilk_alarm.py yolunu ikinci argüman vererek 280 defteri karşılaştır.
# Sırada 20. seans net zararı ile ara düşüşü ayrı hedeflemek var.
# 2019 train 20 4
# 2020 train 22 4
# 2021 train 25 5
# 2022 train 26 5
# 2023 train 29 7
# 2024 train 32 7
# 2025 train 34 7
# 2026 train 36 8
#               y  terminal    prate     pvix      prv    pterm  pcredit  pbreadth
# Date
# 2019-05-29  0.0   0.04977  0.20000  0.14120  0.10397  0.14832  0.15297   0.13316
# 2019-08-05  0.0   0.02168  0.20000  0.19375  0.07071  0.21269  0.22688   0.18235
# 2020-02-25  1.0  -0.20308  0.18182  0.20654  0.34389  0.21893  0.18505   0.19884
# 2020-06-11  0.0   0.03950  0.18182  0.31935  0.74481  0.28597  0.10969   0.46045
# 2020-09-08  0.0   0.00687  0.18182  0.23908  0.29926  0.20782  0.16780   0.34261
# 2021-09-30  0.0   0.05760  0.20000  0.18548  0.08921  0.15171  0.08552   0.19123
# 2022-01-19  0.0  -0.02169  0.19231  0.18105  0.13492  0.12017  0.06051   0.14927
# 2022-04-12  1.0  -0.11498  0.19231  0.18346  0.20268  0.10546  0.04067   0.11956
# 2022-08-26  1.0  -0.09378  0.19231  0.19101  0.27242  0.14097  0.11409   0.08760
# 2022-12-16  0.0   0.02268  0.19231  0.17372  0.28141  0.10776  0.12092   0.10954
# 2023-03-01  0.0   0.01868  0.24138  0.21243  0.15517  0.20900  0.18374   0.34065
# 2023-09-26  0.0  -0.01995  0.24138  0.20204  0.07729  0.20089  0.17956   0.19838
# 2024-04-19  0.0   0.06071  0.21875  0.16107  0.04285  0.16373  0.13948   0.20688
# 2024-08-02  0.0   0.06707  0.21875  0.20286  0.18793  0.20218  0.21975   0.26586
# 2025-03-04  1.0  -0.02889  0.20588  0.19057  0.11295  0.19617  0.19352   0.20003
# 2025-11-20  0.0   0.04222  0.20588  0.21927  0.10394  0.21781  0.20582   0.21003
# 2026-03-20  0.0   0.07431  0.22222  0.23782  0.10919  0.21905  0.22116   0.20680
# 2026-11-05  1.0  -0.01924  0.22222  0.24963  0.32507  0.26781  0.26760   0.32174
# 2019 2022 10 loss event 3.0 positive terminal 6
# vix BS MCB 0.226476 0.055047
# rv BS MCB 0.236104 0.086104
# term BS MCB 0.238946 0.038946
# credit BS MCB 0.250996 0.050996
# breadth BS MCB 0.270073 0.060549
# rate BS MCB 0.223424 0.013424
# 2023 2025 6 loss event 1.0 positive terminal 4
# vix BS MCB 0.142717 0.009384
# rv BS MCB 0.144145 0.033034
# term BS MCB 0.140884 0.007551
# credit BS MCB 0.137755 0.026644
# breadth BS MCB 0.158823 0.025489
# rate BS MCB 0.14754 0.008651
# 2019 2025 16 loss event 4.0 positive terminal 10
# vix BS MCB 0.195066 0.0284
# rv BS MCB 0.201619 0.060994
# term BS MCB 0.202173 0.023601
# credit BS MCB 0.208531 0.031258
# breadth BS MCB 0.228354 0.040854
# rate BS MCB 0.194967 0.007467
# 2026 2026 2 loss event 1.0 positive terminal 1
# vix BS MCB 0.309809 0.309809
# rv BS MCB 0.233727 0.233727
# term BS MCB 0.292041 0.292041
# credit BS MCB 0.292664 0.292664
# breadth BS MCB 0.251405 0.251405
# rate BS MCB 0.32716 0.07716
# forecast pass False
# 2019-01-02 end CAGR DD Sharpe lossYears worstYear orders fees worstDayUSD lossDayPct
# hold 1438.77 16.4352 -33.7173 0.8701 1.0 -18.1754 2.0 4.945 -65.8549 44.2951 negative starts 0
# current 1599.54 18.2254 -20.8906 1.0793 1.0 -11.5553 22.0 44.045 -73.2056 44.4095 negative starts 0
# vix 1503.73 17.1774 -20.8906 1.0386 1.0 -11.5644 30.0 60.22 -70.458 44.4667 negative starts 0
# rv 1585.45 18.0746 -20.8906 1.0774 1.0 -11.5644 24.0 47.675 -72.561 44.4095 negative starts 0
# term 1476.985 16.8743 -20.895 1.0289 1.0 -11.5859 32.0 63.495 -69.2087 44.4667 negative starts 0
# credit 1481.335 16.9244 -20.895 1.0237 1.0 -11.5773 28.0 55.935 -69.4121 44.4095 negative starts 0
# credit wins 0 0 0 joint 0
# breadth 1462.875 16.7133 -20.8906 1.0195 1.0 -11.5644 32.0 64.47 -68.5495 44.4667 negative starts 0
# 2026-01-02 end CAGR DD Sharpe lossYears worstYear orders fees worstDayUSD lossDayPct
# hold 509.6 2.1274 -11.4595 0.2111 0.0 1.92 2.0 4.01 -24.5255 50.6608 negative starts 0
# current 512.265 2.7168 -11.4595 0.2482 0.0 2.453 4.0 7.55 -24.6531 50.6608 negative starts 0
# vix 492.21 -1.7355 -9.5784 -0.0665 1.0 -1.558 8.0 14.49 -23.623 51.1014 negative starts 19
# rv 513.855 3.0754 -9.5457 0.2844 0.0 2.771 6.0 11.1 -24.6531 51.1014 negative starts 0
# term 492.21 -1.7355 -9.5784 -0.0665 1.0 -1.558 8.0 14.49 -23.623 51.1014 negative starts 19
# credit 492.21 -1.7355 -9.5784 -0.0665 1.0 -1.558 8.0 14.49 -23.623 51.1014 negative starts 19
# credit wins 0 20 0 joint 0
# breadth 492.21 -1.7355 -9.5784 -0.0665 1.0 -1.558 8.0 14.49 -23.623 51.1014 negative starts 19
