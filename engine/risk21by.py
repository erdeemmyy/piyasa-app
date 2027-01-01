"""#21 SPY 83 | 2027-01-01. Same sample. No tuning.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
OPENBLAS_NUM_THREADS=1 python engine/risk21by.py yahoo.csv
Optional second argument Claude ilk_alarm.py with siblings.
Daniel & Moskowitz NBER w20439 motivates testing rebounds, not
a replication. Keep #81 RV probability and 20-session schedule.
After each reduction, move once to 75% if SPY and >=5/9 sectors
close above their respective prior five closes. No reset across
adjacent defensive periods. SPY-only descriptive control.
Require higher end and Sharpe0 and no deeper DD vs both RV and
hold on >=15/20 starts per era 2019-22 and 2023-25. 2026 diagnostic.
Adjusted close t+1 proxy, 6dp shares, $500, zero cash yield,
$1.50+10bp/order. No historical quotes for realized spreads.
"""
import numpy as np
import pandas as pd
import contextlib,io,runpy,hashlib,sys
from decimal import Decimal as D, ROUND_DOWN, ROUND_HALF_EVEN
from risk21bd import affordable
from risk21br import predict,measure,ledger,stats,schedule
from risk21bb import spans

def stage(state,trigger):
    w=1-.5*state
    for a,b in spans(state):
        hit=np.flatnonzero(trigger[a+1:b])
        if len(hit):
            w[a+1+hit[0]:b]=.75
    active=False
    for i in range(len(state)-2):
        active=bool(state[i] and i and state[i-1] and (active or trigger[i]))
        assert (w[i]==.75)==active
    return w

def account(p,targets):
    cash,q=D(500),D(0)
    def cents(v):
        return v.quantize(D('.01'),rounding=ROUND_HALF_EVEN)
    nav=np.full(len(p),500.)
    fees=D(0)
    changes=np.r_[1,np.flatnonzero(np.diff(targets[:-2]))+2,len(p)-1]
    for i,j in zip(changes,np.r_[changes[1:],len(p)]):
        f=D(str(p[i]))
        w=D(0) if i==len(p)-1 else D(str(targets[i-1]))
        gap=w*(cash+q*f-D('1.50'))-q*f
        u=(gap/(f*(1+w*D('.001').copy_sign(gap)))).quantize(D('.000001'),rounding=ROUND_DOWN)
        gross=cents(abs(u)*f)
        fee=cents(D('1.50')+gross*D('.001'))
        if u>0 and gross+fee>cash:
            assert w==1 and gross+fee-cash<=D('.01')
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

def run(d,mirror):
    np.testing.assert_equal(stage(np.array([1,1,1,0,1,1,0,0],bool),
        np.array([1,0,1,0,1,0,0,0],bool)),[.5,.5,.75,1,.5,.5,1,1])
    etf=d['SPY XLK XLF XLE XLV XLI XLY XLP XLU XLB'.split()]
    assert etf.loc['2018':].notna().all().all()
    high=etf>etf.shift().rolling(5).max()
    z=pd.concat([predict(d,yr) for yr in range(2019,2027)])
    z['spy']=high.SPY
    z['wide']=high.SPY & high.iloc[:,1:].sum(axis=1).ge(5)
    keys=['vix','rv','term','credit','breadth']
    for yr,b in z.groupby(z.index.year):
        if mirror:
            X=mirror['X']
            train=X[X.bit<b.index[0]]
            dates=b.index[b.y.notna()]
            for k in keys:
                other=mirror['tahmin'](train,X.loc[dates],k)
                np.testing.assert_allclose(other,z.loc[dates,'p'+k],rtol=0,atol=1e-8)
    passed=[]
    for a,c in [('2019','2022'),('2023','2025'),('2026','2026')]:
        t=z.loc[a:c]
        q=t[t.clear & t.y.notna()]
        print(a,c,len(q),int(q.y.sum()),'probability BS MCB')
        for k,r in zip(keys,measure(q,keys)):
            print(k,*r[:2].round(6))
        rows={}
        for j in range(20):
            b=t.iloc[j:]
            flags=(b.clear & b.prv.ge(.2)).values
            st=schedule(flags,True)[0]
            paths={'hold':np.ones(len(b)),'rv':1-.5*st}
            for k in ('spy','wide'):
                paths[k]=stage(st,b[k].values)
            if mirror:
                np.testing.assert_array_equal(paths['rv'][:-2],mirror['kural_agirlik'](flags[:-2])[0])
            for k,w in paths.items():
                p=b.price.values
                nav,n,fees=account(p,w)
                if k=='rv':
                    np.testing.assert_allclose(nav,ledger(p,st)[0],atol=1e-9,rtol=0)
                if mirror:
                    alt,count,cost=mirror['defter2'](p[1:],w[:-2])
                    np.testing.assert_allclose(nav,alt,rtol=0,atol=1e-8)
                    assert count==n and abs(cost-fees)<1e-8
                changes=np.flatnonzero(np.diff(w[:-2])==.25)+1
                adds=changes[w[changes]==.75]
                if j==0 and k=='wide':
                    print('staged fill dates and isolated end effects')
                    for i in adds:
                        alt=w.copy()
                        h=i
                        while h<len(w) and w[h]==.75:
                            alt[h]=.5
                            h+=1
                        print(b.index[i+1].date(),round(nav[-1]-account(p,alt)[0][-1],2))
                r=stats(nav,b.index)+[n,fees,np.diff(nav).min(),100*np.mean(np.diff(nav)<0),len(adds)]
                rows.setdefault(k,[]).append(r)
        print('end CAGR DD Sharpe lossYears worstYear orders fees worstDayUSD lossDayPct adds')
        for k,v in rows.items():
            print(k,*np.median(v,axis=0).round(5))
        ok=np.ones(20,bool)
        for k in ('rv','hold'):
            delta=np.array(rows['wide'])-np.array(rows[k])
            good=(delta[:,0]>1e-9)&(delta[:,2]>=-1e-9)&(delta[:,3]>1e-9)
            ok &= good
            print('wins vs',k,good.sum())
        passed.append(ok.sum()>=15)
        print('joint',ok.sum())
    print('primary',all(passed[:2]))

