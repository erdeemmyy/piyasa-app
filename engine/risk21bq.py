"""#21 SPY 75 | 1 Jan 2027. Historical reuse.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
OPENBLAS_NUM_THREADS=1 python engine/risk21bq.py yahoo.csv
Peak-to-trough diagnosis inspired by Goldberg & Mahmoud arXiv:1404.7493.
Does excluding recent breaches suppress RV protection during a slide?
Ablate only clear. Require strictly better max DD and net Sharpe0 on
>=15/20 starts in each window. Frozen models, same entries and costs
conventions as #74. No timing decisions based on ex post extrema.
"""
import sys, hashlib
import pandas as pd
import numpy as np
from risk21bp import predict, ledger, stats, forecast, schedule, measure


def draw(nav):
    dd=nav/np.maximum.accumulate(nav)-1
    t=dd.argmin()
    h=nav[:t+1].argmax()
    assert h<t and np.isclose(dd[t],nav[t]/nav[h]-1)
    return h,t


def compare(z,keys,other):
    q=z.dropna(subset=['y'])
    print(z.index[0].date(),z.index[-1].date(),len(q),q.y.sum(),'BS MCB')
    for k,row in zip(keys,measure(q,keys)):
        print(k,*row[:2].round(7))
    print('end CAGR DD Sharpe0 lossYears worstYear orders fees worstDayUSD lossDayPct')
    data={}
    for k in ['hold']+keys+['raw']:
        records=[]
        for j in range(20):
            b=z.iloc[j:]
            flags=np.zeros(len(b),bool) if k=='hold' else (
                b.prv.ge(.2) if k=='raw' else b.clear & b['p'+k].ge(.2)).values
            state,starts=schedule(flags,True)
            nav,n,fees=ledger(b.price.values,state)
            if other and b.index[0].year==2026:
                a=other['Z'].iloc[j:]
                signal=np.zeros(len(a),bool) if k=='hold' else (
                    a.prv.ge(.2) if k=='raw' else a.temiz & a['p'+k].ge(.2)).values
                w=other['kural_agirlik'](signal[:-2])[0]
                v,num,cost=other['defter2'](a.fiyat.values[1:],w)
                np.testing.assert_allclose(nav,v,atol=1e-8,rtol=0)
                assert n==num and fees==float(cost)
            records.append(stats(nav,b.index)+[n,fees,np.diff(nav).min(),100*np.mean(np.diff(nav)<0)])
            if j==0 and b.index[0].year==2026:
                if k=='hold':
                    h,t=draw(nav)
                    print('passive peak trough',b.index[h].date(),b.index[t].date())
                a,dip=draw(nav)
                print('own DD',b.index[a].date(),b.index[dip].date(),
                      'same interval pct',round(100*(nav[t]/nav[h]-1),4),
                      'half returns',state[max(0,h-1):t-1].sum())
                if k in ['raw','rv']:
                    print(k,'signals',list(b.index[starts].strftime('%F')))
                    if k=='raw':
                        for i in starts:
                            print('raw decision, fill, first affected return',
                                  *b.index[i:i+3].strftime('%F'),round(b.prv.iloc[i],5),
                                  'clear',bool(b.clear.iloc[i]))
                        ix=np.arange(max(h-1,0),t-1)
                        print('actionable for passive DD',len(ix),'above threshold',
                              b.prv.iloc[ix].ge(.2).sum(),'blocked',
                              (b.prv.iloc[ix].ge(.2)&~b.clear.iloc[ix]).sum())
                        print('worst SPY move',b.price.pct_change().idxmin().date())
        data[k]=np.array(records)
        print(k,*np.median(records,axis=0).round(5),'negative starts',sum(data[k][:,0]<500))
    delta=data['raw']-data['rv']
    joint=(delta[:,2:4]>0).all(axis=1).sum()
    print('raw wins end DD Sharpe joint',*(delta[:,[0,2,3]]>0).sum(axis=0),joint)
    if z.index[0].year==2026:
        # Post hoc attribution only. Never select a trade using this date.
        rows=[]
        for j in range(20):
            b=z.iloc[j:]
            i=b.index.get_loc('2026-11-05')
            assert b.prv.iloc[i]>=.20 and not b.clear.iloc[i]
            flag=(b.prv.ge(.2)&b.clear).to_numpy(copy=True)
            flag[i]=True
            state,starts=schedule(flag,True)
            assert i in starts and not state[i-1]
            nav,n,fees=ledger(b.price.values,state)
            if other:
                w=other['kural_agirlik'](flag[:-2])[0]
                v,_,_=other['defter2'](b.price.values[1:],w)
                np.testing.assert_allclose(nav,v,atol=1e-8,rtol=0)
            rows.append(stats(nav,b.index))
        print('post hoc Nov5 only',*np.median(rows,axis=0).round(5),
              'end difference',round(np.median(np.array(rows)[:,0]-data['rv'][:,0]),4))
        print('SPY peak to fill pct',round(100*(z.price.loc['2026-11-06']/z.price.iloc[h]-1),5))
    return joint>=15


