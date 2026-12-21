"""21 Aralık 2026 | Keşif, canlı kural değil. python engine/exposure500.py
Önceki 030db2c: işlem günü değişince koruma kayboldu.
Soru: aynı piyasa payında trend daha yüksek net bileşik getiri ve
daha düşük azami düşüş sağlıyor mu? İki kontrolü de geçmesi gerekir.
Fikir: AQR, Market Timing: Sin a Little (ortalama maruziyeti kıyasla).
"""
from pathlib import Path
import numpy as np
import pandas as pd
from timing500 import signals, simulate

DATA = Path("engine/piyasa_yonu/data")
YEARS = range(2010, 2026)

def read(name, col):
    v = pd.read_csv(DATA/name,index_col=0,parse_dates=True)[col].dropna().sort_index()
    assert v.index.is_unique
    return v

def account(p, w, fixed=1.5, spread=.001):
    # Weight is observed after this close for the following close-to-close return.
    cash, qty, old = 500., 0., None
    curve, exposures = [cash], []
    for dt, price in p.items():
        aim = w.loc[dt] if isinstance(w,pd.Series) else w
        assert price>0 and 0<=aim<=1
        if aim != old:
            delta = aim*(cash+qty*price-fixed)-qty*price
            trade = delta/(1+np.sign(delta)*spread*aim)
            if abs(trade)>fixed:
                cash -= trade+abs(trade)*spread+fixed
                qty += trade/price
            old = aim
        assert min(cash,qty)>-1e-7
        curve.append(cash+qty*price)
        exposures.append(qty*price/curve[-1])
    if qty>1e-8:
        curve[-1]-=fixed+spread*qty*price
    nav=np.array(curve)
    return nav[-1], (nav/np.maximum.accumulate(nav)-1).min(), np.mean(exposures[:-1])

def retrospective(prices, goal):
    # Diagnostic only. One common initial weight across years, without rebalancing.
    ratios=np.concatenate([p.values[:-1]/p.iloc[0] for p in prices])
    lo,hi=0.,1.
    for _ in range(50):
        mid=(lo+hi)/2
        actual=(mid*ratios/(1-mid+mid*ratios)).mean()
        if actual<goal:
            lo=mid
        else:
            hi=mid
    return mid

def prior(w, year):
    return float(w.loc[str(year-10):str(year-1)].mean())

def main():
    s=read("yahoo.csv","SPY")
    u=read("fred.csv","UNRATE")
    weights=signals(s,u)
    prices=[s.loc[str(y)] for y in YEARS]
    lengths=np.array([len(p)-1 for p in prices])
    records=[]
    def test(name,targets):
        a=np.array([account(p,v) for p,v in zip(prices,targets)])
        end,dd,x=a.T
        r=end/500-1
        records.append([name,np.average(x,weights=lengths)*100,np.median(end),
            end.min(),int((r<0).sum()),100*dd.min(),
            np.expm1(np.log1p(r).mean())*100,r.mean()/r.std(ddof=1)])
        return a
    test("SPY",[1.]*16)
    for name in ("trend","macro"):
        w=weights[name]
        active=test(name,[w]*16)
        for p,row in zip(prices,active):
            np.testing.assert_allclose(row[:2],simulate(p,w,1)[:2],atol=1e-8)
        prior_weights=[prior(w,y) for y in YEARS]
        for y,wt in zip(YEARS,prior_weights):
            cut=str(y-1)
            assert abs(prior(signals(s.loc[:cut],u.loc[:cut])[name],y)-wt)<1e-10
        past=test(name+"_prior",prior_weights)
        wt=retrospective(prices,records[-2][1]/100)
        same=test(name+"_matched",[wt]*16)
        assert abs(records[-1][1]-records[-3][1])<1e-8
        print(name,"diagnostic starting weight",wt)
        for control in (past,same):
            diff=active[:,0]-control[:,0]
            print("wins, mean USD difference by half:",sum(diff>0),
                  diff[:8].mean(),diff[8:].mean())
        if name=="trend":
            for j in (0,1,2):
                print("worst",j,[YEARS[np.argmin(a[:,j])] for a in (active,past,same)])
            free=[account(p,w,0,0)[0]-account(p,wt,0,0)[0] for p in prices]
            print("gross and net average edge",np.mean(free),np.mean(active[:,0]-same[:,0]))
    df=pd.DataFrame(records,columns="rule share median worst losses DD geo Sharpe0".split())
    print(df.round(3).to_string(index=False))
    df.to_csv("exposure500.csv",index=False)
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(1,2,figsize=(10,4.3),sharey=True)
    colors=["#5D7187","#146964","#D08A35","#8071AC"]
    for ax,key,title in zip(axes,["geo","DD"],["Net yıllık bileşik getiri","Yıl içinde en büyük düşüş"]):
        vals=df[key].iloc[:4].abs()
        ax.barh(range(4),vals,color=colors,height=.54)
        ax.set_xlim(0,vals.max()*1.28)
        ax.set_title(title,loc="left",weight="bold",fontsize=11)
        for i,v in enumerate(vals):
            ax.text(v+vals.max()*.02,i,('−' if key=='DD' else '')+f'%{v:.2f}'.replace('.',','),va='center')
        ax.set_xticks([])
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0)
    axes[0].set_yticks(range(4),["SPY al-tut","Trend filtresi","Önceki 10 yıl","Eşit pay*"])
    axes[0].invert_yaxis()
    fig.suptitle("500 $ ile 16 ayrı yıl   /   2010–2025",weight='bold',fontsize=15)
    fig.text(.025,.035,"* Eşit pay, gerçekleşen ortalama SPY ağırlığını geriye dönük eşitler. Yalnızca karşılaştırma amaçlıdır.",fontsize=9)
    fig.tight_layout(rect=(0,.08,1,.95))
    fig.savefig('exposure500.png',dpi=150)
if __name__=="__main__":
    main()