if __name__=='__main__':
    with open(sys.argv[1],'rb') as f:
        assert hashlib.sha256(f.read()).hexdigest()=='d4a44131124efe2fd40ca47460f8962af5cbb5bbcbed84e942219204cdf67856'
    mirror=None
    if len(sys.argv)>2:
        with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
            mirror=runpy.run_path(sys.argv.pop())
    run(pd.read_csv(sys.argv[1],index_col=0,parse_dates=True).sort_index().dropna(subset=['SPY']).round(6),mirror)

# Günlük 83 | 82 şiddet modeli iki kesitte 0/20, Claude d5a8ab4f teyidi.
# 76–83 birincil hipotezler 6 başarısız, 2 geçti. 83 iki kesitte ortak 0/20.
# İlk başlangıçlarda 7+2 ek alımın 6'sı net son değeri düşürdü.
# 5 Mart 2020 tekil etki −53,51 USD. Etkiler toplanmaz.
# 2026 11 Aralık'a kadar sektör teyitli alım yok. Bağımlı başlangıçlar.
# Claude tahmin ve defter2 ile olgun günler ve 240 portföy doğrulandı.
# Sonraki soru, nakit yerine kısa vadeli Hazine ETF’si masrafı karşılar mı?
# Önce gerçek fiyat ve temettü geçmişi gerekli. IEF kısa vade vekili sayılmayacak.
# 2019 2022 564 92 probability BS MCB
# vix 0.140908 0.00499
# rv 0.133642 0.008059
# term 0.141332 0.005489
# credit 0.141138 0.00518
# breadth 0.141679 0.005644
# staged fill dates and isolated end effects
# 2020-03-05 -53.51
# 2020-05-11 16.03
# 2021-03-12 8.58
# 2021-12-27 -6.98
# 2022-05-05 -13.59
# 2022-08-11 -17.03
# 2022-11-23 -3.05
# end CAGR DD Sharpe lossYears worstYear orders fees worstDayUSD lossDayPct adds
# hold 774.945 11.74681 -33.71727 0.60505 1.0 -18.41465 2.0 4.275 -57.09442 45.60966 0.0
# rv 861.895 14.8064 -20.89063 0.85068 1.0 -11.75271 17.0 32.61 -40.28063 45.71001 0.0
# spy 782.38 12.01736 -27.14553 0.67148 1.0 -17.09134 24.0 42.755 -43.29218 46.01107 7.0
# wide 796.105 12.51222 -27.14553 0.69662 1.0 -15.63691 24.0 42.8 -43.29218 46.01107 7.0
# wins vs rv 0
# wins vs hold 20
# joint 0
# 2023 2025 536 55 probability BS MCB
# vix 0.094264 0.002674
# rv 0.093155 0.004581
# term 0.093992 0.003568
# credit 0.094212 0.002631
# breadth 0.094442 0.002654
# staged fill dates and isolated end effects
# 2023-02-16 -13.91
# 2025-01-22 0.72
# end CAGR DD Sharpe lossYears worstYear orders fees worstDayUSD lossDayPct adds
# hold 886.675 21.35412 -18.75524 1.34285 0.0 17.40302 2.0 4.39 -40.61063 42.61751 0.0
# rv 895.4 21.75761 -18.8517 1.38524 0.0 15.90368 6.0 11.715 -41.0099 42.75175 0.0
# spy 882.585 21.16017 -18.7902 1.34405 0.0 15.98064 8.0 14.675 -40.42373 42.75175 2.0
# wide 882.585 21.16017 -18.7902 1.34405 0.0 15.98064 8.0 14.675 -40.42373 42.75175 2.0
# wins vs rv 0
# wins vs hold 0
# joint 0
# 2026 2026 186 32 probability BS MCB
# vix 0.134629 0.022702
# rv 0.146319 0.007144
# term 0.130985 0.026119
# credit 0.134165 0.023842
# breadth 0.134912 0.019507
# staged fill dates and isolated end effects
# end CAGR DD Sharpe lossYears worstYear orders fees worstDayUSD lossDayPct adds
# hold 509.6 2.12738 -11.45953 0.21108 0.0 1.92 2.0 4.01 -24.5255 50.66084 0.0
# rv 512.265 2.71683 -11.45953 0.24823 0.0 2.453 4.0 7.55 -24.65308 50.66084 0.0
# spy 507.99 1.77459 -11.45953 0.18957 0.0 1.598 5.0 9.04 -24.44816 50.66084 1.0
# wide 512.265 2.71683 -11.45953 0.24823 0.0 2.453 4.0 7.55 -24.65308 50.66084 0.0
# wins vs rv 0
# wins vs hold 20
# joint 0
# primary False
