"""#32 technology first. Run python engine/tech32.py basket yahoo.csv
Trade engine ind/setup and wl_engine.zigzag as at 2981b3ccc23dd3b1d83fee49327a160a39383f04.
Input individual_stocks_5yr/*_data.csv from
selimamrouni/Deep-Portfolio-Management-Reinforcement-Learning d0a4d04ae6f8f1af95d8857d134db52ab1fd06ff
plus MSFT_data.csv from Hibasajid96/Time-Series-Data-Analysis 17fd248fd6021747282da9be761d7a20f6f75912
and NVDA.csv (working directory) from AniketP04/Portfolio-Optimization-Using-Market-Correlations 6ec2cdc9c68b391a48564f59fb123e87286e18e4.
SPY as in breakout32.py. Sector buckets analytical, not vintage GICS.
Mid subset from SEC 936958/000110465915003889/a14-24793_1n30d.htm,
only from Feb 2015, selected survivors, not membership at each date.
Lo et al NBER w7613 motivates objective pattern tests. Require in both
epochs higher success, nonlower H2 and >=half wins retained per horizon.
Not live portfolio. Same OHLC bars can touch stop and target, mark unknown.
"""
import pandas as pd
import sys
from pathlib import Path
from trade_engine import ind,setup

groups={
'Tech':'AAPL ACN ADBE ADI ADP ADSK AKAM AMAT AMD ANSS AVGO CDNS MSFT NVDA',
'Health':'A ABBV ABC ABT AET AGN ALGN ALXN AMGN ANTM BAX BDX BIIB BMY BSX CAH CELG CI CERN',
'Industrial':'AAL ALK ALLE AME AOS ARNC AYI BA CAT CHRW',
'Finance':'AFL AIG AIZ AJG ALL AMG AMP AON AXP BAC BBT BEN BHF BK BLK BRK.B CBOE CINF C ADS CB CFG',
'Utility':'AEE AEP AES AWK',
'Energy':'ANDV APA APC BHGE CHK',
'Materials':'ALB APD AVY BLL CF',
'Discretionary':'AAP AMZN APTV AZO BBY BWA CCL',
'Staples':'ADM BF.B CAG CHD',
'RealEstate':'AIV AMT ARE AVB BXP CBG CCI',
'Communication':'ATVI CBS CHTR'}
sector={s:k for k,v in groups.items() for s in v.split()}
sector.update(APH='Tech',CA='Tech')
mid=set('AYI AAP AMD ALK ALB ARE ALGN ANSS AOS AJG CDNS CBOE CHD'.split())

def hits(path,stop,target):
    for o,h,l in path[['Open','High','Low']].values:
        if o<=stop: return 0
        if o>=target: return 1
        if l<=stop: return None if h>=target else 0
        if h>=target: return 1
    return 0

