"""Swing BIST: trend × yon2 dört durumunun ayrı sınaması (swing_rejim.py bist çıktısını kullanır)."""
import sys, warnings; warnings.filterwarnings("ignore"); sys.path.insert(0,'algoritma'); sys.path.insert(0,'.')
import pandas as pd, numpy as np, yfinance as yf, yon2, swing_rejim as SR
T=pd.read_pickle('algoritma/sonuclar/swing_bist_adaylar.pkl')
D=yf.download(yon2.SEMBOL["bist"], start="2005-01-01", auto_adjust=True, group_by="ticker", progress=False); D={t:D[t]["Close"].dropna() for t in yon2.SEMBOL["bist"]}
x,S,AD,ek=yon2.sinyaller("bist",D); P,_=yon2.agirlikli(x,S); roz=P.map(lambda v: yon2.rozet(v) if v==v else None); tr=x>x.rolling(200).mean()
T=T[T.tarih>=roz.first_valid_index()]
q=lambda d:(bool(tr.asof(d)), roz.asof(d) in ("AL","ZAYIF AL"), roz.asof(d))
rows=[]
for ad,f in {"trend+ / yon2 olumlu":lambda a:a[0] and a[1],"trend+ / yon2 olumsuz-nötr":lambda a:a[0] and not a[1],
             "trend− / yon2 olumlu (ÇELİŞKİ: bugünkü durum)":lambda a:(not a[0]) and a[1],"trend− / yon2 olumsuz-nötr":lambda a:(not a[0]) and not a[1]}.items():
    mk={d:f(q(d)) for d in T.tarih.unique()}; X=SR.sec(T,mk); o=SR.ozet(X,ad,pd.Timestamp("2019-01-01")); o['gun_payi']=round(100*np.mean(list(mk.values())),1); rows.append(o)
Y=pd.DataFrame(rows); pd.set_option("display.width",300); print(Y.drop(columns='yil').to_string()); print(Y[['filtre','yil']].to_string())
# endeks bazında: sonraki 63 gün XU100 getirisi kadranlara göre
f63=(x.shift(-63)/x-1)
for a in (True,False):
  for b in (True,False):
    m=(tr==a)&(roz.isin(["AL","ZAYIF AL"])==b)&roz.notna(); print('endeks 63g', 'trend+' if a else 'trend-', 'yon2+' if b else 'yon2-', round(100*f63[m].mean(),1), int(m.sum()))
print('bugün', x.index[-1].date(), 'trend', bool(tr.iloc[-1]), 'rozet', roz.iloc[-1], round(P.iloc[-1],2))
