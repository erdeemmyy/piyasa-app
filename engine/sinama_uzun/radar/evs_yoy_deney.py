"""Denetim #8: evs+yoy ilk-15 tarama deneyinin yeniden üretimi + ek ölçümler."""
import pandas as pd, numpy as np, pickle, sys
W='/root/claude-science-work/user-b98d692c'
tp=pd.read_csv('/home/user/piyasa-app/engine/sinama_abd/temel_panel.csv.gz'); tp['tarih']=pd.to_datetime(tp.tarih)
P=pd.read_pickle(W+'/.cache/fiyat_max.pkl'); PX=pd.DataFrame({t:d['Adj Close'] for t,d in P.items()}).sort_index().ffill(limit=5)
X=tp[(tp.tarih>='2019-06-01')&(tp.tarih<='2025-11-30')&(tp.evs>0)&tp.evs.notna()&tp.yoy.notna()].copy()
X['sk']=(X.groupby('tarih').evs.rank(pct=True,ascending=False)+X.groupby('tarih').yoy.rank(pct=True))/2
def sec(filt=None,N=15):
    Y=X if filt is None else X[filt(X)]
    return Y.sort_values(['tarih','sk','t'],ascending=[True,False,True]).groupby('tarih').head(N)
def m(s):
    s=s.dropna()*100
    return dict(n=len(s),medyan=round(s.median(),2),pozitif=round((s>0).mean()*100,1),ust100=round((s>100).mean()*100,1),p10=round(s.quantile(.1),2),p05=round(s.quantile(.05),2),alt50=round((s<-50).mean()*100,1),ort=round(s.mean(),2))
K={'temel':None,'fcfm>0':lambda d:d.fcfm>0,'fcfm>0 & seyrelme<=5':lambda d:(d.fcfm>0)&(d.seyrelme<=5)}
rows=[]
for k,f in K.items(): rows.append(dict(kol=k,**m(sec(f).r12)))
B=sec(None); B=B.assign(rozet=(B.fcfm>0)&(B.seyrelme<=5))
rows.append(dict(kol='temel · rozetli (bilgi rozeti)',**m(B[B.rozet].r12))); rows.append(dict(kol='temel · rozetsiz',**m(B[~B.rozet].r12)))
# aşırı kazananları tek tek çıkar
kat=B.groupby('t').r12.sum().sort_values(ascending=False); cik=[]
for i in range(1,6):
    cik=list(kat.index[:i]); rows.append(dict(kol=f'temel, en etkili {i} hariç ({",".join(cik)})',**m(B[~B.t.isin(cik)].r12)))
# 36/60 ay (fiyatlardan, SPY'ye göre)
spy=PX['SPY']; idx=PX.index
def ileri(t,d,ay):
    if t not in PX: return np.nan
    j=idx.searchsorted(d,side='right')-1; k=idx.searchsorted(d+pd.DateOffset(months=ay))
    if k>=len(idx) or j<0: return np.nan
    a=PX[t].iloc[j]; b=PX[t].iloc[k]
    if not (np.isfinite(a) and np.isfinite(b)): return np.nan
    return (b/a-1)-(spy.iloc[k]/spy.iloc[j]-1)
for ay in (36,60):
    r=B.apply(lambda x: ileri(x.t,x.tarih,ay),axis=1)
    rows.append(dict(kol=f'temel, {ay} ay (yalnız olgun dönemler: {str(B.tarih[r.notna()].max())[:7] if r.notna().any() else "-"} sonu)',**m(r)))
R=pd.DataFrame(rows); pd.set_option('display.width',250); print(R.to_string(index=False))
R.to_csv(W+'/evs_yoy_deney.csv',index=False)
