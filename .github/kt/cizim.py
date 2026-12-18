import sys, os, importlib, pandas as pd, numpy as np, yfinance as yf, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
T=sys.argv[1].split(','); OUT='engine/sinama_abd/cizim'; os.makedirs(OUT,exist_ok=True)
D=yf.download(T,period='3y',interval='1d',auto_adjust=False,group_by='ticker',progress=False)
def calis(yol,full,v):
    sys.path.insert(0,yol)
    for m in ('formasyon','canak','patterns2','hb_ta'): sys.modules.pop(m,None)
    import hb_ta, patterns2
    f=lambda i:i.strftime('%Y-%m-%d'); L=[]
    try: L+=[(l,'hb') for l in (hb_ta.uzun(full,v,f) or {}).get('lines',[])]
    except Exception as e: print('hb',e)
    try: L+=[(l,'p2') for l in (patterns2.analyze(v,f,tam=full) or {}).get('lines',[])]
    except Exception as e: print('p2',e)
    sys.path.remove(yol); return L
istat={}
for t in T:
    full=D[t].dropna(); v=full.iloc[-180:]; pos={i.strftime('%Y-%m-%d'):k for k,i in enumerate(v.index)}
    fig,ax=plt.subplots(1,2,figsize=(16,5.5),sharey=True)
    for a,(ad,yol) in zip(ax,(('ÖNCE','/tmp/eski/engine'),('SONRA','engine'))):
        x=np.arange(len(v)); a.vlines(x,v.Low,v.High,color='#999',lw=0.6); a.plot(x,v.Close,color='k',lw=0.8)
        kes=0
        for l,src in calis(os.path.abspath(yol),full,v):
            x1=pos.get(l['p1'][0]); x2=pos.get(l['p2'][0])
            if x1 is None or x2 is None: continue
            a.plot([x1,x2],[l['p1'][1],l['p2'][1]],color=l.get('color','b'),lw=l.get('width',1.5)*0.8,ls='--' if l.get('dashed') else '-')
            if x2>x1+1 and l['p1'][1]!=l['p2'][1]:   # eğimli çizgi: arasında kalan mum gövdesini kesiyor mu
                xs=np.arange(x1+1,x2); y=l['p1'][1]+(l['p2'][1]-l['p1'][1])*(xs-x1)/(x2-x1)
                lo=np.minimum(v.Open.values[xs],v.Close.values[xs]); hi=np.maximum(v.Open.values[xs],v.Close.values[xs]); kes+=int(((y>lo)&(y<hi)).sum())
        a.set_title(f'{t} {ad} · eğimli çizgilerin içinden geçtiği mum gövdesi: {kes}'); istat[(t,ad)]=kes
    fig.tight_layout(); fig.savefig(f'{OUT}/{t}.png',dpi=90); plt.close(fig)
print(istat); print('toplam ÖNCE',sum(v for (t,a),v in istat.items() if a=='ÖNCE'),'SONRA',sum(v for (t,a),v in istat.items() if a=='SONRA'))
# r2
