import yfinance as yf, pandas as pd, numpy as np, concurrent.futures as cf, warnings, pickle; warnings.filterwarnings('ignore')
ADR={'TSM':5}
ETF={'DRAM','NASA','ARKK','ARKG','GLD'}
def get(t):
    try:
        k=yf.Ticker(t); q=k.quarterly_income_stmt; c=k.quarterly_cashflow; b=k.quarterly_balance_sheet
        g=lambda df,r: df.loc[r] if r in df.index else pd.Series(index=df.columns,dtype=float)
        rev=g(q,'Total Revenue'); gp=g(q,'Gross Profit'); oi=g(q,'Operating Income'); ni=g(q,'Net Income'); eps=g(q,'Diluted EPS'); fcf=g(c,'Free Cash Flow'); ebd=g(q,'EBITDA') if 'EBITDA' in q.index else g(q,'Normalized EBITDA')
        rows=[]
        for i,d in enumerate(list(q.columns)[:5]):
            r=rev.get(d); yoy=np.nan
            if i+4<len(q.columns):
                pv=rev.get(q.columns[i+4]); yoy=(r/pv-1)*100 if pd.notna(pv) and pv and pd.notna(r) else np.nan
            rows.append(dict(q=d.strftime('%Y-%m'),rev=r,yoy=yoy,gm=(gp.get(d)/r*100 if pd.notna(gp.get(d)) and r else np.nan),om=(oi.get(d)/r*100 if pd.notna(oi.get(d)) and r else np.nan),
                             ni=ni.get(d),eps=eps.get(d),ebitda=ebd.get(d),fcf=fcf.get(d) if d in fcf.index else np.nan))
        Q=pd.DataFrame(rows).dropna(subset=['rev'])
        sh=g(b,'Ordinary Shares Number').dropna(); cash=g(b,'Cash Cash Equivalents And Short Term Investments').dropna(); debt=g(b,'Total Debt').dropna(); eq=g(b,'Stockholders Equity').dropna()
        return t,dict(t=t,Q=Q,shares=sh.iloc[0] if len(sh) else np.nan,cash=cash.iloc[0] if len(cash) else np.nan,debt=debt.iloc[0] if len(debt) else 0.0,
                      equity=eq.iloc[0] if len(eq) else np.nan,ebitda_ttm=Q.ebitda.iloc[:4].sum() if len(Q)>=4 and Q.ebitda.iloc[:4].notna().all() else np.nan,eps_ttm=Q.eps.iloc[:4].sum() if len(Q)>=4 and Q.eps.iloc[:4].notna().all() else np.nan,rev_ttm=Q.rev.iloc[:4].sum() if len(Q)>=4 else np.nan,ni_ttm=Q.ni.iloc[:4].sum() if len(Q)>=4 else np.nan,fcf_ttm=Q.fcf.iloc[:4].sum() if len(Q)>=4 and Q.fcf.iloc[:4].notna().all() else np.nan)
    except Exception as e: return t,dict(err=str(e)[:80])
def fscore(f,price):
    if not f or 'Q' not in f or f['Q'].empty: return np.nan,{}
    Q=f['Q']; L=Q.iloc[0]; mcap=f['shares']*price/ADR.get(f.get('t',''),1) if pd.notna(f['shares']) else np.nan
    if pd.notna(mcap) and f['ni_ttm'] and f['ni_ttm']>0 and mcap/f['ni_ttm']<4 and f['rev_ttm'] and mcap/f['rev_ttm']<1.2: mcap=np.nan  # hisse sayısı/ADR oranı güvenilmez
    ps=mcap/f['rev_ttm'] if pd.notna(mcap) and f['rev_ttm'] and f['rev_ttm']>0 else np.nan
    pe=mcap/f['ni_ttm'] if pd.notna(mcap) and pd.notna(f['ni_ttm']) and f['ni_ttm']>0 else np.nan
    s=0; y=L.yoy
    if pd.notna(y): s+=30 if y>40 else 24 if y>20 else 16 if y>10 else 8 if y>0 else 0
    if pd.notna(L.om): s+=20 if L.om>25 else 15 if L.om>10 else 10 if L.om>0 else 0
    if pd.notna(f['fcf_ttm']) and f['fcf_ttm']>0: s+=15+(5 if f['rev_ttm'] and f['fcf_ttm']/f['rev_ttm']>0.15 else 0)
    nc=(f['cash']-f['debt']) if pd.notna(f['cash']) else np.nan
    if pd.notna(nc) and nc>0: s+=10
    elif pd.notna(nc) and f['rev_ttm'] and f['rev_ttm']>0 and -nc/f['rev_ttm']<1: s+=5
    if pd.notna(ps): s+=15 if ps<5 else 10 if ps<10 else 5 if ps<20 else 0
    if pd.notna(pe) and pe<30: s+=5
    ev=mcap-(nc if pd.notna(nc) else 0) if pd.notna(mcap) else np.nan
    eq=f.get('equity',np.nan); eb=f.get('ebitda_ttm',np.nan); fc=f['fcf_ttm']; nit=f['ni_ttm']
    pb=mcap/eq if pd.notna(mcap) and pd.notna(eq) and eq>0 else np.nan
    evs=ev/f['rev_ttm'] if pd.notna(ev) and f['rev_ttm'] and f['rev_ttm']>0 else np.nan
    eve=ev/eb if pd.notna(ev) and pd.notna(eb) and eb>0 else np.nan
    pfcf=mcap/fc if pd.notna(mcap) and pd.notna(fc) and fc>0 else np.nan
    roe=nit/eq*100 if pd.notna(nit) and pd.notna(eq) and eq>0 else np.nan
    nm=nit/f['rev_ttm']*100 if pd.notna(nit) and f['rev_ttm'] else np.nan
    return min(s,100),dict(mcap=mcap,ev=ev,ps=ps,pe=pe,pb=pb,evs=evs,eve=eve,pfcf=pfcf,roe=roe,nm=nm,netcash=nc,yoy=y,om=L.om,gm=L.gm)
