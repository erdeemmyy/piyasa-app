"""GYO yeniden analizi (araştırma). İş Yatırım XI_29'dan GYO'lara özel kalemler:
3HA Yatırım Faaliyetlerinden Gelirler (yatırım amaçlı gayrimenkul değer artışı burada; nakit değil), 3H net faaliyet kârı, 3IC ertelenmiş vergi, 1BF yatırım amaçlı gayrimenkuller.
1) 7 GYO tek tek: çekirdek kârlılık, değer artışı payı, nakit akışı, borç, NAV iskontosu.  2) Bütün GYO'ların 2007–2025 kalemleri isy_mali.csv'ye eklenir (yag = 3HA) → bist_temel_sinama."""
import sys, os, re, requests, time
import pandas as pd, numpy as np
from concurrent.futures import ThreadPoolExecutor
E=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,E)
import isy_mali as I, bist_kaynak
EK={'3HA':'yfg','3H':'nfk','3IC':'ertv','1BF':'yag_varlik'}
def gyo_ek(kod):
    s=requests.Session(); o=[]
    for yl in I.YIL_GRUP:
        v=I._al(kod,'XI_29',yl,s)
        if not v: break
        m={x.get('itemCode'):x for x in v}
        for i,y in enumerate(yl,1):
            r=dict(t=kod+'.IS',yil=y)
            for c,ad in EK.items(): r[ad]=I._f(m[c].get(f'value{i}')) if c in m else None
            o.append(r)
    return o
AD=bist_kaynak.tv_evren()
G=sorted(t[:-3] for t,a in AD.items() if re.search(r'(GYO|GY)\.IS$',t) or re.search(r'(?i)gayr[iı]menkul yat',a or ''))
print('GYO:',len(G))
with ThreadPoolExecutor(6) as ex: R=[r for L in ex.map(gyo_ek,G) for r in L]
X=pd.DataFrame(R); X=X[X[['yfg','nfk']].notna().any(axis=1)]
M=pd.read_csv(os.path.join(E,'arastirma','isy_mali.csv'))
M=M.merge(X,on=['t','yil'],how='left')
g=M.t.str[:-3].isin(G); M.loc[g,'yag']=M.loc[g,'yfg'].fillna(0)
M.to_csv(os.path.join(E,'arastirma','isy_mali_gyo.csv'),index=False); print('birleşik csv:',len(M),'satır · GYO satırı',int(g.sum()))
# TradingView piyasa değeri
tv=requests.post('https://scanner.tradingview.com/turkey/scan',json={'filter':[{'left':'exchange','operation':'equal','right':'BIST'}],'columns':['name','market_cap_basic','close'],'range':[0,1500],'markets':['turkey']},
                 headers={'User-Agent':'Mozilla/5.0','Origin':'https://www.tradingview.com','Referer':'https://www.tradingview.com/'},timeout=30).json()
MC={d['d'][0]:d['d'][1] for d in tv.get('data',[])}
def tablo(kodlar,baslik):
    print('\n'+baslik); rows=[]
    for k in kodlar:
        for y in (2025,2024):
            r=M[(M.t==k+'.IS')&(M.yil==y)]
            if not len(r): continue
            r=r.iloc[0]; eq=r.equity; ni=r.ni; f=lambda a,b: a/b*100 if a==a and b==b and b else np.nan
            rows.append(dict(kod=k,yil=y,net_kar_mn=ni/1e6,deger_artisi_mn=r.yfg/1e6 if r.yfg==r.yfg else np.nan,deger_payi=f(r.yfg,ni) if ni and ni>0 else np.nan,
                 roe_bildirilen=f(ni,eq),roe_cekirdek=f(r.op,eq),faal_marj=f(r.op,r.rev),ocf_ozk=f(r.ocf,eq),fcf_varlik=f(r.fcf,r.assets),borc_ozk=f(r.findebt,eq),
                 ert_vergi_mn=r.ertv/1e6 if r.ertv==r.ertv else np.nan,pd_dd=(MC.get(k) or np.nan)/eq if y==2025 and eq else np.nan,nav_iskonto=(1-(MC.get(k) or np.nan)/eq)*100 if y==2025 and eq else np.nan))
    D=pd.DataFrame(rows); pd.set_option('display.width',300); pd.set_option('display.max_columns',30); print(D.round(1).to_string(index=False)); return D
tablo(['RYGYO','KRGYO','MHRGY','AKSGY','ADGYO','ZRGYO','DZGYO'],'7 GYO (yüzdeler %, tutarlar milyon TL):')
# bütün GYO'lar 2025: değer artışı payı dağılımı
s=M[g&(M.yil==2025)].copy(); s['pay']=s.yfg/s.ni
print('\nTüm GYO 2025: değer artışı / net kâr medyanı %.2f · çekirdek ROE medyanı %%%.1f · bildirilen ROE medyanı %%%.1f'%(s[s.ni>0].pay.median(),(s.op/s.equity).median()*100,(s.ni/s.equity).median()*100))
