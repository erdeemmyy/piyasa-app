"""Motor-ABD sınaması 31 (Koordinatör 19 Ara: "trende karşı kırılım"): canlı havuzdaki (islemler_tsaday.csv.gz, grup=canli) her AL için sinyal günündeki
çoklu zaman dilimi trendi (ts_feat.mtf tanımı): G = kapanış 50 g ortalamanın üstünde/altında ve ortalama 10 gün önceye göre yükselen/düşen;
H = haftalık kapanış 40 hafta ortalamanın üstünde/altında ve ortalama 4 hafta önceye göre yükselen/düşen; A = aylık kapanış 10 ay ortalamanın üstünde/altında.
Haftalık ve aylıkta yalnız tamamlanmış mumlar (ileri bakma yok; uygulama süren mumu da katar, küçük fark). Çıktı: sinama_abd/canli_mtf.csv.gz"""
import os, sys, numpy as np, pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); sys.path.insert(0,os.path.dirname(HERE))
from tarihsel_sinama import veri
X=pd.read_csv(os.path.join(HERE,'islemler_tsaday.csv.gz'),usecols=['t','gun','grup']); X=X[X.grup=='canli'].drop_duplicates(['t','gun'])
D=veri(); out=[]
for t,g in X.groupby('t'):
    if t not in D: continue
    c=D[t].Close.dropna(); s50=c.rolling(50).mean()
    d=pd.Series(np.where((c>s50)&(s50>s50.shift(9)),1,np.where((c<s50)&(s50<s50.shift(9)),-1,0)),index=c.index)
    w=c.resample('W-FRI').last().dropna(); w40=w.rolling(40).mean()
    ws=pd.Series(np.where((w>w40)&(w40>=w40.shift(4)),1,np.where((w<w40)&(w40<w40.shift(4)),-1,0)),index=w.index).shift(1)   # bir önceki biten hafta
    m=c.resample('ME').last().dropna(); m10=m.rolling(10,min_periods=8).mean()
    ms=pd.Series(np.where(m10.isna(),0,np.where(m>m10,1,-1)),index=m.index).shift(1)
    for gun in g.gun:
        G=pd.Timestamp(gun)
        try: out.append(dict(t=t,gun=gun,d=int(d.asof(G)),w=int(ws.asof(G) if pd.notna(ws.asof(G)) else 0),m=int(ms.asof(G) if pd.notna(ms.asof(G)) else 0)))
        except Exception as e: print('hata',t,gun,e)
Y=pd.DataFrame(out); Y['score']=Y.d+Y.w+Y.m; Y.to_csv(os.path.join(HERE,'canli_mtf.csv.gz'),index=False)
print(len(Y), Y.score.value_counts().sort_index().to_dict())
