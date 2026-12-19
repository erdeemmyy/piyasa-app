"""Motor-ABD yardımcı (19 Ara, K4b doğrulaması için): SPY günlük getiri oynaklığı. vol20 = son 20 günün getiri std'si (yıllık),
vol20_1y = vol20'nin son 252 günlük ortalaması; ust200 = kapanış 200 günlük ortalamanın üstünde. Çıktı: sinama_abd/spy_oynaklik.csv.gz"""
import os, sys
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from tarihsel_sinama import veri
D=veri(); c=D['SPY'].Close; r=c.pct_change()
v=r.rolling(20).std()*(252**0.5)
X=c.to_frame('close'); X['vol20']=v; X['vol20_1y']=v.rolling(252).mean(); X['ust200']=c>c.rolling(200).mean()
X.to_csv(os.path.join(HERE,'spy_oynaklik.csv.gz')); print(X.dropna().tail(3))
