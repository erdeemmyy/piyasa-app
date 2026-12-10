"""Hafif fiyat tazeleyici (ayrı iş akışı: .github/workflows/fiyat.yml, 5 dakikada bir).
Analiz yapmaz; yalnızca son fiyatları (seans öncesi / sonrası dahil) çeker. Sonuç deponun "fiyat" dalına yazılır; uygulama oradan dakikada bir okur.
Çıktı: q1.json (ana liste), q2.json (tüm piyasa), durum.json (bir sonraki tur için durum).
  {"ts": <epoch>, "q": {"AAPL": [son fiyat, önceki resmi kapanış, fiyatın zamanı (epoch), seans dışı mı (0/1)], ...}}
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

def cek(T,Q,PC,son):
    """T için son fiyat (5 dk'lık mumlar, seans dışı dahil). Önceki kapanış PC'de yoksa günlük veriden alınır. Süre dolunca durur; işlenen sayıyı döner."""
    import yfinance as yf
    n=0
    for i in range(0,len(T),300):
        if time.time()>son: break
        part=T[i:i+300]
        try: m=yf.download(part,period='1d',interval='5m',prepost=True,auto_adjust=False,group_by='ticker',progress=False,threads=True)
        except Exception: n+=len(part); continue
        eks=[t for t in part if t not in PC]
        if eks:
            try:
                d=yf.download(eks,period='5d',interval='1d',auto_adjust=False,group_by='ticker',progress=False,threads=True); bugun=pd.Timestamp(ny_gun()).date()
                for t in eks:
                    try:
                        dc=d[t]['Close'].dropna(); v=[float(x) for k,x in zip(dc.index,dc.values) if k.date()<bugun]
                        if v: PC[t]=round(v[-1],4)
                    except Exception: pass
            except Exception: pass
        for t in part:
            try:
                x=m[t]['Close'].dropna()
                if not len(x): continue
                ts=x.index[-1]; loc=ts.tz_convert('America/New_York') if ts.tzinfo else ts; hm=loc.hour*60+loc.minute
                Q[t]=[round(float(x.iloc[-1]),4),PC.get(t),int(ts.timestamp())+300,0 if 570<=hm<960 else 1]
            except Exception: pass
        n+=len(part)
    return n

if __name__=='__main__':
    A,B=liste(); gun=ny_gun(); son=T0+SURE; OUTD=OUT if not OUT.endswith('.json') else os.path.dirname(os.path.abspath(OUT)); os.makedirs(OUTD,exist_ok=True)
    try: E=json.load(open(os.environ.get('FIYAT_ONCEKI','onceki.json')))
    except Exception: E={}
    ayni=E.get('gun')==gun
    Q=dict(E.get('q') or {}) if ayni else {}; PC=dict(E.get('pc') or {}) if ayni else {}; ka=int(E.get('ka') or 0); kb=int(E.get('kb') or 0)
    # ana liste her turda baştan sona; süre yetmezse kaldığı yerden devam eder. Tüm piyasa kalan sürede dilim dilim döner.
    ka%=max(1,len(A)); nA=cek(A[ka:]+A[:ka],Q,PC,son); ka=0 if nA>=len(A) else (ka+nA)%len(A); nB=0
    if B and nA>=len(A) and time.time()<son-15:
        kb%=len(B); nB=cek(B[kb:]+B[:kb],Q,PC,son); kb=(kb+nB)%len(B)
    now=int(time.time()); As=set(A)
    json.dump(dict(ts=now,gun=gun,q={t:v for t,v in Q.items() if t in As}),open(os.path.join(OUTD,'q1.json'),'w'),separators=(',',':'))
    json.dump(dict(ts=now,gun=gun,q={t:v for t,v in Q.items() if t not in As}),open(os.path.join(OUTD,'q2.json'),'w'),separators=(',',':'))
    json.dump(dict(ts=now,gun=gun,ka=ka,kb=kb,q=Q,pc=PC),open(os.path.join(OUTD,'durum.json'),'w'),separators=(',',':'))
    print(f'fiyat: ana liste bu turda {min(nA,len(A))}/{len(A)} · tüm piyasa bu turda {nB}/{len(B)} · toplam {len(Q)} sembol · {round(time.time()-T0)} sn')
