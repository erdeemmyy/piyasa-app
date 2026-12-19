"""Çoklu zaman dilimi mum verisi: her sembol için docs/data/mtf/<T>.json
   m15: 15 dakikalık (son 10 gün) · h1: 1 saatlik (60 gün) · h4: 4 saatlik (60 gün) · d: günlük (2 yıl) · w: haftalık (10 yıl) · mo: aylık (20 yıl)
   Her mum: [unix saniye, açılış, yüksek, düşük, kapanış, hacim]. Günlük ve üstü mumlarda zaman, günün UTC gece yarısıdır."""
import os, sys, json, pickle, warnings
import pandas as pd
warnings.filterwarnings('ignore')
import trade_engine as TE, tf_an, math
OUT=os.path.join(sys.argv[1] if len(sys.argv)>1 else '../docs/data','mtf'); os.makedirs(OUT,exist_ok=True)
ONLY=[x for x in os.environ.get('MTF_ONLY','').split(',') if x]

def rows(d,intra,n):
    d=d.dropna(subset=['Close']).iloc[-n:]; out=[]
    for i,x in zip(d.index,d[['Open','High','Low','Close','Volume']].values):
        ts=int(i.timestamp()) if intra else int(pd.Timestamp(i.date()).timestamp())
        sig=lambda v:float('%.5g'%v) if v<1 else round(float(v),2 if v>=100 else 4)
        out.append([ts,sig(x[0]),sig(x[1]),sig(x[2]),sig(x[3]),int(x[4]) if x[4]==x[4] else 0])
    return out

def batch(T,**kw):
    import yfinance as yf
    R={}
    for i in range(0,len(T),60):
        try: x=yf.download(T[i:i+60],auto_adjust=True,group_by='ticker',progress=False,threads=True,**kw)
        except Exception as e: print('  mtf indirme hatası',kw.get('interval'),type(e).__name__); continue
        for t in T[i:i+60]:
            try:
                d=x[t][['Open','High','Low','Close','Volume']].dropna(subset=['Close'])
                if len(d)>5: R[t]=d
            except Exception: pass
    return R

D=pd.read_pickle('wl_daily.pkl'); D1=pd.read_pickle('wl_1h.pkl') if os.path.exists('wl_1h.pkl') else {}
T=sorted(ONLY or set(D)|set(D1))
M15=batch(T,period='10d',interval='15m',prepost=False); W=batch(T,period='10y',interval='1wk'); MO=batch(T,period='20y',interval='1mo')
def _cl(o):
    if isinstance(o,dict): return {str(k):_cl(v) for k,v in o.items()}
    if isinstance(o,(list,tuple)): return [_cl(v) for v in o]
    if isinstance(o,float) or hasattr(o,'dtype'):
        try:
            x=float(o); return None if (math.isnan(x) or math.isinf(x)) else (int(x) if hasattr(o,'dtype') and 'int' in str(o.dtype) else round(x,4))
        except Exception: return bool(o)
    return o
def _an(o,tf,df):
    try:
        a=tf_an.analiz(df,tf)
        if a: o.setdefault('an',{})[tf]=_cl(a)
    except Exception: pass
def _tsi(o,k,df,n):                                    # 19 Ara (erdem: "hepsine uygula"): gün içi grafikte de formasyon çizimleri (sınanmamış bilgi)
    try:
        import ts_formasyon
        x=ts_formasyon.uygulama_i(None,df.dropna(subset=['Close']).iloc[-n:])
        if x: o['ts_'+k]=_cl(x)
    except Exception as e: print('  gün içi formasyon hatası',k,type(e).__name__)
n=0
for t in T:
    o={}
    try:
        if t in M15: o['m15']=rows(M15[t],True,400); _an(o,'m15',M15[t]); _tsi(o,'m15',M15[t],400)
        if t in D1:
            o['h1']=rows(D1[t],True,500); _an(o,'h1',D1[t]); _tsi(o,'h1',D1[t],500)
            try: h4=TE.to4h(D1[t]); o['h4']=rows(h4,True,300); _an(o,'h4',h4); _tsi(o,'h4',h4,300)
            except Exception: pass
        if t in D: o['d']=rows(D[t],False,520); _an(o,'d',D[t])
        if t in W: o['w']=rows(W[t],False,530); _an(o,'w',W[t])
        if t in W:                                         # 19 Ara: haftalık grafikte formasyon çizimleri (sınanmamış bilgi; al-sat kuralı değil)
            try:
                import ts_formasyon
                tw=ts_formasyon.uygulama_h(t,W[t].iloc[-530:])
                if tw: o['ts_w']=_cl(tw)
            except Exception as e: print('  haftalık formasyon hatası',t,type(e).__name__)
        if t in MO: o['mo']=rows(MO[t],False,250); _an(o,'mo',MO[t])
        if t in MO:                                        # 19 Ara: aylık grafikte formasyon çizimleri (sınanmamış bilgi)
            try:
                import ts_formasyon
                ta=ts_formasyon.uygulama_a(t,MO[t].iloc[-250:])
                if ta: o['ts_mo']=_cl(ta)
            except Exception as e: print('  aylık formasyon hatası',t,type(e).__name__)
        if o: json.dump(o,open(os.path.join(OUT,t+'.json'),'w'),separators=(',',':')); n+=1
    except Exception as e: print('  mtf hatası',t,type(e).__name__)
print('çoklu zaman dilimi:',n,'sembol')
