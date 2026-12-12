"""DoltHub'dan opsiyon geçmişi çeker (yalnız GitHub Actions'ta çalışır; bulut ortamı dolthub'ı engelliyor).
Çıktı: engine/opsiyon/veri/iv.csv.gz (date,t,iv,hv) ve earnings.csv.gz (date,t,when)"""
import sys, time, io, gzip, os, requests, pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); V=os.path.join(HERE,'veri')
EVREN=('SPY QQQ IWM AAPL MSFT NVDA AMZN GOOGL META TSLA AMD AVGO NFLX JPM BAC WFC C GS MS XOM CVX COP OXY SLB '
 'PFE MRK JNJ ABBV LLY UNH CVS BMY GILD AMGN KO PEP MCD SBUX NKE WMT TGT COST HD LOW DIS CMCSA T VZ INTC MU QCOM '
 'TXN CSCO ORCL CRM ADBE IBM PYPL SQ SHOP UBER ABNB ROKU SNAP PINS ZM DOCU PLTR COIN MRNA BA CAT DE GE MMM HON LMT '
 'RTX UPS FDX F GM AAL DAL UAL CCL RCL MGM WYNN LVS X FCX NEM GLD SLV TLT XLE XLF EEM BABA JD NIO BIDU SMCI ARM DELL').split()
API='https://www.dolthub.com/api/v1alpha1/post-no-preference/{db}/master'
def q(db,sql,tries=4):
    for i in range(tries):
        try:
            r=requests.get(API.format(db=db),params={'q':sql},timeout=90).json()
            if r.get('query_execution_status')=='Success': return r['rows']
            print('hata',r.get('query_execution_message','')[:100],file=sys.stderr)
        except Exception as e: print('istisna',e,file=sys.stderr)
        time.sleep(3*(i+1))
    return None
def iv():
    out=[]
    for t in EVREN:
        n0=len(out)
        for y in range(2019,2027):
            rows=q('options',f"SELECT date,iv_current,hv_current FROM volatility_history WHERE act_symbol='{t}' AND date>='{y}-01-01' AND date<'{y+1}-01-01' ORDER BY date")
            for r in rows or []: out.append((r['date'],t,r['iv_current'],r['hv_current']))
        print(t,len(out)-n0,flush=True)
    pd.DataFrame(out,columns=['date','t','iv','hv']).to_csv(os.path.join(V,'iv.csv.gz'),index=False)
def earn():
    tabs=q('earnings','SHOW TABLES'); print('earnings tablolar',tabs)
    out=[]
    for t in EVREN:
        rows=q('earnings',f"SELECT * FROM earnings_calendar WHERE act_symbol='{t}' AND date>='2019-01-01' ORDER BY date")
        if rows and not out: print('ornek',rows[0])
        for r in rows or []: out.append((r.get('date'),t,r.get('when')))
    pd.DataFrame(out,columns=['date','t','when']).to_csv(os.path.join(V,'earnings.csv.gz'),index=False); print('earnings',len(out))
if __name__=='__main__':
    os.makedirs(V,exist_ok=True); earn(); iv()