if __name__=='__main__':
    import os, time
    from wl_list import WL, SCAN
    import sec_fund
    T=[t for t in dict.fromkeys(WL+SCAN) if t not in ETF]
    if os.path.exists('wl_res.pkl'):   # analiz listesindeki TÜM hisseler (her hissenin temel verisi ve geçmiş bilançosu olsun); ETF ve makro hariç
        _R=pickle.load(open('wl_res.pkl','rb')); T=[t for t in dict.fromkeys(T+sorted(_R)) if t in _R and t not in ETF and _R[t].get('src') in ('izleme','tarama')]
    OLD=pickle.load(open('wl_fund.pkl','rb')) if os.path.exists('wl_fund.pkl') else {}
    ok=lambda v: bool(v) and 'Q' in v and not v['Q'].empty
    F={t:v for t,v in OLD.items() if ok(v)}
    # 1) SEC EDGAR (birincil): yalnız eski/eksik olanlar yenilenir
    sec_new,ntry=sec_fund.refresh(T,F)
    F.update(sec_new)
    # 2) SEC'te olmayanlar (yabancı/IFRS, CIK yok) için Yahoo
    rest=[t for t in T if not (ok(F.get(t)) and F[t].get('src')=='SEC')]
    with cf.ThreadPoolExecutor(3) as ex: Y=dict(ex.map(get,rest))
    yok=0
    for t,v in Y.items():
        if ok(v): v['src']='Yahoo'; F[t]=v; yok+=1
    # 3) SEC'te yatırım harcaması okunamayan (şirkete özel etiket) kayıtlarda FCF Yahoo'dan; kayıt yenilenene kadar bir kez
    eks=[t for t in T if ok(F.get(t)) and F[t].get('src')=='SEC' and F[t].get('cap_eksik') and not F[t].get('fcf_kaynak')]
    with cf.ThreadPoolExecutor(3) as ex: YF=dict(ex.map(get,eks))
    for t,v in YF.items():
        rv=F[t].get('rev_ttm'); yfc=v.get('fcf_ttm') if ok(v) else np.nan
        if pd.notna(yfc) and rv and pd.notna(rv) and abs(yfc)<=1.5*abs(rv): F[t]['fcf_ttm']=yfc; F[t]['fcf_kaynak']='Yahoo'   # para birimi farkına karşı büyüklük denetimi
        else: F[t]['fcf_kaynak']='yok'; F[t]['fcf_ttm']=F[t].get('fcf_ttm_isl',np.nan)   # Yahoo yoksa eski yöntem (işletme nakdi − okunabilen yatırım)
    for t,v in F.items():
        if isinstance(v,dict): v['t']=t
    pickle.dump(F,open('wl_fund.pkl','wb'))
    nsec=sum(1 for t in T if ok(F.get(t)) and F[t].get('src')=='SEC')
    print(f"temel veri: {sum(1 for t in T if ok(F.get(t)))}/{len(T)} · SEC {nsec} (bugün yenilenen {len(sec_new)}/{ntry}) · Yahoo {yok} · kalanı önbellek")
