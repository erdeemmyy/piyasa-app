# "Riskli ucuz uzun vade" call sınaması (erdem 13 Ara): ~6/12 ay vadeli, %15-30 OTM call; trend + bilanço geçmişi filtreleri.
# Fiyat: Black-Scholes, DoltHub ATM IV (2019-26), maliyet primin %10'u (OTM aralığı geniş). Çıkış: vadeye tut / +%200'de yarısını sat / +%300'de tamamı.
# Girdi: /tmp/opsdata/close.pkl, eps.pkl (Yahoo get_earnings_dates), veri/iv.csv.gz
import os,sys,json,numpy as np,pandas as pd
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sina4 import call
V=os.path.join(os.path.dirname(os.path.abspath(__file__)),'veri');MAL=0.10
ETF={'SPY','QQQ','IWM','GLD','SLV','TLT','XLE','XLF','EEM'}
C=pd.read_pickle('/tmp/opsdata/close.pkl');C.index=pd.to_datetime(C.index).tz_localize(None)
C=C[[c for c in C if c not in ETF]]
IV=pd.read_csv(os.path.join(V,'iv.csv.gz'),parse_dates=['date']).pivot_table(index='date',columns='t',values='iv').reindex(index=C.index,columns=C.columns).ffill(limit=5)
E=pd.read_pickle('/tmp/opsdata/eps.pkl').dropna(subset=['Reported EPS']);E['d']=pd.to_datetime(E['Earnings Date'],utc=True).dt.tz_localize(None).dt.normalize()
S50,S200=C.rolling(50).mean(),C.rolling(200).mean();M126=C/C.shift(126)-1
def beat(t,d,n=4):
    x=E[(E.t==t)&(E.d<d)].sort_values('d').tail(n)
    return len(x)==n and (x['Surprise(%)']>0).all()
def yol(S,sig,K,G):
    T=np.array([(G-i)/252 for i in range(G+1)]);P=call(S,K,T,sig);P[-1]=max(S[-1]-K,0);p0=P[0]*(1+MAL/2)  # alışta yarım maliyet
    o={}
    o['tut']=(P[-1]*(1-MAL/2)/p0-1)*100 if P[-1]>0 else -100.0
    # +%200'de yarısı, kalan vadeye
    adet,nak=1.0,0.0
    for i in range(1,G+1):
        if adet==1 and P[i]/p0-1>=2: nak+=0.5*P[i]*(1-MAL/2);adet=0.5
    nak+=adet*P[-1]*(1-MAL/2);o['yarim_3x']=(nak/p0-1)*100
    nak=None
    for i in range(1,G+1):
        if P[i]/p0-1>=3: nak=P[i]*(1-MAL/2);break
    o['hepsi_4x']=((nak if nak is not None else P[-1]*(1-MAL/2))/p0-1)*100
    return o,P[0]/S[0]
ay=C.resample('MS').first().index
R=[]
for G,mon in ((126,0.20),(126,0.30),(252,0.20),(252,0.30)):
    for d in ay:
        i=C.index.searchsorted(d)
        if i<200 or i+G>=len(C):continue
        for t in C:
            S=C[t].iloc[i:i+G+1].values;sg=IV[t].iloc[i:i+G+1].values
            if not np.isfinite(S).all() or not np.isfinite(sg).all():continue
            K=S[0]*(1+mon);o,pr=yol(S,sg,K,G)
            R.append(dict(G=G,otm=mon,d=C.index[i],t=t,prim=pr*100,iv=sg[0],
              trend=bool(C[t].iloc[i]>S50[t].iloc[i]>S200[t].iloc[i]),mom=bool(M126[t].iloc[i]>0),beat=beat(t,C.index[i]),hisse=(S[-1]/S[0]-1)*100,**o))
R=pd.DataFrame(R);R.to_csv('/tmp/opsdata/ucuz.csv',index=False)
def oz(x,k):
    s=x[k];return dict(n=len(s),ort=round(s.mean(),1),ortanca=round(s.median(),1),karda=round((s>0).mean()*100),buyuk=round((s>=200).mean()*100),hisse=round(x.hisse.mean(),1))
F={'hepsi':lambda x:x.index==x.index,'trend':lambda x:x.trend,'trend+beat':lambda x:x.trend&x.beat,'trend+beat+ucuz':lambda x:x.trend&x.beat&(x.prim<4),'beat':lambda x:x.beat,'yuksek_iv':lambda x:x.iv>x.iv.median()}
out={}
for (G,m),g in R.groupby(['G','otm']):
    for fn,f in F.items():
        x=g[f(g)]
        for k in ('tut','yarim_3x','hepsi_4x'):
            out[f'{G}g %{int(m*100)} OTM | {fn} | {k}']={h:oz(x[(x.d<'2023') if h=='2019-22' else (x.d>='2023')],k) for h in ('2019-22','2023-26')}
json.dump(out,open(os.path.join(V,'sonuc8.json'),'w'),ensure_ascii=False,indent=1)
for k,v in out.items():
    if '| tut' in k or 'trend+beat |' in k: print(k,v['2019-22'],v['2023-26'])
# uygulamada gösterilen grup: ~1 yıl, %20 OTM, son 4 bilanço beklentiyi aştı (yıllara göre de)
x=R[(R.G==252)&(R.otm==0.2)&R.beat]
U=dict(grup='252g %20 OTM, son 4 bilanço beklenti üstü',n=int(len(x)),
  tut={h:oz(x[(x.d<'2023') if h=='2019-22' else (x.d>='2023')],'tut') for h in ('2019-22','2023-26')},
  yarim_3x={h:oz(x[(x.d<'2023') if h=='2019-22' else (x.d>='2023')],'yarim_3x') for h in ('2019-22','2023-26')},
  yil={int(y):dict(n=int(len(g)),ort=round(g.yarim_3x.mean()),karda=round((g.yarim_3x>0).mean()*100),hisse=round(g.hisse.mean())) for y,g in x.groupby(x.d.dt.year)})
out['_uygulama']=U;json.dump(out,open(os.path.join(V,'sonuc8.json'),'w'),ensure_ascii=False,indent=1,default=float);print(U)
