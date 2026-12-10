"""Hafif fiyat tazeleyici (ayrı iş akışı: .github/workflows/fiyat.yml, 5 dakikada bir).
Analiz yapmaz; yalnızca son fiyatları (seans öncesi / sonrası dahil) çeker. Sonuç deponun "fiyat" dalına yazılır; uygulama oradan dakikada bir okur.
Çıktı: q1.json (ana liste), q2.json (tüm piyasa), durum.json (bir sonraki tur için durum).
  {"ts": <epoch>, "q": {"AAPL": [normal seans fiyatı, önceki resmi kapanış, zamanı (epoch), (varsa) seans dışı fiyat, onun zamanı], ...}}
Kapsam: ana liste her çalıştırmada; tüm piyasa listesi (all_syms.json) kalan süre yettiği kadar (en çok SURE saniye)."""
import sys, os, json, time, warnings, datetime as dt
import pandas as pd
warnings.filterwarnings('ignore')
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
OUT=sys.argv[1] if len(sys.argv)>1 else 'out'; SURE=float(os.environ.get('FIYAT_SURE','170')); T0=time.time()

def liste():
    from wl_list import WL, SCAN, MACRO
    from etf_map import ETF_UNIV
    A=list(dict.fromkeys(WL+SCAN+MACRO+['QQQ','SPY']+list(ETF_UNIV))); B=[]
    try: B=[x['t'] for x in json.load(open(os.path.join(HERE,'all_syms.json'))) if x['t'] not in set(A)]
    except Exception: pass
    return A,B

def ny_gun():
    return str(pd.Timestamp.now(tz='America/New_York').date())

NYC=lambda d,h,m: int(pd.Timestamp(str(d)+f' {h:02d}:{m:02d}',tz='America/New_York').timestamp())

def cek(T,Q,PC,son):
    """T için fiyat. Ana fiyat her zaman NORMAL SEANS fiyatıdır (son resmi kapanış ya da seans içi son fiyat); yüzde bir önceki resmi kapanışa göredir.
    Seans öncesi / sonrası fiyat ayrı alanda verilir, ana fiyatın yerine geçmez. PC[t] = son günlük kapanışlar [[gün, kapanış], ...]."""
    import yfinance as yf
    n=0
    for i in range(0,len(T),300):
        if time.time()>son: break
        part=T[i:i+300]
        try: m=yf.download(part,period='1d',interval='5m',prepost=True,auto_adjust=False,group_by='ticker',progress=False,threads=True)
        except Exception: n+=len(part); continue
        eks=[t for t in part if not isinstance(PC.get(t),list)]
        if eks:
            try:
                d=yf.download(eks,period='7d',interval='1d',auto_adjust=False,group_by='ticker',progress=False,threads=True)
                for t in eks:
                    try:
                        dc=d[t]['Close'].dropna(); PC[t]=[[str(k.date()),round(float(x),4)] for k,x in zip(dc.index,dc.values) if str(k.date())<ny_gun()][-4:]   # yalnızca kesinleşmiş günler
                    except Exception: pass
            except Exception: pass
        for t in part:
            try:
                x=m[t]['Close'].dropna()
                if not len(x): continue
                ix=x.index.tz_convert('America/New_York') if x.index.tz is not None else x.index.tz_localize('America/New_York')
                gl=ix[-1].date(); hm=ix.hour*60+ix.minute; ns=(ix.date==gl)&(hm>=570)&(hm<960)
                once=[c for g,c in (PC.get(t) or []) if g<str(gl)]     # gl'den önceki resmi kapanışlar
                if ns.any():
                    k=[j for j,v in enumerate(ns) if v][-1]; ana=float(x.iloc[k]); ats=min(int(ix[k].timestamp())+300,NYC(gl,16,0)); pc=once[-1] if once else None
                    kesin=[c for g,c in (PC.get(t) or []) if g==str(gl)]
                    if kesin: ana=kesin[0]; ats=NYC(gl,16,0)          # seans bitmiş: resmi kapanış
                else:                                                   # bugün henüz normal seans yok (seans öncesi)
                    if not once: continue
                    ana=once[-1]; og=[g for g,c in PC[t] if g<str(gl)][-1]; ats=NYC(og,16,0); pc=once[-2] if len(once)>1 else None
                h=ix[-1].hour*60+ix[-1].minute; dis=not(570<=h<960)
                Q[t]=[round(ana,4),pc,ats]+([round(float(x.iloc[-1]),4),int(ix[-1].timestamp())+300] if dis else [])
            except Exception: pass
        n+=len(part)
    return n

