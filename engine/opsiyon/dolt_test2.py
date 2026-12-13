"""İkinci tur veri çekimi (yalnız GitHub Actions'ta; bulut dolthub'ı engelliyor).
A) Bilanço öncesi straddle ALIMI (Gao-Xing-Zhang): giriş d0'dan 2-4 iş günü önce ilk zincir günü, çıkış d0 (olaydan önceki son kapanış).
   Çıktı veri/bilanco_once.csv.gz
B) Put eğimi: her ayın ilk zincir gününde hisse başına ~25 delta put IV, ATM call IV ve ATM put IV (vade 20-60 gün).
   Çıktı veri/egim.csv.gz
Kaldığı yerden devam eder."""
import os, sys, time, requests, numpy as np, pandas as pd
from concurrent.futures import ThreadPoolExecutor
from pandas.tseries.holiday import USFederalHolidayCalendar
from pandas.tseries.offsets import CustomBusinessDay
HERE=os.path.dirname(os.path.abspath(__file__)); V=os.path.join(HERE,'veri'); sys.path.insert(0,HERE)
from dolt_cek import EVREN
API='https://www.dolthub.com/api/v1alpha1/post-no-preference/options/master'
BD=CustomBusinessDay(calendar=USFederalHolidayCalendar())
def q(sql):
    for i in range(3):
        try:
            r=requests.get(API,params={'q':sql},timeout=60).json()
            if r.get('query_execution_status')=='Success': return r['rows']
        except Exception: pass
        time.sleep(2*(i+1))
    return None
def num(z,cols):
    for c in cols: z[c]=pd.to_numeric(z[c],errors='coerce')
    return z

def olay(e):
    after='after' in str(e.get('when') or '').lower()
    d0=(e.date if after else e.date-BD); d1=(e.date+BD if after else e.date)
    rec=dict(t=e.t,edate=str(e.date.date()),d0=str(d0.date()),ok=0)
    for k in (3,2,4,5):
        g=(d0-k*BD).date()
        ex=q(f"SELECT DISTINCT expiration FROM option_chain WHERE date='{g}' AND act_symbol='{e.t}'")
        ex=sorted(r['expiration'] for r in (ex or []) if r['expiration']>=str(d1.date()))
        if ex: break
    else: return rec
    ex=ex[0]
    r0=q(f"SELECT strike,call_put,bid,ask,delta,vol FROM option_chain WHERE date='{g}' AND act_symbol='{e.t}' AND expiration='{ex}'")
    if not r0: return rec
    z0=num(pd.DataFrame(r0),['strike','bid','ask','delta','vol'])
    ca=z0[z0.call_put=='Call'].dropna(subset=['delta'])
    if ca.empty: return rec
    K=ca.loc[(ca.delta-0.5).abs().idxmin(),'strike']
    r1=q(f"SELECT call_put,bid,ask,vol FROM option_chain WHERE date='{d0.date()}' AND act_symbol='{e.t}' AND expiration='{ex}' AND strike={K:.2f}")
    if not r1: return rec
    z1=num(pd.DataFrame(r1),['bid','ask','vol'])
    a=z0[(z0.strike==K)&(z0.call_put=='Call')]; b=z0[(z0.strike==K)&(z0.call_put=='Put')]
    c=z1[z1.call_put=='Call']; d=z1[z1.call_put=='Put']
    if len(a) and len(b) and len(c) and len(d):
        rec.update(ok=1,giris=str(g),exp=ex,K=K,c0b=a.bid.iloc[0],c0a=a.ask.iloc[0],p0b=b.bid.iloc[0],p0a=b.ask.iloc[0],
                   c1b=c.bid.iloc[0],c1a=c.ask.iloc[0],p1b=d.bid.iloc[0],p1a=d.ask.iloc[0],iv0=a.vol.iloc[0],iv1=c.vol.iloc[0])
    return rec

