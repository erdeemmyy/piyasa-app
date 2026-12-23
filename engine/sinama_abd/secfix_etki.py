"""sec_fund düzeltmesinin (bölünme sonrası hisse sayısı + eski bilanço kalemi) etkisi. Motor-ABD, 22 Ara 2026.
Uzun vade kolu bulgusu (rapor /mnt/project-files/uzun-vade/plan/rapor.md madde 2): (a) bölünmeden sonra ilk bilançoya kadar eski hisse sayısı
(SITM piyasa değeri 1/3), (b) şirketin yazmayı bıraktığı nakit/borç kaleminin yıllar önceki değeri toplanıyor (INCY, HHH).
Yöntem: wl_fund.pkl'deki SEC kayıtları için companyfacts bir kez indirilir; eski kod (girdi/sec_fund_eski.py = main) ve yeni sec_fund.get aynı
veriden hisse/nakit/borç üretir; yeni kayda bolunme_uygula uygulanır. Diğer alanlar (gelir, FCF ...) pkl'deki gibi kalır. Puanlar bugünkü son
kapanışla (sec_fund da87450e: güncel borç etiketleri, gerçek bölünme oranı, bayat hisse sayısı yedeği): eski fscore (fs) ve fs2 (temel2: EV/Satış ve büyüme yüzdeliği, evren = pkl'deki tüm hisseler). Sonuç sonuc_secfix_etki.json + secfix_etki.csv.gz."""
import os, sys, json, copy, pickle, time, warnings, concurrent.futures as cf; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.dirname(HERE)); sys.path.insert(0,os.path.join(HERE,'girdi'))
import sec_fund as YENI, sec_fund_eski as ESKI, wl_fund as WF, temel2

ham=YENI._get
_C={}
def _get(url):
    # başarılı yanıtlar önbellekte; None (429/ağ) önbelleğe girmez, iki kez daha beklenip denenir
    if url in _C: return _C[url]
    for i in range(3):
        r=ham(url)
        if r is not None: _C[url]=r; return r
        time.sleep(5*(i+1))
    return None
YENI._get=_get; ESKI._get=_get

def fiyatlar(T):
    import yfinance as yf
    out={}
    for i in range(0,len(T),100):
        part=T[i:i+100]
        try:
            x=yf.download(part,period='5d',interval='1d',auto_adjust=False,progress=False,threads=True)['Close']
            x=x.to_frame(part[0]) if isinstance(x,pd.Series) else x
            for t in part:
                if t in x and x[t].notna().any(): out[t]=float(x[t].dropna().iloc[-1])
        except Exception as e: print('fiyat indirilemedi',type(e).__name__)
    return out

def puanla(F,P):
    R={}
    for t,f in F.items():
        if t not in P: continue
        try: fs,d=WF.fscore(f,P[t])
        except Exception: fs,d=np.nan,{}
        R[t]=dict(src='izleme',fs=fs,fd=d)
    temel2.hesapla(R)
    return R

