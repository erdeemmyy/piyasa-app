"""Hafif fiyat tazeleyici (ayrı iş akışı: .github/workflows/fiyat.yml, 5 dakikada bir).
Analiz yapmaz; yalnızca son fiyatları (seans öncesi / sonrası dahil) çeker. Sonuç deponun "fiyat" dalına yazılır; uygulama oradan dakikada bir okur.
Çıktı: q1.json (ana liste), q2.json (tüm piyasa), durum.json (bir sonraki tur için durum).
  {"ts": <epoch>, "q": {"AAPL": [normal seans fiyatı, önceki resmi kapanış, zamanı (epoch), (varsa) seans dışı fiyat, onun zamanı], ...}}
Kapsam: ana liste her çalıştırmada; tüm piyasa listesi (all_syms.json) kalan süre yettiği kadar (en çok SURE saniye)."""
import sys, os, json, time, warnings, datetime as dt
from decimal import Decimal, InvalidOperation
import pandas as pd
warnings.filterwarnings('ignore')
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
OUT=sys.argv[1] if len(sys.argv)>1 else 'out'; SURE=float(os.environ.get('FIYAT_SURE','170')); T0=time.time()

# 28 Ara (ChatGPT issue #19): fiyatlar 4 ondalığa yuvarlanınca 0,00002 $ gibi kripto fiyatları 0 oluyordu; 0 fiyat da
# xp/v[0] bölmesinde hata verip turun kalanını kesiyordu. Artık fiyat anlamlı basamakla (8 hane) saklanır, ekranda yuvarlanır;
# geçersiz (0, negatif, NaN, sonsuz) fiyat yazılmaz; oran karşılaştırması Decimal ile ve sıfıra bölmeden yapılır.
ANLAMLI=8
def fy(v):
    """Fiyatı ANLAMLI basamakla döndürür (JSON sayısı). Geçersizse None. Ör. 0.0000213456789 → 2.1345679e-05, 412.3456789 → 412.34568."""
    try:
        d=Decimal(str(v))
        if not d.is_finite() or d<=0: return None
        return float(format(d,'.%dg'%ANLAMLI))
    except (InvalidOperation, ValueError, TypeError): return None
def gecerli(v): return fy(v) is not None
def oran_icinde(x,ref,alt=Decimal('0.5'),ust=Decimal('2')):
    """alt < x/ref < ust; ref geçersizse False (sıfıra bölme yok)."""
    if not(gecerli(x) and gecerli(ref)): return False
    return alt<Decimal(str(x))/Decimal(str(ref))<ust

def liste():
    from wl_list import WL, SCAN, MACRO
    from etf_map import ETF_UNIV
    A=list(dict.fromkeys(WL+SCAN+MACRO+['QQQ','SPY']+list(ETF_UNIV))); B=[]
    As=set(A)
    try: B=[x['t'] for x in json.load(open(os.path.join(HERE,'all_syms.json'))) if x['t'] not in As]
    except Exception: pass
    if len(B)<1000:                                   # sembol dizini önbelleği yoksa SEC şirket listesi
        try:
            import re
            for v in json.load(open(os.path.join(HERE,'cik_all.json'))).values():
                t=str(v.get('ticker','')).upper().replace('.','-')
                if re.fullmatch(r'[A-Z]{1,5}(-[A-Z])?',t) and t not in As: B.append(t)
            B=list(dict.fromkeys(B))
        except Exception: pass
    return A,B

def ny_gun():
    return str(pd.Timestamp.now(tz='America/New_York').date())

NYC=lambda d,h,m: int(pd.Timestamp(str(d)+f' {h:02d}:{m:02d}',tz='America/New_York').timestamp())

TAZE=set()   # bu turda mum verisinden güncellenen hisseler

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
                        dc=d[t]['Close'].dropna(); PC[t]=[[str(k.date()),fy(x)] for k,x in zip(dc.index,dc.values) if str(k.date())<ny_gun() and gecerli(x)][-4:]   # yalnızca kesinleşmiş günler
                    except Exception: pass
            except Exception: pass
        for t in part:
            if t.endswith('-USD'): continue                             # kripto 7/24 işlem görür: normal seans / resmi kapanış mantığı uymaz, fiyatı gece() toplu uçtan yazar (24 Ara: BTC-USD 22 Ara kapanışında kalmıştı)
            try:
                try: x=m[t]['Close'].dropna()
                except Exception: x=[]
                if not len(x):                                          # bugün hiç işlem yok (ör. seans öncesinde işlem görmemiş): son resmi kapanış yazılır
                    kp=[(g,c) for g,c in (PC.get(t) or []) if g<ny_gun()]
                    if kp and t not in Q: Q[t]=[kp[-1][1],kp[-2][1] if len(kp)>1 else None,NYC(kp[-1][0],16,0)]
                    continue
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
                if not gecerli(ana): continue
                xs=fy(x.iloc[-1]) if dis else None
                Q[t]=[fy(ana),pc,ats]+([xs,int(ix[-1].timestamp())+300] if dis and xs is not None else []); TAZE.add(t)
            except Exception: pass
        n+=len(part)
    return n

