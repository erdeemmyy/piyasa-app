"""Run python engine/timing500.py at repo root. Research only.
Timing robustness inspired by Hoffstein, Sibears & Faber, SSRN 3319045.
Fixed prior-month signal, delayed execution, no selection of best lag.
"""
from pathlib import Path
import numpy as np
import pandas as pd

def signals(s,u):
    month=s.index.to_period("M")
    end=s.groupby(month).last()
    trend=(end<end.rolling(10).mean()).map({True:.5,False:1.})
    u=u.copy()
    u.index+=pd.Timedelta(days=45)
    u=u.reindex(s.index,method="ffill")
    risk=(s<s.rolling(200).mean()) & (u>u.rolling(252,min_periods=126).mean())
    return pd.DataFrame(dict(hold=1.,trend=trend.reindex(month-1).values,
        macro=1.-risk.groupby(month).last().reindex(month-1).astype(float).values),index=s.index)

def simulate(prices,weights,day):
    cash,shares,old,n=500.,0.,None,0
    nav=[cash]
    for m,block in prices.groupby(prices.index.month):
        assert len(block)>=16
        target=weights.loc[block.index[0]]
        for k,p in enumerate(block,1):
            if k==(1 if m==1 else day) and target!=old:
                value=shares*p
                diff=target*(cash+value-1.5)-value
                amount=diff/(1+np.sign(diff)*.001*target)
                if abs(amount)>1.5:
                    cash-=amount+abs(amount)*.001+1.5
                    shares+=amount/p
                    n+=1
                old=target
            assert min(cash,shares)>-1e-7
            nav.append(cash+shares*p)
    if shares>1e-8:
        nav[-1]-=1.5+.001*shares*p
        n+=1
    v=np.array(nav)
    return v[-1],(v/np.maximum.accumulate(v)-1).min(),n

def main():
    root=Path("engine/piyasa_yonu/data")
    def load(file,key):
        return pd.read_csv(root/file,index_col=0,parse_dates=True)[key].dropna().sort_index()
    s=load("yahoo.csv","SPY")
    u=load("fred.csv","UNRATE")
    w=signals(s,u)
    # Verify both lagged rules against a truncated history.
    cut="2018-06-01"
    pd.testing.assert_frame_equal(w.loc[:cut],signals(s.loc[:cut],u.loc[:cut]))
    ix=s.loc["2010"].index
    assert abs(simulate(pd.Series(100.,index=ix),w.hold,1)[0]-(498.5*.999/1.001-1.5))<1e-6
    rows=[]
    for rule in w:
        for day in ([1] if rule=="hold" else [1,6,11,16]):
            out=[simulate(s.loc[str(y)],w[rule],day) for y in range(2010,2026)]
            end,dd,n=np.array(out).T
            ret=end/500-1
            rows.append([rule,day,np.median(end),end.min(),sum(ret<0),100*dd.min(),
                         100*(np.exp(np.log1p(ret).mean())-1),ret.mean()/ret.std(ddof=1),n.mean()])
    table=pd.DataFrame(rows,columns="rule session median worst losses DD_pct geo_pct Sharpe0 orders".split())
    print(table.round(3).to_string(index=False))
    assert round(rows[0][2],2)==575.10 and round(rows[1][2],2)==567.12
    import matplotlib.pyplot as plt
    fig,ax=plt.subplots(figsize=(8,4.2))
    for label,key,color in [("10 aylık trend","trend","#127573"),("Piyasa filtresi","macro","#BC512C")]:
        r=table[table.rule==key]
        ax.plot(r.session,r["median"],"o-",label=label,color=color,lw=2.5)
    ax.axhline(rows[0][2],ls="--",color="#203556",label="SPY al-tut")
    ax.set(xticks=[1,6,11,16],xlabel="Şubat–Aralık işlem günü",ylabel="Medyan yıl sonu ($)")
    ax.set_title("500 $ ile 16 ayrı yıl  /  2010–2025",loc="left",weight="bold")
    ax.legend(loc="upper center",bbox_to_anchor=(.5,-.19),ncol=3,frameon=False)
    ax.grid(alpha=.2)
    fig.tight_layout()
    fig.savefig("timing500.png",dpi=150)
if __name__=="__main__":
    main()
