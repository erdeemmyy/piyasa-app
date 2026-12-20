"""ABD kademeli pozisyon deneyi. Canlı işlem üretmez.
python engine/kademe_deney.py [stockdata.csv]
Hisse örneği https://github.com/plotly/datasets/blob/master/stockdata.csv
"""
from pathlib import Path
import sys
import pandas as pd
import numpy as np
import buyume_trend as bt
import dt_poz

def target(c):
    # 20 günlük uçtan uzaklaşma, oynaklığa göre ölçeklenir.
    vol = c.pct_change().rolling(20).std().shift(1).clip(lower=.005)
    high, low = c.rolling(20).max(), c.rolling(20).min()
    ma5, ma20, ma50 = [c.rolling(n).mean() for n in (5,20,50)]
    peak = ((high/c-1 >= 1.5*vol) & (c < ma5))
    bottom = ((c/low-1 >= 1.5*vol) & (c > ma5))
    w = 1.
    out = []
    for p,b,x,m,l in zip(peak, bottom, c, ma20, ma50):
        if p:
            w = min(w, .75-.25*int(x<m)-.25*int(x<l))
        elif b:
            w = max(w, .5+.25*int(x>m)+.25*int(x>l))
        out.append(w)
    return pd.Series(out,index=c.index)

def steps(goal):
    w, last = 1., -100
    out=[]
    for i,x in enumerate(goal):
        if i-last >= 5 and x != w:
            w += np.sign(x-w)*min(.25,abs(x-w))
            last=i
        out.append(w)
    return pd.Series(out,index=goal.index)

def report(c,w,start):
    # Kapanış sinyali ertesi kapanışta uygulanır. Nakit getirisi sıfır.
    w=pd.Series(w,index=c.index)
    r=(w.shift(2)*c.pct_change()-.001*w.diff().abs().shift(1)).loc[start:].dropna()
    eq=(1+r).cumprod()
    print(c.name,start,round(100*(eq.iloc[-1]**(365.25/(r.index[-1]-r.index[0]).days)-1),2),
          round(100*((eq/eq.cummax().clip(lower=1)).min()-1),2))

def forecast(c):
    # 20 seans içinde önce hangi %5 eşiğine ulaşıldı? Ulaşılmadıysa nötr.
    label=pd.Series(0,index=c.index)
    for lag in range(20,0,-1):
        move=c.shift(-lag)/c-1
        label[move>=.05]=1
        label[move<=-.05]=-1
    group=target(c)
    # Benzerlik sınıfına sadece sonuçları artık bilinen günleri ekle.
    def rate(key, outcome):
        eligible=(group==key).shift(20,fill_value=False)
        hits=((group==key)&(label==outcome)).shift(20,fill_value=False)
        return (hits.cumsum()/eligible.cumsum().clip(lower=1)).where(eligible.cumsum()>=60)
    out=pd.DataFrame(index=c.index)
    for col,side in [('up',1),('down',-1)]:
        out[col]=np.nan
        for key in group.unique():
            out.loc[group==key,col]=rate(key,side)
    return out, label

def audit(c,start):
    probs,actual=forecast(c)
    # Olasılıkların Brier hatasını geçmiş sıklıkla kıyasla. Düşük daha iyi.
    baseline=pd.DataFrame({k:(actual==v).expanding().mean().shift(20)
                           for k,v in [('up',1),('down',-1)]})
    idx=probs.iloc[:-20].loc[start:].dropna().index
    y=pd.DataFrame({'up':actual==1,'down':actual==-1}).astype(float)
    print(c.name,'Brier',len(idx),[round(((q.loc[idx]-y.loc[idx])**2).mean().mean(),5)
                            for q in (baseline,probs)])
    # Olasılık farkı 10 puanı geçtiğinde %50 hedefin iki yanına geç.
    edge=probs.up-probs.down
    return pd.Series(np.select([edge>.10,edge<-.10],[1.,.25],default=.50),index=c.index)



if __name__=='__main__':
    data=Path(__file__).parent/'piyasa_yonu'/'data'
    def read(path):
        return pd.read_csv(path,index_col=0,parse_dates=True)
    c=read(data/'yahoo.csv').SPY.dropna().loc[:'2026-12-11']
    u=read(data/'fred.csv').UNRATE.dropna()
    t,d,*_=bt.sinyaller(c,u)
    p=dt_poz.PAR['piyasa']
    old=dt_poz.politika(c.values,t.values,d.values,p['a'],p['b'],p['c'],p['K'])
    # Aynı piyasa sinyallerini koruyup yalnız işlem hızını değiştir.
    slow=steps(pd.Series(old,index=c.index))
    print('Yıllık bileşik getiri ve en büyük düşüş (%). Al-tut / mevcut / kademeli / mevcut sinyal kademeli')
    for start in ['2001','2014','2020']:
        for w in [1.,old,steps(target(c)),slow]:
            report(c,w,start)
    risk=audit(c,'2001')
    print('Olasılık kuralı')
    report(c,steps(risk),'2001')
    if len(sys.argv)>1:
        prices=pd.read_csv(sys.argv[1],parse_dates=['Date']).set_index('Date').sort_index()
        market=target(prices.GSPC)
        cap=pd.Series(old,index=c.index).reindex(prices.index,method='ffill')
        print('Al-tut / sadece hisse / piyasa ve hisse / mevcut piyasa ve hisse')
        for name in ['MSFT','IBM','SBUX','AAPL']:
            x=prices[name]
            signal=audit(x,"2008")
            report(x,steps(np.minimum(signal,risk.reindex(x.index,method='ffill'))),'2008')
            own=target(x)
            for w in [1.,steps(own),steps(np.minimum(market,own)),steps(np.minimum(cap,own))]:
                report(x,w,'2008')