def gece(T,Q):
    """Yahoo'nun toplu fiyat ucu (150 sembol / istek; hızlı): eksik hisseleri tamamlar ve seans dışı fiyatı (piyasa öncesi, sonrası, varsa gece) ekler.
    - Q'da olmayan hisse: normal seans fiyatı + önceki kapanış buradan yazılır (mum verisi gelmeyen ya da sırası gelmemiş hisseler).
    - Seans dışı fiyat: pre / post / overnight alanlarından zamanı en yeni olan, normal seans fiyatından yeniyse eklenir.
    Tanı (hisse adı içermez) dosyaya yazılır."""
    import re
    tani=dict(n=0,yeni=0,dis=0,alan=[],durum=[],hata='',sembol_hata=0)
    try:
        from yfinance.data import YfData
        d=YfData(); alan=set(); durum=set(); num=lambda v:isinstance(v,(int,float)) and not isinstance(v,bool) and gecerli(v)
        sn=lambda v:int(v/1000) if v>1e11 else int(v)
        for i in range(0,len(T),150):
            r=d.get('https://query1.finance.yahoo.com/v7/finance/quote',params={'symbols':','.join(T[i:i+150])})
            if r.status_code!=200: tani['hata']=f'http {r.status_code}'; break
            for j in r.json().get('quoteResponse',{}).get('result',[]) or []:
                try:
                    t=j.get('symbol'); durum.add(str(j.get('marketState'))); ks=[k for k in j if k.lower().startswith('overnight')]; alan.update(ks)
                    if not t: continue
                    if t not in TAZE or t not in Q or not gecerli(Q[t][0]):   # geçersiz (ör. eski 0) fiyat da yeniden yazılır; mumdan güncellenmeyenler (tüm piyasa, işlem görmeyenler, ayrı dosyadaki diğer piyasalar) her turda buradan yazılır
                        rp,rt,pc=j.get('regularMarketPrice'),j.get('regularMarketTime'),j.get('regularMarketPreviousClose')
                        if not(num(rp) and num(rt)):
                            if t not in Q or not gecerli(Q[t][0]): Q.pop(t,None); continue
                        else: Q[t]=[fy(rp),fy(pc) if num(pc) else None,sn(rt)]; tani['yeni']+=1
                    v=Q[t]; aday=[]
                    for pk,tk in (('preMarketPrice','preMarketTime'),('postMarketPrice','postMarketTime')):
                        if num(j.get(pk)) and num(j.get(tk)): aday.append((sn(j[tk]),float(j[pk]),0))
                    pk=next((k for k in ks if re.fullmatch(r'overnight\w*Price',k) and num(j[k])),None); tk=next((k for k in ks if re.fullmatch(r'overnight\w*Time',k) and num(j[k])),None)
                    if pk and tk: aday.append((sn(j[tk]),float(j[pk]),1))
                    if not aday: continue
                    zt,xp,gc=max(aday); son=v[4] if len(v)>4 else v[2]
                    if zt>son and oran_icinde(xp,v[0]): Q[t]=v[:3]+[fy(xp),zt]; tani['dis']+=1; tani['n']+=gc
                except Exception: tani['sembol_hata']+=1   # tek sembolün bozuk verisi turun kalanını kesmez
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
    G=gece(A+B,Q)                                     # toplu fiyat ucu: eksikleri ve tüm piyasayı tamamlar, seans dışı fiyatı ekler
    if G.get('hata') and B and nA>=len(A) and time.time()<son-15:   # toplu uç çalışmadıysa tüm piyasa eskisi gibi dilim dilim
        kb%=len(B); nB=cek(B[kb:]+B[:kb],Q,PC,son); kb=(kb+nB)%len(B)
    G['kap']=[len([t for t in A if t in Q]),len(A),len([t for t in B if t in Q]),len(B)]
    now=int(time.time()); As=set(A)
    # diğer piyasalar: BIST (Yahoo'da ~15 dk gecikmeli) ve kripto — yalnızca toplu fiyat ucundan
    try:
        import pazar
        for kod,dosya in (('bist','qb.json'),('kripto','qk.json')):
            try: Lx=json.load(open(os.path.join(HERE,kod+'_syms.json')))
            except Exception: Lx=list(pazar.PAZAR[kod]['evren'])+[pazar.PAZAR[kod]['endeks']]
            Qx={}; Gx=gece(Lx,Qx); json.dump(dict(ts=now,gun=gun,tani=Gx,q=Qx),open(os.path.join(OUTD,dosya),'w'),separators=(',',':')); print(kod,'fiyat:',len(Qx),'/',len(Lx),Gx.get('hata'))
    except Exception as e: print('diğer piyasalar yazılamadı:',type(e).__name__)
    json.dump(dict(ts=now,gun=gun,gece=G,q={t:v for t,v in Q.items() if t in As}),open(os.path.join(OUTD,'q1.json'),'w'),separators=(',',':'))
    json.dump(dict(ts=now,gun=gun,q={t:v for t,v in Q.items() if t not in As}),open(os.path.join(OUTD,'q2.json'),'w'),separators=(',',':'))
    json.dump(dict(ts=now,gun=gun,surum=2,ka=ka,kb=kb,q=Q,pc=PC),open(os.path.join(OUTD,'durum.json'),'w'),separators=(',',':'))
    print('gece:',G); print(f'fiyat: ana liste bu turda {min(nA,len(A))}/{len(A)} · tüm piyasa bu turda {nB}/{len(B)} · toplam {len(Q)} sembol · {round(time.time()-T0)} sn')