def gece(T,Q):
    """DENEYSEL: Yahoo'nun toplu fiyat ucunda gece piyasası (ABD 20:00–04:00, Blue Ocean) fiyatı varsa onu seans dışı fiyat olarak ekler.
    Alan adları kesin bilinmediği için 'overnight...Price' / 'overnight...Time' kalıbı aranır; ne bulunduğu tanı olarak döner (hisse adı içermez)."""
    import re
    tani=dict(n=0,alan=[],durum=[],hata='')
    try:
        from yfinance.data import YfData
        d=YfData(); alan=set(); durum=set()
        for i in range(0,len(T),150):
            r=d.get('https://query1.finance.yahoo.com/v7/finance/quote',params={'symbols':','.join(T[i:i+150])})
            if r.status_code!=200: tani['hata']=f'http {r.status_code}'; break
            for j in r.json().get('quoteResponse',{}).get('result',[]) or []:
                t=j.get('symbol'); durum.add(str(j.get('marketState'))); ks=[k for k in j if k.lower().startswith('overnight')]; alan.update(ks)
                pk=next((k for k in ks if re.fullmatch(r'overnight\w*Price',k) and isinstance(j[k],(int,float))),None)
                tk=next((k for k in ks if re.fullmatch(r'overnight\w*Time',k) and isinstance(j[k],(int,float))),None)
                if not(pk and tk and t in Q and j[pk]>0): continue
                zt=int(j[tk]/1000) if j[tk]>1e11 else int(j[tk]); v=Q[t]; son=v[4] if len(v)>4 else v[2]
                if zt>son: Q[t]=v[:3]+[round(float(j[pk]),4),zt]; tani['n']+=1
        tani['alan']=sorted(alan)[:12]; tani['durum']=sorted(durum)[:6]
    except Exception as e: tani['hata']=type(e).__name__
    return tani

if __name__=='__main__':
    A,B=liste(); gun=ny_gun(); son=T0+SURE; OUTD=OUT if not OUT.endswith('.json') else os.path.dirname(os.path.abspath(OUT)); os.makedirs(OUTD,exist_ok=True)
    try: E=json.load(open(os.environ.get('FIYAT_ONCEKI','onceki.json')))
    except Exception: E={}
    ayni=E.get('gun')==gun and E.get('surum')==2
    Q=dict(E.get('q') or {}) if ayni else {}; PC=dict(E.get('pc') or {}) if ayni else {}; ka=int(E.get('ka') or 0); kb=int(E.get('kb') or 0)
    # ana liste her turda baştan sona; süre yetmezse kaldığı yerden devam eder. Tüm piyasa kalan sürede dilim dilim döner.
    ka%=max(1,len(A)); nA=cek(A[ka:]+A[:ka],Q,PC,son); ka=0 if nA>=len(A) else (ka+nA)%len(A); nB=0
    if B and nA>=len(A) and time.time()<son-15:
        kb%=len(B); nB=cek(B[kb:]+B[:kb],Q,PC,son); kb=(kb+nB)%len(B)
    G=gece(A,Q) if time.time()<son+20 else dict(hata='süre')
    now=int(time.time()); As=set(A)
    json.dump(dict(ts=now,gun=gun,gece=G,q={t:v for t,v in Q.items() if t in As}),open(os.path.join(OUTD,'q1.json'),'w'),separators=(',',':'))
    json.dump(dict(ts=now,gun=gun,q={t:v for t,v in Q.items() if t not in As}),open(os.path.join(OUTD,'q2.json'),'w'),separators=(',',':'))
    json.dump(dict(ts=now,gun=gun,surum=2,ka=ka,kb=kb,q=Q,pc=PC),open(os.path.join(OUTD,'durum.json'),'w'),separators=(',',':'))
    print('gece:',G); print(f'fiyat: ana liste bu turda {min(nA,len(A))}/{len(A)} · tüm piyasa bu turda {nB}/{len(B)} · toplam {len(Q)} sembol · {round(time.time()-T0)} sn')
