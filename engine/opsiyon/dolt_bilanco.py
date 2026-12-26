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
def olay(e):
    """Tek bilanço: birincil anahtar sırasıyla dar sorgular (tarih, hisse, vade, kullanım fiyatı)."""
    after='after' in str(e.get('when') or '').lower()
    d0=(e.date if after else e.date-BD).date(); d1=(e.date+BD if after else e.date).date()
    rec=dict(t=e.t,edate=str(e.date.date()),d0=str(d0),d1=str(d1),ok=0)
    ex=q(f"SELECT DISTINCT expiration FROM option_chain WHERE date='{d0}' AND act_symbol='{e.t}'")
    ex=sorted(r['expiration'] for r in (ex or []) if r['expiration']>=str(d1))
    if not ex: return rec
    ex=ex[0]
    r0=q(f"SELECT strike,call_put,bid,ask,delta FROM option_chain WHERE date='{d0}' AND act_symbol='{e.t}' AND expiration='{ex}'")
    if not r0: return rec
    z0=pd.DataFrame(r0)
    for c in ('strike','bid','ask','delta'): z0[c]=pd.to_numeric(z0[c],errors='coerce')
    ca=z0[z0.call_put=='Call'].dropna(subset=['delta'])
    if ca.empty: return rec
    K=ca.loc[(ca.delta-0.5).abs().idxmin(),'strike']
    r1=q(f"SELECT call_put,bid,ask FROM option_chain WHERE date='{d1}' AND act_symbol='{e.t}' AND expiration='{ex}' AND strike={K:.2f}")
    if not r1: return rec
    z1=pd.DataFrame(r1)
    for c in ('bid','ask'): z1[c]=pd.to_numeric(z1[c],errors='coerce')
    g=lambda z,cp: z[z.call_put==cp]
    a,b=g(z0[z0.strike==K],'Call'),g(z0[z0.strike==K],'Put'); c_,d_=g(z1,'Call'),g(z1,'Put')
    if len(a) and len(b) and len(c_) and len(d_):
        rec.update(ok=1,exp=ex,K=K,c0b=a.bid.iloc[0],c0a=a.ask.iloc[0],p0b=b.bid.iloc[0],p0a=b.ask.iloc[0],
                   c1b=c_.bid.iloc[0],c1a=c_.ask.iloc[0],p1b=d_.bid.iloc[0],p1a=d_.ask.iloc[0])
    return rec
def main(sure=int(os.environ.get('SURE_DK','40'))*60):
    from concurrent.futures import ThreadPoolExecutor
    t0=time.time(); p=os.path.join(V,'bilanco_zincir.csv.gz')
    E=pd.read_csv(os.path.join(V,'earnings.csv.gz'),parse_dates=['date']).dropna(subset=['date'])
    E=E[(E.date<pd.Timestamp.today()-pd.Timedelta(days=3))&(E.date>='2019-03-01')]
    eski=pd.read_csv(p) if os.path.exists(p) else pd.DataFrame()
    bitti=set(zip(eski.t,eski.edate)) if len(eski) else set()
    is_=[e for _,e in E.sort_values('date',ascending=False).iterrows() if (e.t,str(e.date.date())) not in bitti]
    print('kalan',len(is_),flush=True); out=[]
    with ThreadPoolExecutor(int(os.environ.get('PARALEL','12'))) as ex:
        for i in range(0,len(is_),60):
            if time.time()-t0>sure: print('süre doldu'); break
            out+=list(ex.map(olay,is_[i:i+60])); print(len(out),flush=True)
            if len(out)%300==0: pd.concat([eski,pd.DataFrame(out)]).to_csv(p,index=False)
    df=pd.concat([eski,pd.DataFrame(out)]); df.to_csv(p,index=False)
    print('toplam',len(df),'tamam',int(df.ok.sum()))
if __name__=='__main__': main()