def A(sure):
    t0=time.time(); p=os.path.join(V,'bilanco_once.csv.gz')
    E=pd.read_csv(os.path.join(V,'earnings.csv.gz'),parse_dates=['date']).dropna(subset=['date'])
    E=E[(E.date<pd.Timestamp.today()-pd.Timedelta(days=3))&(E.date>='2019-03-01')]
    eski=pd.read_csv(p) if os.path.exists(p) else pd.DataFrame()
    bitti=set(zip(eski.t,eski.edate)) if len(eski) else set()
    is_=[e for _,e in E.sort_values('date',ascending=False).iterrows() if (e.t,str(e.date.date())) not in bitti]
    print('A kalan',len(is_),flush=True); out=[]
    with ThreadPoolExecutor(12) as ex:
        for i in range(0,len(is_),60):
            if time.time()-t0>sure: print('A süre doldu'); break
            out+=list(ex.map(olay,is_[i:i+60])); print('A',len(out),flush=True)
    df=pd.concat([eski,pd.DataFrame(out)]); df.to_csv(p,index=False); print('A toplam',len(df),'tamam',int(df.ok.sum()))

def ay_gunu(y,m):
    """Ayın ilk zincir günü: gün gün nokta sorgusu (tarih aralığı taraması çok yavaş)."""
    for k in range(0,12):
        g=pd.Timestamp(y,m,1)+pd.Timedelta(days=k)
        if g.weekday()>=5: continue
        r=q(f"SELECT expiration FROM option_chain WHERE date='{g.date()}' AND act_symbol='SPY' LIMIT 1")
        if r: return str(g.date())
    return None
def egim_gun(args):
    """Tek hisse-gün: dar sorgular (tarih+hisse ile vade listesi, sonra o vade). Toplu IN sorgusu API'de zaman aşımına düşüyordu."""
    d,t=args
    ex=q(f"SELECT DISTINCT expiration FROM option_chain WHERE date='{d}' AND act_symbol='{t}'")
    lo=str((pd.Timestamp(d)+pd.Timedelta(days=20)).date()); hi=str((pd.Timestamp(d)+pd.Timedelta(days=60)).date())
    ex=sorted(r['expiration'] for r in (ex or []) if lo<=r['expiration']<=hi)
    if not ex: return []
    ex=sorted(ex,key=lambda e: abs((pd.Timestamp(e)-pd.Timestamp(d)).days-30))
    r=q(f"SELECT strike,call_put,vol,delta,bid,ask FROM option_chain WHERE date='{d}' AND act_symbol='{t}' AND expiration='{ex[0]}'")
    if not r: return []
    g=num(pd.DataFrame(r),['strike','vol','delta','bid','ask']).dropna(subset=['strike','vol','delta'])
    P=g[g.call_put=='Put']; C=g[g.call_put=='Call']
    if P.empty or C.empty: return []
    p25=P.loc[(P.delta+0.25).abs().idxmin()]; patm=P.loc[(P.delta+0.5).abs().idxmin()]; catm=C.loc[(C.delta-0.5).abs().idxmin()]
    K=catm.strike; pk=P[P.strike==K]
    pb,pa=(float(pk.bid.iloc[0]),float(pk.ask.iloc[0])) if len(pk) else (np.nan,np.nan)
    return [(d,t,ex[0],p25.vol,p25.delta,catm.vol,patm.vol,K,catm.bid,catm.ask,pb,pa)]
def B(sure):
    t0=time.time(); p=os.path.join(V,'egim2.csv.gz')
    eski=pd.read_csv(p) if os.path.exists(p) else pd.DataFrame(columns=['date','t','exp','p25','p25d','catm','patm','K','cb','ca','pb','pa'])
    bitti=set(eski.date.unique()); out=[]
    gunler=[]
    for y in range(2019,2027):
        for m in range(1,13):
            if pd.Timestamp(y,m,1)>pd.Timestamp.today(): break
            if any(str(x).startswith(f'{y}-{m:02d}') for x in bitti): continue
            gunler.append((y,m))
    print('B kalan ay',len(gunler),flush=True)
    with ThreadPoolExecutor(12) as ex:
        dates=[d for d in ex.map(lambda a: ay_gunu(*a),gunler) if d]
        print('B gün',len(dates),flush=True)
        for d in dates:
            if time.time()-t0>sure: print('B süre doldu'); break
            for res in ex.map(egim_gun,[(d,t) for t in EVREN]): out+=res
            print('B',d,len(out),flush=True)
            pd.concat([eski,pd.DataFrame(out,columns=eski.columns)]).to_csv(p,index=False)
    df=pd.concat([eski,pd.DataFrame(out,columns=eski.columns)]); df.to_csv(p,index=False); print('B toplam',len(df))

if __name__=='__main__':
    B(int(os.environ.get('B_DK','60'))*60); A(int(os.environ.get('A_DK','150'))*60)
