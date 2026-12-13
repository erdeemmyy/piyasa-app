"""Bilanço öncesi/sonrası gerçek opsiyon fiyatları (DoltHub option_chain). Yalnız GitHub Actions'ta çalışır.
Her bilanço için: tepki gününden önceki gün (d0) ve tepki günü (d1), en yakın vadedeki ATM call+put alış/satış fiyatı.
Çıktı: veri/bilanco_zincir.csv.gz (kaldığı yerden devam eder)."""
import os, sys, time, requests, pandas as pd
from pandas.tseries.holiday import USFederalHolidayCalendar
from pandas.tseries.offsets import CustomBusinessDay
HERE=os.path.dirname(os.path.abspath(__file__)); V=os.path.join(HERE,'veri')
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
def zincir(d,t): return q(f"SELECT expiration,strike,call_put,bid,ask,delta FROM option_chain WHERE date='{d}' AND act_symbol='{t}'")
def main(sure=38*60):
    t0=time.time(); p=os.path.join(V,'bilanco_zincir.csv.gz')
    E=pd.read_csv(os.path.join(V,'earnings.csv.gz'),parse_dates=['date']).dropna(subset=['date'])
    E=E[E.date<pd.Timestamp.today()-pd.Timedelta(days=3)]
    eski=pd.read_csv(p) if os.path.exists(p) else pd.DataFrame()
    bitti=set(zip(eski.t,eski.edate)) if len(eski) else set(); out=[]
    for _,e in E.sort_values('date',ascending=False).iterrows():
        k=(e.t,str(e.date.date()))
        if k in bitti: continue
        if time.time()-t0>sure: print('süre doldu'); break
        after='after' in str(e.get('when') or '').lower()
        d0=e.date if after else e.date-BD; d1=e.date+BD if after else e.date
        r0=zincir(d0.date(),e.t)
        rec=dict(t=e.t,edate=k[1],d0=str(d0.date()),d1=str(d1.date()),ok=0)
        if r0:
            z0=pd.DataFrame(r0); 
            for c in ('strike','bid','ask','delta'): z0[c]=pd.to_numeric(z0[c],errors='coerce')
            z0=z0[z0.expiration>=str(d1.date())]
            if len(z0):
                ex=z0.expiration.min(); z0=z0[z0.expiration==ex]
                ca=z0[z0.call_put=='Call']; 
                if len(ca):
                    K=ca.loc[(ca.delta-0.5).abs().idxmin(),'strike']
                    r1=zincir(d1.date(),e.t)
                    if r1:
                        z1=pd.DataFrame(r1)
                        for c in ('strike','bid','ask'): z1[c]=pd.to_numeric(z1[c],errors='coerce')
                        g=lambda z,cp: z[(z.expiration==ex)&(z.strike==K)&(z.call_put==cp)]
                        a,b,c_,d_=g(z0,'Call'),g(z0,'Put'),g(z1,'Call'),g(z1,'Put')
                        if len(a) and len(b) and len(c_) and len(d_):
                            rec.update(ok=1,exp=ex,K=K,c0b=a.bid.iloc[0],c0a=a.ask.iloc[0],p0b=b.bid.iloc[0],p0a=b.ask.iloc[0],
                                       c1b=c_.bid.iloc[0],c1a=c_.ask.iloc[0],p1b=d_.bid.iloc[0],p1a=d_.ask.iloc[0])
        out.append(rec)
        if len(out)%50==0: print(len(out),flush=True)
    df=pd.concat([eski,pd.DataFrame(out)]); df.to_csv(p,index=False)
    print('toplam',len(df),'tamam',int(df.ok.sum()))
if __name__=='__main__': main()
