"""Opsiyon kolu prototipi (kol/opsiyon). Motora bağlı değil, run_all.sh çağırmaz.
Her hisse için Yahoo opsiyon zincirinden: ~30 günlük ATM örtük oynaklık (IV), beklenen hareket,
20 günlük gerçekleşen oynaklık (HV), IV/HV, put/call hacim ve açık pozisyon oranı, put eğimi (skew),
olağandışı hacim (hacim > açık pozisyon) sayısı. Çıktı: opsiyon.json
Kullanım: python engine/opsiyon/tara.py [AAPL NVDA ...]"""
import sys, json, math, time, datetime as dt
import numpy as np, yfinance as yf

VARS=['SPY','QQQ','AAPL','MSFT','NVDA','AMZN','GOOGL','META','TSLA','AMD','AVGO','NFLX','JPM','XOM','PLTR','COIN','SMCI','MU','INTC','BA']

def atm_iv(ch,S):
    ivs=[]
    for d in (ch.calls,ch.puts):
        d=d[(d.bid>0)&(d.ask>0)&(d.impliedVolatility>0.01)]
        if d.empty: return None
        i=(d.strike-S).abs().idxmin(); ivs.append(float(d.loc[i,'impliedVolatility']))
    return sum(ivs)/2

def mid(d,S):
    d=d[(d.bid>0)&(d.ask>0)]
    if d.empty: return None
    i=(d.strike-S).abs().idxmin(); r=d.loc[i]; return float((r.bid+r.ask)/2)

def tara(t):
    tk=yf.Ticker(t); h=tk.history(period='3mo',auto_adjust=True)
    S=float(h.Close.iloc[-1]); r=np.log(h.Close).diff().dropna()
    hv20=float(r.tail(20).std()*math.sqrt(252))
    today=dt.date.today(); exps=[(e,(dt.date.fromisoformat(e)-today).days) for e in tk.options]
    exps=[x for x in exps if x[1]>=5]
    near=min(exps,key=lambda x:abs(x[1]-30))      # ~30 gün
    ch=tk.option_chain(near[0]); iv=atm_iv(ch,S)
    c,p=mid(ch.calls,S),mid(ch.puts,S)
    straddle=(c+p)/S if c and p else None          # vadeye kadar piyasanın beklediği hareket
    # tüm yakın vadeler (<=60 gün) toplam hacim/AP
    cv=pv=co=po=0; olagan=[]
    for e,g in exps:
        if g>60: break
        z=tk.option_chain(e)
        for d,k in ((z.calls,'C'),(z.puts,'P')):
            v=d.volume.fillna(0); o=d.openInterest.fillna(0)
            if k=='C': cv+=v.sum(); co+=o.sum()
            else: pv+=v.sum(); po+=o.sum()
            m=(v>=500)&(v>2*o)
            for _,x in d[m].iterrows(): olagan.append(dict(v=e,k=k,s=float(x.strike),hacim=int(x.volume),ap=int(0 if x.openInterest!=x.openInterest else x.openInterest)))
    # skew: %10 OTM put IV - ATM IV
    pu=ch.puts[(ch.puts.bid>0)&(ch.puts.impliedVolatility>0.01)]
    skew=None
    if not pu.empty and iv:
        i=(pu.strike-0.9*S).abs().idxmin(); skew=float(pu.loc[i,'impliedVolatility'])-iv
    rd=lambda x,n=3: None if x is None else round(float(x),n)
    return dict(t=t,fiyat=rd(S,2),vade=near[0],gun=near[1],iv=rd(iv),hv20=rd(hv20),iv_hv=rd(iv/hv20 if iv else None,2),
                beklenen=rd(straddle),pc_hacim=rd(pv/cv if cv else None,2),pc_ap=rd(po/co if co else None,2),
                skew=rd(skew),olagan=sorted(olagan,key=lambda x:-x['hacim'])[:5])

if __name__=='__main__':
    L=sys.argv[1:] or VARS; out={}; t0=time.time(); hata={}
    for t in L:
        try: out[t]=tara(t)
        except Exception as e: hata[t]=repr(e)[:120]
    json.dump(dict(tarih=dt.datetime.now(dt.timezone.utc).isoformat(timespec='minutes'),hisseler=out,hata=hata),open('opsiyon.json','w'),ensure_ascii=False)
    print(f'{len(out)} hisse, {len(hata)} hata, {time.time()-t0:.0f} sn'); print(hata)