def run(d):
    other=None
    if len(sys.argv)>2:
        # Optional absolute path to kol/algoritma 0b2a2394 denetim/yil2026_kontrol.py
        import runpy, io, contextlib
        script=sys.argv.pop()
        with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
            other=runpy.run_path(script)
    old,keys=forecast(d)
    z=predict(d,2026)
    assert len(z)==238 and z.y.count()==217
    past=compare(old.loc['2019':],keys,other)
    recent=compare(z,keys,other)
    print('pass',bool(past and recent))

if __name__=='__main__':
    with open(sys.argv[1],'rb') as f:
        assert hashlib.sha256(f.read()).hexdigest()=='d4a44131124efe2fd40ca47460f8962af5cbb5bbcbed84e942219204cdf67856'
    run(pd.read_csv(sys.argv[1],index_col=0,parse_dates=True).sort_index().dropna(subset=['SPY']).round(6))


# Günlük 75. #74 RV statik kıyasa karşı 0/20. Claude yil2026_kontrol.py
# çıktısı eşleşti. RAPOR.md düzeldi, betik girişinde eski ifade kaldı.
# #75 tek sağlamlık testi 1 başarısız. 2019–25 ve 2026 kısmi yıl tekrar
# kullanıldı. p>=.20 ise ertesi düzeltilmiş kapanışta 20 seans yarı pay.
# RV filtresi son 20 seansta kendi önceki 20 seans zirvesinden en az %5
# düşen kapanış varsa yeni korumayı engeller. Raw bu koşulu kaldırır.
# 500 USD, 6 ondalık adet, nakit faizsiz, 1.50 USD + 10bp/emir varsayımı.
# Gerçek makas ve veri sürümleri doğrulanamadı. 11 Aralık sonrası yok.
# Yıllık eğitimde ileri taşan etiketler ayıklandı, 21 son tahmin puansız.
# 2026'da 140 yol ve sonradan seçilen 20 tanı yolu Claude defter2 ile aynı.
# 5 Kasım tek başına faydalı, gelecekte seçilebileceğini göstermiyor.
# 2026'da 19/20 filtresiz başlangıç zararda. Örtüşen yollar bağımsız değil.
# Sonraki soru: İlk ihlal günlerinde düşüş devamı ile toparlanma ayrı
# tahmin edilebilir mi? Kasım olayını yeni doğrulama olarak kullanma.
# 2019-01-02 2025-12-31 1760 287 BS MCB
# vix 0.1365644 0.0048952
# rv 0.1375103 0.0079148
# term 0.1371232 0.0051063
# credit 0.136719 0.0048291
# breadth 0.136813 0.0045241
# end CAGR DD Sharpe0 lossYears worstYear orders fees worstDayUSD lossDayPct
# hold 1438.77 16.43515 -33.71727 0.87007 1.0 -18.17537 2.0 4.945 -65.85489 44.29512 negative starts 0
# vix 1347.38 15.33787 -20.89063 0.96819 1.0 -10.9911 42.0 83.205 -64.11336 44.58108 negative starts 0
# rv 1599.54 18.22537 -20.89063 1.07932 1.0 -11.55533 22.0 44.045 -73.2056 44.4095 negative starts 0
# term 1206.325 13.51414 -24.5631 0.85551 1.0 -16.49476 40.0 77.395 -57.91164 44.58108 negative starts 0
# credit 1277.83 14.46021 -23.07359 0.90829 1.0 -15.49851 40.0 78.81 -60.83019 44.58108 negative starts 0
# breadth 1226.98 13.79218 -20.89977 0.88249 1.0 -13.78959 42.0 80.885 -57.8219 44.63827 negative starts 0
# raw 1058.245 11.38692 -20.90263 0.89561 1.0 -13.96117 27.0 50.805 -29.00573 44.66075 negative starts 0
# raw wins end DD Sharpe joint 0 0 0 0
# 2026-01-02 2026-12-11 217 37.0 BS MCB
# vix 0.1354468 0.0118289
# rv 0.1435013 0.0158836
# term 0.1318173 0.0145342
# credit 0.1348751 0.0142171
# breadth 0.1363063 0.0107158
# end CAGR DD Sharpe0 lossYears worstYear orders fees worstDayUSD lossDayPct
# passive peak trough 2026-10-06 2026-11-20
# own DD 2026-10-06 2026-11-20 same interval pct -11.4595 half returns 0
# hold 509.6 2.12738 -11.45953 0.21108 0.0 1.92 2.0 4.01 -24.5255 50.66084 negative starts 0
# own DD 2026-10-06 2026-11-20 same interval pct -11.4595 half returns 0
# vix 508.84 1.95972 -11.45953 0.20482 0.0 1.768 6.0 11.04 -24.48894 50.66084 negative starts 0
# own DD 2026-10-06 2026-11-20 same interval pct -11.4595 half returns 0
# rv signals ['2026-06-29']
# rv 512.265 2.71683 -11.45953 0.24823 0.0 2.453 4.0 7.55 -24.65308 50.66084 negative starts 0
# own DD 2026-06-02 2026-11-20 same interval pct -10.4605 half returns 20
# term 503.715 0.83094 -11.1188 0.12779 0.0 0.743 10.0 18.13 -18.68614 51.54197 negative starts 0
# own DD 2026-10-06 2026-11-20 same interval pct -11.4595 half returns 0
# credit 508.84 1.95972 -11.45953 0.20482 0.0 1.768 6.0 11.04 -24.48894 50.66084 negative starts 0
# own DD 2026-10-06 2026-11-20 same interval pct -11.4595 half returns 0
# breadth 508.84 1.95972 -11.45953 0.20482 0.0 1.768 6.0 11.04 -24.48894 50.66084 negative starts 0
# own DD 2026-01-27 2026-03-30 same interval pct -8.8551 half returns 10
# raw signals ['2026-03-31', '2026-06-29', '2026-11-05', '2026-12-04']
# raw decision, fill, first affected return 2026-03-31 2026-04-01 2026-04-02 0.20885 clear False
# raw decision, fill, first affected return 2026-06-29 2026-06-30 2026-07-01 0.20194 clear True
# raw decision, fill, first affected return 2026-11-05 2026-11-06 2026-11-09 0.22253 clear False
# raw decision, fill, first affected return 2026-12-04 2026-12-07 2026-12-08 0.29502 clear False
# actionable for passive DD 33 above threshold 10 blocked 10
# worst SPY move 2026-11-05
# raw 494.82 -1.15987 -8.88496 -0.02179 1.0 -1.036 7.0 12.48 -23.38905 51.10141 negative starts 19
# raw wins end DD Sharpe joint 0 20 0 0
# post hoc Nov5 only 513.855 3.07541 -9.54571 0.28441 0.0 2.771 end difference 1.595
# SPY peak to fill pct -5.62195
# pass False
