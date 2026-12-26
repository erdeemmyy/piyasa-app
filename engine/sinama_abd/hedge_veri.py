"""Motor-ABD yardımcı (19 Ara, hedge sınaması için): günlük kapanışlar → sinama_abd/hedge_veri.csv.gz
^IRX (13 haftalık hazine faizi, %), ^VIX, VUSTX (uzun vadeli hazine fonu, 1986-), GLD (altın, 2004-), GC=F (altın vadeli, 2000-), SH (1x ters S&P, 2006-), SPY."""
import os, yfinance as yf, pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); X={}
for t in ('^IRX','^VIX','VUSTX','GLD','GC=F','SH','SPY'):
    try:
        d=yf.download(t,start='1989-01-01',auto_adjust=True,progress=False)
        c=d['Close']; c=c.iloc[:,0] if isinstance(c,pd.DataFrame) else c; X[t]=c; print(t,len(c),c.index[0].date())
    except Exception as e: print('hata',t,e)
pd.DataFrame(X).to_csv(os.path.join(HERE,'hedge_veri.csv.gz'))
