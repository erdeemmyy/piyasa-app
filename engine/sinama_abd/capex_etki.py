"""Motor-ABD sınaması 34 (ChatGPT denetimi #2, Uzun vade kolu bulgusu, 19 Ara): sec_fund yatırım harcaması etiketi düzeltmesinin etkisi.
Eski: yalnız genel PP&E etiketleri (petrol-gaz şirketlerinde yatırım harcaması okunmuyor, FCF = işletme nakdi). Yeni: sec_fund.capex
(genel etiket güncel değilse petrol-gaz varlık alımı + diğer PP&E). Her SEC hissesi için eski/yeni FCF (son 4 çeyrek), FCF marjı,
eski temel skor (wl_fund.fscore, son kapanışla) ve Yahoo'nun yıllık serbest nakit akışı marjı. Çıktı: sinama_abd/capex_etki.csv.gz"""
import os, sys, time, concurrent.futures as cf, warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); ENG=os.path.dirname(HERE); sys.path.insert(0,ENG); os.chdir(ENG)
import sec_fund as SF
from wl_fund import fscore
from wl_list import WL, SCAN
import key_pf
ETF={'DRAM','NASA','ARKK','ARKG','GLD'}
_C={}; _get0=SF._get
def _get(url):
    if url not in _C: _C[url]=_get0(url)
    return _C[url]
SF._get=_get
yeni_capex=SF.capex
def eski_capex(g,fn): a=SF._facts(g,SF.CAP); return fn(a) if a else {}

def ikisi(t):
    try:
        SF.capex=yeni_capex; _,y=SF.get(t)
        SF.capex=eski_capex; _,e=SF.get(t); SF.capex=yeni_capex
        return t,e,y
    except Exception as ex: return t,{'err':type(ex).__name__},{'err':type(ex).__name__}

if __name__=='__main__':
    t0=time.time()
    T=[t for t in dict.fromkeys(WL+SCAN) if t not in ETF and t in SF.CIK]
    def onal(t):
        c=SF.CIK[t]; time.sleep(0.25); _get(f'https://data.sec.gov/submissions/CIK{c:010d}.json'); _get(f'https://data.sec.gov/api/xbrl/companyfacts/CIK{c:010d}.json')
    with cf.ThreadPoolExecutor(4) as ex: list(ex.map(onal,T))
    R=[ikisi(t) for t in T]   # sırayla: capex işlevi modül düzeyinde değiştiriliyor
    import yfinance as yf
    px=yf.download(T,period='5d',auto_adjust=True,progress=False,threads=True)['Close'].ffill().iloc[-1]
    KEY=set(t for th in getattr(key_pf,'RESEARCH',{}) for t in ([th] if isinstance(th,str) else []))
    rows=[]
    for t,e,y in R:
        if not (e and 'Q' in e and y and 'Q' in y): continue
        p=px.get(t,np.nan)
        fe,_=fscore(e,p) if pd.notna(p) else (np.nan,None); fy,_=fscore(y,p) if pd.notna(p) else (np.nan,None)
        rv=y.get('rev_ttm')
        rows.append(dict(t=t,rev_ttm=rv,fcf_eski=e.get('fcf_ttm'),fcf_yeni=y.get('fcf_ttm'),
                         marj_eski=e['fcf_ttm']/rv*100 if rv and pd.notna(e.get('fcf_ttm')) else np.nan,
                         marj_yeni=y['fcf_ttm']/rv*100 if rv and pd.notna(y.get('fcf_ttm')) else np.nan,fs_eski=fe,fs_yeni=fy,key_pf=t in KEY))
    X=pd.DataFrame(rows); X['degisti']=(X.fcf_eski-X.fcf_yeni).abs()>1e-6*X.rev_ttm.abs().clip(lower=1)
    yh={}
    for t in X[X.degisti].t:
        try:
            c=yf.Ticker(t).cashflow; r=yf.Ticker(t).income_stmt
            yh[t]=float(c.loc['Free Cash Flow'].iloc[0]/r.loc['Total Revenue'].iloc[0]*100)
        except Exception: yh[t]=np.nan
    X['yahoo_yillik_marj']=X.t.map(yh)
    X.to_csv(os.path.join(HERE,'capex_etki.csv.gz'),index=False)
    D=X[X.degisti]
    print('SEC hisse',len(X),'FCF değişen',len(D),'süre sn',round(time.time()-t0))
    print(D.round(1).to_string())
    for a in (40,60,70): print(f'fs {a} eşiği geçen', int(((D.fs_eski>=a)!=(D.fs_yeni>=a)).sum()))
    print('FCF işareti değişen',int(((D.fcf_eski>0)!=(D.fcf_yeni>0)).sum()))
