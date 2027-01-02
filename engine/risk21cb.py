"""#21 SPY 86 | 2027-01-02. Frozen #85, reused data.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
OPENBLAS_NUM_THREADS=1 python engine/risk21cb.py yahoo.csv
Optional second argument Claude ilk_alarm.py with siblings.
Sensitivity to worst removal inspired by doi:10.1098/rsta.2024.0614.
Exact enumeration, no AMIP approximation. Ex post diagnostics only.
Primary: turn off the single most favorable Friday hedge in each
path. Gross advantage vs passive must remain positive on >=15/20
overlapping starts in BOTH eras. 2026 diagnostic. No rule changes.
Secondary: remove 20 consecutive SPY forecast dates maximizing
summed Brier savings vs VIX per model. Compare BS and CORP MCB
on retained identical dates within each comparison. No refit.
Frozen purged fits, costs and net paths from #85 rerun below.
"""
import contextlib,io,runpy,hashlib,sys
import numpy as np
import pandas as pd
import risk21ca as base

def stress(p,st):
    loc=np.flatnonzero(st[:-2])
    assert len(loc)>0
    r=np.diff(p[1:])/p[1:-1]
    passive=500*p[-1]/p[1]
    gain=np.log1p(.5*r[loc])-np.log1p(r[loc])
    # Exact drop-one via gross log-relative attribution.
    k=gain.argmax()
    delta=passive*np.expm1(gain.sum()-gain[k])
    # Check every alternative via direct daily wealth compounding.
    paths=[]
    for i in loc:
        weight=1-.5*st[:-2]
        weight[i]=1
        paths.append(500*np.prod(1+weight*r)-passive)
    np.testing.assert_allclose(delta,min(paths),atol=1e-8,rtol=0)
    return loc[k],delta,sum(np.array(paths)<=0),len(paths)

def blocks(t):
    q=t[t.clear & t.y.notna()]
    pos=t.index.get_indexer(q.index)
    for k in ['rv','term','credit','breadth']:
        diff=(q.pvix-q.y)**2-(q['p'+k]-q.y)**2
        scores=diff.reindex(t.index,fill_value=0).rolling(20).sum()
        end=t.index.get_loc(scores.idxmax())
        keep=(pos<end-19)|(pos>end)
        np.testing.assert_allclose(diff[~keep].sum(),scores.max(),atol=1e-10)
        pair=base.measure(q[keep],['vix',k])[:,:2]
        print(k,'drop',t.index[end-19].date(),t.index[end].date(),
              'retained',sum(keep),'VIX BS MCB then model',*pair.flatten().round(7))

def run(d,mirror):
    assert stress(np.array([100.,100.,80.,88.]),np.array([True,False,False,False]))[1]==0
    base.run(d,mirror)
    z=pd.concat([base.predict(d,y) for y in range(2019,2027)])
    passed=[]
    for a,c in [('2019','2022'),('2023','2025'),('2026','2026')]:
        t=z.loc[a:c]
        blocks(t)
        gaps=[]
        dates=set()
        for j in range(20):
            b=t.iloc[j:]
            flags=(b.clear & b.prv.ge(.2)).values
            st=base.friday(base.schedule(flags,True)[0],b.index)
            p=b.price.values
            i,delta,flips,total=stress(p,st)
            dates.add(str(b.index[i+1].date()))
            st[i]=False
            nav,n,fees=base.ledger(p,st)
            if mirror:
                w=mirror['kural_agirlik'](flags[:-2])[0].copy()
                w[b.index[1:-1].weekday!=4]=1
                w[i]=1
                alt,count,cost=mirror['defter2'](p[1:],w)
                np.testing.assert_allclose(nav,alt,rtol=0,atol=1e-8)
                assert count==n and abs(cost-fees)<1e-8
            hold=base.ledger(p,np.zeros(len(b),bool))[0]
            gaps.append([delta,nav[-1]-hold[-1]])
            if j==0:
                print(a,'first path',b.index[i+1].date(),b.index[i+2].date(),
                      'SPY %',round(100*(p[i+2]/p[i+1]-1),4),'flips',flips,'of',total)
        wins=(np.array(gaps)>1e-8).sum(axis=0)
        print(a,sorted(dates),'gross net median gaps',*np.median(gaps,axis=0).round(5),'wins',*wins)
        passed.append(wins[0]>=15)
    print('86 primary',all(passed[:2]))
