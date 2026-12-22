"""Ortak: motor-abd kodunu değiştirmeden içe aktarır; hızlandırma yalnız TS.evren'in vektörel eşdeğeri."""
import sys,os,warnings; warnings.filterwarnings('ignore')
KOK=os.environ.get('MOTOR','/tmp/ma/engine'); VER=os.environ.get('SDVERI','/tmp/sd')
sys.path[:0]=[KOK+'/sinama_abd',KOK]
import numpy as np, pandas as pd
import portfoy_mtm as PM, sp500_yarim as SY, ts_aday_sinama as TS, trade_engine as TE
HER=KOK+'/sinama_abd/'
def evren_vek(d,spy):
    dd=TE.ind(d); x=pd.concat([d.Close.pct_change(),spy.Close.pct_change()],axis=1).dropna(); x.columns=['h','m']
    b=(x.h.rolling(252,min_periods=120).cov(x.m)/x.m.rolling(252,min_periods=120).var()).reindex(d.index).ffill().to_numpy()
    a=dd.ATR.to_numpy()/dd.Close.to_numpy()*100
    return (a>=2)&((b>=1)|(a>=3.5))
_EV={}
def _ev(dd,x,j): return bool(_EV['v'][j])
def kur(a):
    t,d,spy,faz,bas=a
    SY.BAS=pd.Timestamp(bas); _EV['v']=evren_vek(d,spy); TS.evren=_ev
    return SY.kurulumlar((t,d,spy,faz))
def yukle(u):
    D=pd.read_pickle(f'{VER}/{u}.pkl')
    return D
def dur_(spy):
    s=spy.Close; return pd.Series(np.where(s>s.rolling(200).mean(),'normal',np.where(s>s.rolling(50).mean(),'acik','kapali')),index=s.index)
