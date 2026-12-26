"""OCC müşteri put/call: güvenilirlik sınamaları (erdem 18 Ara: "daha güvenilir olması için başka testler yapmak gerekirse yap").
1) hisse grubu: en hacimli 200 / 200-600. 2) uç dilim (en düşük %10 − en yüksek %10). 3) olağandışı hacim (müşteri hacmi ≥3× kendi 20g ort.):
o gün put payı medyan altı − üstü. 4) yalnız alım tarafı (call ağırlığı artan beşli − piyasa). 5) yıllara göre. Giriş D+1 açılış, piyasadan arındırılmış."""
import os,json,sys,numpy as np,pandas as pd,yfinance as yf
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from occ import yukle,hazirla
x=hazirla(yukle()); x['v']=x.c+x.p; x['v20']=x.groupby('t').v.transform(lambda s:s.rolling(20,min_periods=10).mean().shift(1))
ESKI='eski' in sys.argv
if ESKI:   # 18 Ara sürümü: gruplar TÜM dönemin ortalama hacmiyle (ileriye bakıyor; ChatGPT #6 bulgusu)
    sira=x.groupby('t').v.mean().rank(ascending=False); x['grup']=x.t.map(lambda t:'buyuk' if sira[t]<=200 else 'kucuk' if sira[t]<=600 else None)
else:      # 20 Ara düzeltme: her gün, yalnız ÖNCEKİ 60 seansın ortalama müşteri hacmiyle sıra (o gün bilinen veri)
    W=x.pivot_table(index='tarih',columns='t',values='v',aggfunc='sum').fillna(0)
    R=W.rolling(60,min_periods=20).mean().shift(1).rank(axis=1,ascending=False)
    rs=R.stack().rename('sira').reset_index(); x=x.merge(rs,on=['tarih','t'],how='left')
    x['grup']=np.where(x.sira<=200,'buyuk',np.where(x.sira<=600,'kucuk',None))
x=x[x.grup.notna()]
cache='/tmp/occ/fiyat_occ.pkl' if ESKI else '/tmp/occ/fiyat_occ2.pkl'
P=pd.read_pickle(cache) if os.path.exists(cache) else yf.download(sorted(x.t.unique()),start=str((x.tarih.min()-pd.Timedelta(days=10)).date()),auto_adjust=True,progress=False,threads=True)
P.to_pickle(cache)
O,C=P['Open'],P['Close']; O.index=pd.to_datetime(O.index).tz_localize(None); C.index=O.index; g=C.index
def ileri(u):
    R=pd.DataFrame({g[i]:C.iloc[i+u]/O.iloc[i+1]-1 for i in range(len(g)-u)}).T; R=R.sub(R.mean(1),axis=0)
    st=R.stack().rename('r').reset_index(); st.columns=['tarih','t','r']; return x.merge(st,on=['tarih','t'])
def oz(f,u):
    f=pd.Series(f).dropna()
    if len(f)<20: return None
    t=f.mean()/f.std(ddof=1)*np.sqrt(len(f)/u)
    return dict(gun=len(f),bp=round(float(f.mean())*1e4,1),t=round(float(t),2),y2025=round(float(f[f.index<'2026-01-01'].mean())*1e4,1),y2026=round(float(f[f.index>='2026-01-01'].mean())*1e4,1))
def kesit(m,s,k=5,alt=0,ust=None,min_n=50,tek=False):
    f={}
    for d,y in m.dropna(subset=[s,'r']).groupby('tarih'):
        if len(y)<min_n: continue
        q=pd.qcut(y[s].rank(method='first'),k,labels=False); ust_=k-1 if ust is None else ust
        f[d]=y.r[q==alt].mean()-(0 if tek else y.r[q==ust_].mean())
    return f
S={}
for u in (1,5,20):
    m=ileri(u)
    for gr in ('buyuk','kucuk'):
        S[f'grup_{gr}_ppa_{u}g']=oz(kesit(m[m.grup==gr],'ppa',min_n=40),u)
    S[f'ucdilim_ppa_{u}g']=oz(kesit(m,'ppa',k=10),u)
    S[f'ucdilim_pp_{u}g']=oz(kesit(m,'pp',k=10),u)
    sp=m[m.v>=3*m.v20]; S[f'olagandisi_hacim_pp_{u}g']=oz(kesit(sp,'pp',k=2,min_n=10),u)
    S[f'yalniz_alim_ppa_{u}g']=oz(kesit(m,'ppa',tek=True),u)
    for k,v in S.items():
        if k.endswith(f'_{u}g'): print(k,v,flush=True)
json.dump(S,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'veri','sonuc11_occ'+('_eski' if ESKI else '')+'.json'),'w'),ensure_ascii=False,indent=1)