if __name__=='__main__':
    with open(sys.argv[1],'rb') as f:
        assert hashlib.sha256(f.read()).hexdigest()=='d4a44131124efe2fd40ca47460f8962af5cbb5bbcbed84e942219204cdf67856'
    mirror=None
    if len(sys.argv)>2:
        with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
            mirror=runpy.run_path(sys.argv.pop())
    run(pd.read_csv(sys.argv[1],index_col=0,parse_dates=True).sort_index().dropna(subset=['SPY']).round(6),mirror)

# Günlük 86 | 85 net 0/20 iki dönemde, Claude 67423ca5 teyit etti.
# 86 brüt dayanıklılık geçti, net üstünlük yok. 76–86 birincil
# ölçütlerde 8 başarısız, 3 geçti. Bunlar işlem başarısı sayılmaz.
# 85 çıktısı aynı, ilk_alarm.py ile 420 + 60 hesap yolu eşleşti.
# Duyarlılık testi, tarih seçimi geriye dönük. Yeni örneklem yok.
# 2023–25 RV Brier üstünlüğü 16 Ağu–13 Eyl 2023 çıkarılınca kayboldu.
# Sonraki soru: RV'nin Brier avantajı birkaç kriz başlangıcına mı
# bağlı? Çakışan pozitif etiketleri olay başına eşit ağırlıkla ölç.
# 2019 2022 564 92 probability BS MCB
# vix 0.140908 0.00499
# rv 0.133642 0.008059
# term 0.141332 0.005489
# credit 0.141138 0.00518
# breadth 0.141679 0.005644
# Friday intervals and losses 31 15
# end CAGR DD Sharpe lossYears worstYear orders fees worstDayUSD lossDayPct dailyTargetGross
# hold 774.945 11.74681 -33.71727 0.60505 1.0 -18.41465 2.0 4.275 -57.09442 45.60966 780.33523
# vix 788.18 12.22726 -20.89063 0.75064 1.0 -11.24921 28.0 53.385 -32.50657 45.91072 847.41083
# rv 861.895 14.8064 -20.89063 0.85068 1.0 -11.75271 17.0 32.61 -40.28063 45.71001 899.63218
# term 714.205 9.45842 -24.5631 0.59285 1.0 -16.71048 25.0 46.28 -32.50239 45.91072 765.98614
# credit 748.195 10.75599 -23.07359 0.66249 1.0 -15.7516 26.0 49.445 -30.87265 45.91072 801.36595
# breadth 711.555 9.35533 -20.89977 0.60114 1.0 -14.05723 30.0 55.985 -33.06436 46.11142 773.0679
# fri 715.58 9.51175 -29.18238 0.52878 1.0 -20.90142 64.0 118.965 -51.25654 46.11142 851.91961
# wins vs hold 0 median paired net delta -59.365
# gross wins 20 gross delta 71.584
# wins vs rv 0 median paired net delta -146.315
# joint 0
# 2023 2025 536 55 probability BS MCB
# vix 0.094264 0.002674
# rv 0.093155 0.004581
# term 0.093992 0.003568
# credit 0.094212 0.002631
# breadth 0.094442 0.002654
# Friday intervals and losses 8 4
# end CAGR DD Sharpe lossYears worstYear orders fees worstDayUSD lossDayPct dailyTargetGross
# hold 886.675 21.35412 -18.75524 1.34285 0.0 17.40302 2.0 4.39 -40.61063 42.61751 892.62896
# vix 806.65 17.53051 -19.13422 1.20579 0.0 11.03582 16.0 30.275 -38.59041 42.88598 843.48138
# rv 895.4 21.75761 -18.8517 1.38524 0.0 15.90368 6.0 11.715 -41.0099 42.75175 911.93022
# term 816.65 18.02058 -17.49628 1.23839 0.0 12.41233 16.0 30.355 -39.37206 42.75175 853.26264
# credit 806.65 17.53051 -19.13422 1.20579 0.0 11.03582 16.0 30.275 -38.59041 42.88598 843.48138
# breadth 816.37 18.00691 -19.13422 1.22758 0.0 12.37379 14.0 26.595 -38.59041 42.75175 849.09693
# fri 857.435 19.97916 -19.47239 1.26855 0.0 15.75561 18.0 33.395 -39.2739 43.02085 905.70225
# wins vs hold 0 median paired net delta -29.24
# gross wins 20 gross delta 13.073
# wins vs rv 0 median paired net delta -37.97
# joint 0
# 2026 2026 186 32 probability BS MCB
# vix 0.134629 0.022702
# rv 0.146319 0.007144
# term 0.130985 0.026119
# credit 0.134165 0.023842
# breadth 0.134912 0.019507
# Friday intervals and losses 3 2
# end CAGR DD Sharpe lossYears worstYear orders fees worstDayUSD lossDayPct dailyTargetGross
# hold 509.6 2.12738 -11.45953 0.21108 0.0 1.92 2.0 4.01 -24.5255 50.66084 513.66457
# vix 508.84 1.95972 -11.45953 0.20482 0.0 1.768 6.0 11.04 -24.48894 50.66084 520.13045
# rv 512.265 2.71683 -11.45953 0.24823 0.0 2.453 4.0 7.55 -24.65308 50.66084 519.78133
# term 503.715 0.83094 -11.1188 0.12779 0.0 0.743 10.0 18.13 -18.68614 51.54197 521.91172
# credit 508.84 1.95972 -11.45953 0.20482 0.0 1.768 6.0 11.04 -24.48894 50.66084 520.13045
# breadth 508.84 1.95972 -11.45953 0.20482 0.0 1.768 6.0 11.04 -24.48894 50.66084 520.13045
# fri 501.86 0.41567 -11.45953 0.10506 0.0 0.372 8.0 14.61 -24.15395 51.54197 516.0071
# wins vs hold 0 median paired net delta -7.74
# gross wins 20 gross delta 2.343
# wins vs rv 0 median paired net delta -10.4
# joint 0
# primary False
# rv drop 2021-12-21 2022-01-19 retained 545 VIX BS MCB then model 0.1218354 0.0051535 0.1162683 0.0047517
# term drop 2020-01-28 2020-02-25 retained 545 VIX BS MCB then model 0.1191557 0.0048497 0.1206227 0.0048948
# credit drop 2021-02-16 2021-03-15 retained 544 VIX BS MCB then model 0.1442612 0.0045691 0.144586 0.0047902
# breadth drop 2020-05-06 2020-06-03 retained 544 VIX BS MCB then model 0.1424846 0.0035535 0.143875 0.0043826
# 2019 first path 2020-03-13 2020-03-16 SPY % -10.9423 flips 0 of 31
# 2019 ['2020-03-13'] gross net median gaps 22.27666 -100.87 wins 20 0
# rv drop 2023-08-16 2023-09-13 retained 516 VIX BS MCB then model 0.0820999 0.0032311 0.0821257 0.0061967
# term drop 2024-07-02 2024-07-30 retained 516 VIX BS MCB then model 0.07616 0.0040492 0.0765066 0.0047634
# credit drop 2025-01-31 2025-02-28 retained 516 VIX BS MCB then model 0.0719337 0.0056519 0.0719122 0.0056268
# breadth drop 2023-08-22 2023-09-19 retained 516 VIX BS MCB then model 0.0821833 0.0032956 0.0826295 0.0034287
# 2023 first path 2023-02-17 2023-02-21 SPY % -2.0061 flips 0 of 8
# 2023 ['2023-02-17'] gross net median gaps 3.89665 -32.125 wins 20 0
# rv drop 2026-05-13 2026-06-10 retained 166 VIX BS MCB then model 0.1482215 0.0297559 0.1621632 0.0110587
# term drop 2026-02-19 2026-03-18 retained 166 VIX BS MCB then model 0.0922617 0.0052979 0.0899423 0.0060299
# credit drop 2026-10-08 2026-11-04 retained 166 VIX BS MCB then model 0.0802766 0.0254595 0.0800848 0.0256869
# breadth drop 2026-09-28 2026-10-23 retained 166 VIX BS MCB then model 0.1091329 0.0269186 0.1097698 0.0234199
# 2026 first path 2026-07-10 2026-07-13 SPY % -0.7656 flips 0 of 3
# 2026 ['2026-07-10'] gross net median gaps 0.35962 -6.385 wins 20 0
# 86 primary True