def run():
    spy=pd.read_csv(sys.argv[2],index_col=0,parse_dates=True).SPY.dropna().loc['2013-02-08':'2018-02-07']
    rows=[]
    for f in sorted(Path(sys.argv[1]).glob('*_data.csv'))+[Path('NVDA.csv')]:
        name=f.stem.split('_')[0]
        if name not in sector: raise ValueError(name)
        raw=pd.read_csv(f,index_col=0)
        raw.index=pd.to_datetime(raw.index,format='%d-%m-%Y' if name=='NVDA' else '%Y-%m-%d')
        d=raw.rename(columns=str.title).reindex(spy.index)
        cols=['Open','High','Low','Close','Volume']
        good=d[cols].gt(0).all(axis=1)&(d.High>=d[['Open','Close']].max(axis=1))&(d.Low<=d[['Open','Close']].min(axis=1))
        x=ind(d.loc[good,cols])
        if len(x)<91: continue
        top=x.High.shift().rolling(20).max()
        rs=(x.Close/spy.loc[x.index]).pct_change(20)
        rng=(x.High-x.Low)/x.Close
        flags=(x.Close>top)&(x.Volume>1.3*x.VMA)&(x.Close>x.EMA20)
        last={10:-1,40:-1}
        for i in flags.to_numpy().nonzero()[0]:
            if i<79: continue
            b=next((v for v in setup(x.iloc[:i+1],0) if v['side']=='LONG' and v['type']=='Kırılım'),None)
            if not b: continue
            day=x.index[i]
            epoch=int(day.year>=2016)
            for h in last:
                if i<=last[h] or i+h>=len(x) or (x.index[i+h].year>=2016)!=epoch: continue
                if spy.index.get_loc(x.index[i+h])-spy.index.get_loc(x.index[i-79])!=79+h: continue
                last[h]=i+h
                for delay in (0,1):
                    bar=x.iloc[i+1]
                    if delay and (bar.Low<=b['stop'] or bar.High>=b['t1']): continue
                    path=x.iloc[i+1+delay:i+1+h]
                    a,c=[hits(path,b['stop'],b[k]) for k in ('t1','t2')]
                    assert c!=1 or a==1
                    rows.append(dict(symbol=name,sector=sector[name],mid=name in mid and day>=pd.Timestamp('2015-02-01'),
                        h=h,delay=delay,epoch=epoch,win=a,h2=c,
                        narrow=rng.iloc[i-5:i].mean()<rng.iloc[i-20:i-5].mean(),
                        dry=x.Volume.iloc[i-5:i].mean()<x.Volume.iloc[i-20:i-5].mean(),
                        strong=rs.iloc[i]>0,hold=bar.Close>top.iloc[i],
                        retest=bar.Low<=top.iloc[i]<bar.Close))
    z=pd.DataFrame(rows)
    print("tech",z[z.sector=="Tech"].symbol.nunique(), "missing",set(sector)-set(z.symbol))
    # Post hoc concentration check. No parameter selection.
    for h,delay,k in [(10,0,'narrow'),(40,1,'hold')]:
        u=z[(z.h==h)&(z.delay==delay)&(z.sector=='Tech')]
        for title,g in [('exApple',u[u.symbol!='AAPL']),('mid',z[(z.h==h)&(z.delay==delay)&z.mid]),('early',u[u.epoch==0]),('late',u[u.epoch==1])]:
            print(title,h,len(g),round(100*g.win.mean(),2),len(g[g[k]]),round(100*g[g[k]].win.mean(),2))
        loo=[]
        for symbol in u.symbol.unique():
            t=u[u.symbol!=symbol]
            loo.append(100*(t[t[k]].win.mean()-t.win.mean()))
        print('leave one out pp',min(loo),max(loo))
    print('symbols',z.symbol.nunique(), 'mid',z[z.mid].symbol.unique())
    print(z[z.delay==0].groupby(['sector','h']).win.agg(['size','count','sum','mean']).round(3))
    for title,u in [('tech',z[z.sector=='Tech']),('all',z),('mid',z[z.mid])]:
        for h in (10,40):
            for delay,names in [(0,['narrow','dry','strong']),(1,['hold','retest'])]:
                b=u[(u.h==h)&(u.delay==delay)]
                for k in ['base']+names:
                    a=b if k=='base' else b[b[k]]
                    def gate(ep):
                        t,r=a[a.epoch==ep],b[b.epoch==ep]
                        return t.win.mean()>r.win.mean() and t.h2.mean()>=r.h2.mean() and t.win.sum()>=r.win.sum()/2
                    passed=all(gate(ep) for ep in [0,1])
                    if title!='mid' or k=='base' or passed:
                        print(title,h,delay,k,*[int(a[v].sum()) for v in ['win','h2']],a.win.count(),a.h2.count(),round(a.win.mean()*100,1),round(a.h2.mean()*100,1),passed)
if __name__=='__main__':
    for o,hi,lo,want in [(100,112,89,None),(111,112,89,1),(89,112,85,0),(100,110,93,1),(100,109,91,0)]:
        assert hits(pd.DataFrame([dict(Open=o,High=hi,Low=lo)]),90,110)==want
    run()

# Reproduction: copy trade_engine.py and wl_engine.py from pinned main
# into an isolated folder next to this file (only zigzag needed from wl_engine).
# git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
# Run python tech32.py basket yahoo.csv from there. No persistent trade data.
# Log. Prior 52-week ETF screen failed both. 102 inputs, 100 qualifying,
# 11 sectors. Alphabet bias, survivorship, selected 13 MidCap survivors.
# Not full engine: no ranking, portfolio, regime, trailing or execution.
# Feb 2013-Feb 2018 split at 2016, first eligible then lock h bars.
# Primary Tech failed 8/10. 10d narrow 59/334 -> 40/200, H2 14->11.
# 40d hold 84/206 -> 77/176 H2 38->35 (both delayed, targets frozen).
# All sectors failed 7/10, mid 7/10. Exploratory, no adjusted inference.
# Next: untouched period and control for H1 distance and next open gaps.
