"""500 USD annual trials. Run from repository root with Python 3 and pandas."""
from pathlib import Path
import pandas as pd

def run(prices, year, timing, fee=1.5):
    cash, qty, peak, dd, orders = 500., 0., 500., 0., 0
    sample = prices.loc[str(year)]
    assert len(sample)>200
    mode = last_weight = None
    for date, p in sample.items():
        if date.month != mode:
            mode = date.month
            history = prices.loc[prices.index < date]
            prev = history.groupby(history.index.to_period("M")).last().tail(10)
            assert len(prev)==10
            weight = 0.5 if timing and prev.iloc[-1]<prev.mean() else 1.
            if weight != last_weight:
                equity = cash + qty*p
                delta = (weight*(equity-fee)-qty*p)/(1+(.001 if weight*(equity-fee)>=qty*p else -.001)*weight)
                if abs(delta)>fee:
                    cash -= delta + abs(delta)*.001 + fee
                    qty += delta/p
                    orders += 1
                last_weight = weight
        if date == sample.index[-1]:
            cash += qty*p*.999-fee
            qty = 0.
            orders += 1
        assert cash>=-1e-7 and qty>=-1e-7
        nav = cash+qty*p
        peak=max(peak,nav)
        dd=min(dd,nav/peak-1)
    return nav,dd,orders

if __name__=="__main__":
    prices=pd.read_csv(Path("engine/piyasa_yonu/data/yahoo.csv"),index_col=0,parse_dates=True).SPY.dropna().sort_index()
    series=[]
    for timing in [False,True]:
        results=pd.DataFrame([run(prices,y,timing) for y in range(2010,2026)],columns=["USD","DD","orders"],index=range(2010,2026))
        series.append(results.USD)
        print(timing,results.USD.median(),results.DD.min(),sum(results.USD<500),results.orders.mean(),results.USD.round(1).tolist())

    import matplotlib.pyplot as plt
    fig,ax=plt.subplots(figsize=(10,5))
    for k,(label,color) in enumerate([('SPY al-tut','#21548B'),('10 aylık trend filtresi','#D36A28')]):
        ax.bar(series[k].index+(k-.5)*.4,series[k]-500,width=.39,color=color,label=label)
    ax.axhline(0,color='#374151',lw=1)
    ax.set_xticks(series[0].index,labels=series[0].index,rotation=45)
    ax.set_ylabel('Yıllık net kazanç / kayıp ($)')
    ax.set_title('Her yıl yeniden 500 $ ile başlandığında',loc='left',size=17,pad=14)
    ax.spines[['top','right','left']].set_visible(False)
    ax.legend(loc='lower left',frameon=False)
    ax.set_axisbelow(True)
    ax.grid(axis='y',alpha=.2)
    fig.text(.09,.025,'2010–2025  •  Parçalı SPY  •  Her emir için 1,50 $ + %0,10  •  Nakit getirisi sıfır',fontsize=10)
    fig.tight_layout(rect=(0,.06,1,1))
    fig.savefig('spy-500.png',dpi=155)

