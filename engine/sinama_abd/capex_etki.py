"""Motor-ABD sınaması 34b (ChatGPT denetimi #2, Uzun vade kolu bulgusu, 19 Ara): sec_fund yatırım harcaması okumasının etkisi.
Eski = sec_fund_eski.py (main): yalnız genel PP&E etiketlerinden en güncel olanı; yatırım harcaması yoksa FCF = işletme nakdi.
Yeni = sec_fund.py: genel etiketler birlikte (etiket değişimi boşluğu kalmaz) + yazılım geliştirme / diğer üretken varlık ödemeleri + petrol-gaz;
okunamayan dönemde FCF boş, kayıtta cap_eksik; wl_fund bu kayıtlarda FCF'yi Yahoo'dan alır. Her SEC hissesi için eski/yeni FCF (son 4 çeyrek),
marj, eski temel skor (wl_fund.fscore, son kapanış). Çıktı: sinama_abd/capex_etki.csv.gz"""
import os, sys, time, concurrent.futures as cf, warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); ENG=os.path.dirname(HERE); sys.path.insert(0,ENG); sys.path.insert(0,HERE); os.chdir(ENG)
import sec_fund as SF, sec_fund_eski as SE
import wl_fund
from wl_list import WL, SCAN
import key_pf
ETF={'DRAM','NASA','ARKK','ARKG','GLD'}
_C={}; _get0=SF._get
def _get(url):
    if url not in _C: _C[url]=_get0(url)
    return _C[url]
SF._get=_get; SE._get=_get
ok=lambda v: bool(v) and 'Q' in v and not v['Q'].empty

if __name__=='__main__':
    t0=time.time()
    T=[t for t in dict.fromkeys(WL+SCAN) if t not in ETF and t in SF.CIK]
    def onal(t):
        c=SF.CIK[t]; time.sleep(0.25); _get(f'https://data.sec.gov/submissions/CIK{c:010d}.json'); _get(f'https://data.sec.gov/api/xbrl/companyfacts/CIK{c:010d}.json')
    with cf.ThreadPoolExecutor(4) as ex: list(ex.map(onal,T))
    R=[]
    for t in T:
        try: R.append((t,SE.get(t)[1],SF.get(t)[1]))
        except Exception as ex: print('hata',t,type(ex).__name__,ex)
    eks=[t for t,e,y in R if ok(y) and y.get('cap_eksik')]
    with cf.ThreadPoolExecutor(3) as ex: YF=dict(ex.map(wl_fund.get,eks))
    import yfinance as yf
    px=yf.download(T,period='5d',auto_adjust=True,progress=False,threads=True)['Close'].ffill().iloc[-1]
    KEY=set(getattr(key_pf,'RESEARCH',{}))
    rows=[]
    for t,e,y in R:
        if not (ok(e) and ok(y)): continue
        fy_sec=y.get('fcf_ttm'); kay='SEC'
        if y.get('cap_eksik'):
            v=YF.get(t); rv0=y.get('rev_ttm'); yfc=v.get('fcf_ttm') if ok(v) else np.nan
            if pd.notna(yfc) and rv0 and pd.notna(rv0) and abs(yfc)<=1.5*abs(rv0): y['fcf_ttm']=yfc; kay='Yahoo'
            else: kay='yok'; y['fcf_ttm']=y.get('fcf_ttm_isl',np.nan)
        p=px.get(t,np.nan); rv=y.get('rev_ttm')
        fe=wl_fund.fscore(e,p)[0] if pd.notna(p) else np.nan; fn=wl_fund.fscore(y,p)[0] if pd.notna(p) else np.nan
        m=lambda f: f/rv*100 if rv and pd.notna(f) else np.nan
        rows.append(dict(t=t,rev_ttm=rv,fcf_eski=e.get('fcf_ttm'),fcf_yeni_sec=fy_sec,fcf_yeni=y.get('fcf_ttm'),kaynak=kay,cap_eksik=bool(y.get('cap_eksik')),
                         marj_eski=m(e.get('fcf_ttm')),marj_yeni=m(y.get('fcf_ttm')),fs_eski=fe,fs_yeni=fn,key_pf=t in KEY))
    X=pd.DataFrame(rows)
    X['degisti']=~(np.isclose(X.fcf_eski.astype(float),X.fcf_yeni.astype(float),rtol=1e-6,equal_nan=True))
    X.to_csv(os.path.join(HERE,'capex_etki.csv.gz'),index=False)
    D=X[X.degisti]
    print('SEC hisse',len(X),'FCF değişen',len(D),'cap_eksik',int(X.cap_eksik.sum()),'Yahoo ile dolan',int((X.kaynak=='Yahoo').sum()),'boş kalan',int((X.kaynak=='yok').sum()),'süre sn',round(time.time()-t0))
    pd.set_option('display.width',250); print(D.drop(columns=['degisti']).round(1).to_string())
    for a in (40,60,70): print(f'fs {a} eşiği geçen',int(((D.fs_eski>=a)!=(D.fs_yeni>=a)).sum()),list(D.t[(D.fs_eski>=a)!=(D.fs_yeni>=a)]))
    print('FCF işareti değişen',int(((D.fcf_eski>0)!=(D.fcf_yeni>0)).sum()),list(D.t[(D.fcf_eski>0)!=(D.fcf_yeni>0)]))
    print('Tema portföyünde değişen',list(D.t[D.key_pf]))
