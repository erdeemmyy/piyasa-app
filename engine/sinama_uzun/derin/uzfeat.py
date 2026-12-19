import numpy as np, pandas as pd
import temel_sinama as TS
from wl_fund import fscore
C={}; P={}
tarihler=list(pd.date_range('2010-12-31','2026-11-30',freq='ME'))
def feat(t):
    v=C[t]; p=P[t]; out=[]
    try:
        sp=p['Stock Splits'].replace(0,1.0).fillna(1.0); sonra=sp[::-1].cumprod()[::-1].shift(-1).fillna(1.0)
        ham=p.Close*sonra
        for d in tarihler:
            if d<p.index[0]+pd.Timedelta(days=30) or d>p.index[-1]: continue
            i=p.index.searchsorted(d,side='right')-1; px=float(ham.iloc[i])
            f=TS.anlik(v['g'],str(d.date()),t)
            if not f or pd.isna(f['shares']): continue
            s,fd=fscore(f,px)
            Q=f['Q']; L=Q.iloc[0]; yoy1=Q.yoy.iloc[1] if len(Q)>1 else np.nan
            fcfm=f['fcf_ttm']/f['rev_ttm']*100 if pd.notna(f['fcf_ttm']) and f['rev_ttm'] else np.nan
            out.append(dict(t=t,tarih=d,sektor=TS.SCAN_SECTOR.get(t) or TS.SECTOR.get(t,''),fs=s,mcap=fd.get('mcap'),yoy=L.yoy,
                ivme=L.yoy-yoy1 if pd.notna(L.yoy) and pd.notna(yoy1) else np.nan,om=L.om,gm=L.gm,fcfm=fcfm,
                ps=fd.get('ps'),evs=fd.get('evs'),ey=(f['ni_ttm']/fd['mcap']*100) if fd.get('mcap') and pd.notna(f['ni_ttm']) else np.nan,
                seyrelme=(f['shares']/f['sh4']-1)*100 if pd.notna(f['sh4']) and f['sh4'] else np.nan,
                netnakit=(fd['netcash']/fd['mcap']*100) if fd.get('mcap') and pd.notna(fd.get('netcash',np.nan)) else np.nan))
    except Exception as ex: print('hata',t,type(ex).__name__,ex)
    return out