def main():
    F0=pickle.load(open(os.path.join(os.path.dirname(HERE),'wl_fund.pkl'),'rb'))
    T=sorted(t for t,v in F0.items() if v and v.get('src')=='SEC' and 'Q' in v and not v['Q'].empty and t in YENI.CIK)
    print('SEC kaydı',len(T))
    def job(t):
        try:
            a=ESKI.get(t)[1]; b=YENI.get(t)[1]
            return t,a,b
        except Exception: return t,None,None
    E,Y,H={},{},{}
    with cf.ThreadPoolExecutor(2) as ex:
        for t,a,b in ex.map(job,T):
            if a and b and 'err' not in a and 'err' not in b: E[t]=a; Y[t]=b
            else: H[t]=(a or {}).get('err') or (b or {}).get('err') or 'okunamadı'
    print('iki sürüm okunan',len(Y),'okunamayan',len(H),dict(pd.Series(list(H.values())).value_counts()) if H else {})
    YENI.bolunme_uygula(Y)
    Fe,Fy={},{}
    for t in Y:
        r=copy.copy(F0[t]); r['shares']=E[t]['shares']; r['cash']=E[t]['cash']; r['debt']=E[t]['debt']; Fe[t]=r
        r=copy.copy(F0[t]); r['shares']=Y[t]['shares']; r['cash']=Y[t]['cash']; r['debt']=Y[t]['debt']; Fy[t]=r
    P=fiyatlar(sorted(Y))
    Re,Ry=puanla(Fe,P),puanla(Fy,P)
    rows=[]
    for t in sorted(set(Re)&set(Ry)):
        e,y=Re[t],Ry[t]
        rows.append(dict(t=t,fiyat=P[t],sh_eski=E[t]['shares'],sh_yeni=Y[t]['shares'],bolunme=Y[t].get('bolunme_carpan',1.0),sh_t=Y[t].get('shares_t'),
            nakit_eski=E[t]['cash'],nakit_yeni=Y[t]['cash'],borc_eski=E[t]['debt'],borc_yeni=Y[t]['debt'],
            mcap_eski=e['fd'].get('mcap'),mcap_yeni=y['fd'].get('mcap'),evs_eski=e['fd'].get('evs'),evs_yeni=y['fd'].get('evs'),
            fs_eski=e['fs'],fs_yeni=y['fs'],fs2_eski=e['fs2'],fs2_yeni=y['fs2']))
    D=pd.DataFrame(rows)
    deg=lambda a,b: ~((D[a]==D[b])|(D[a].isna()&D[b].isna()))
    D['hisse_deg']=deg('sh_eski','sh_yeni'); D['nakit_deg']=deg('nakit_eski','nakit_yeni'); D['borc_deg']=deg('borc_eski','borc_yeni')
    D['girdi_deg']=D.hisse_deg|D.nakit_deg|D.borc_deg
    d2=(D.fs2_yeni-D.fs2_eski).abs(); d1=(D.fs_yeni-D.fs_eski).abs()
    gec=lambda a,b,c: int(((D[a]>=c)!=(D[b]>=c)).sum())
    oz=dict(okunamayan=H,hisse=len(D),fiyatli=len(P),girdi_degisen=int(D.girdi_deg.sum()),hisse_sayisi_degisen=int(D.hisse_deg.sum()),bolunme_duzeltilen=int((D.bolunme!=1).sum()),
        nakit_degisen=int(D.nakit_deg.sum()),borc_degisen=int(D.borc_deg.sum()),
        fs_degisen=int((d1>0).sum()),fs2_degisen_0_5=int((d2>=0.5).sum()),fs2_degisen_1=int((d2>=1).sum()),fs2_degisen_5=int((d2>=5).sum()),
        fs2_70_esigi_gecen=gec('fs2_eski','fs2_yeni',70),fs2_40_esigi_gecen=gec('fs2_eski','fs2_yeni',40),fs_60_esigi_gecen=gec('fs_eski','fs_yeni',60),
        ornek={t:D.set_index('t').loc[t][['sh_eski','sh_yeni','nakit_eski','nakit_yeni','borc_eski','borc_yeni','mcap_eski','mcap_yeni','fs2_eski','fs2_yeni']].to_dict() for t in ['SITM','INCY','HHH'] if t in set(D.t)},
        girdi_degisen_liste=D[D.girdi_deg].sort_values('t').t.tolist(),
        buyuk_fs2=D.assign(d=d2).sort_values('d',ascending=False).head(25)[['t','fs2_eski','fs2_yeni','bolunme','hisse_deg','nakit_deg','borc_deg']].to_dict('records'))
    json.dump(oz,open(os.path.join(HERE,'sonuc_secfix_etki.json'),'w'),ensure_ascii=False,indent=1,default=lambda o: None if o is None or (isinstance(o,float) and o!=o) else (bool(o) if isinstance(o,np.bool_) else float(o)))
    D.to_csv(os.path.join(HERE,'secfix_etki.csv.gz'),index=False)
    print({k:v for k,v in oz.items() if not isinstance(v,(list,dict))})
if __name__=='__main__': main()
