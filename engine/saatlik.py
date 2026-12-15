"""Seans içi saatlik günlük-pencere taraması (Motor-ABD, 14 Ara 2026; kullanıcı kararı: saatlik mum kapanışında kırılım olunca AL).
Kural (sinama_abd/gunluk_sinama.py): günlük pencere AL'ı yalnız SPY 200 günlük ortalamanın altındayken; kurulum kapanan saatlik mumda
çıkınca o kapanıştan AL, 10 işlem günü takip. SPY ortalamanın üstündeyse tarama hiçbir şey yazmadan biter.
Kurulum motoru ve filtreler gece analiziyle aynı: TE.setup(1s, yön 4s, R/Ö 1,5), yalnız LONG, 'Tetik bekliyor' yok, orta/zayıf bant yok,
stop ≥ %2,7, H2 ≥ %5, oynaklık ≥ %2 ve (beta ≥ 1 ya da ATR ≥ %3,5).
Eksik veri koruması: evrenin %90'ından azı inerse o tur karar üretmez (yanlış ya da kaçan AL olmasın), bir sonraki tur tamamlar.
Çıktı: <out>/saatlik.json = {ts, spy200_alti, durum, al: [kayıt...]} — gün içi AL kayıtları (o günün hepsi, önceki turlar dahil).
Gece analizi bu dosyayı takip defterine ekler (takip.saatlik_ekle).
Kullanım: python saatlik.py <out> [onceki.json]   ·   SAATLIK_ZORLA=1: saat ve SPY şartını atla (deneme)."""
import os, sys, json, time, warnings, datetime as dt
import pandas as pd
warnings.filterwarnings('ignore')
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import trade_engine as TE
from abd_liste import _beklenti, BEKLENTI0, MIN_STOP_GUNLUK, MIN_HEDEF, MIN_ATR, MIN_BETA, HIZLI_ATR
from tutma import bitis
OUT=sys.argv[1] if len(sys.argv)>1 else 'out'; ONCEKI=sys.argv[2] if len(sys.argv)>2 else None
ZORLA=os.environ.get('SAATLIK_ZORLA')=='1'; ESIK=0.9

def evren():
    from wl_list import WL, SCAN
    from etf_map import ETF_UNIV
    return [t for t in dict.fromkeys(WL+SCAN) if t not in ETF_UNIV and t not in ('GLD','DRAM','NASA','ARKK','ARKG')]

def indir(T,period,interval,parca=60):
    import yfinance as yf
    D={}
    for i in range(0,len(T),parca):
        for deneme in range(2):
            try:
                x=yf.download(T[i:i+parca],period=period,interval=interval,auto_adjust=True,group_by='ticker',progress=False,threads=True,prepost=False); break
            except Exception as e: print('hata',e); x=None; time.sleep(5)
        if x is None: continue
        for t in T[i:i+parca]:
            try:
                d=x[t][['Open','High','Low','Close','Volume']].dropna(subset=['Close'])
                if len(d): D[t]=d
            except Exception: pass
    return D

def kapanmis(h,simdi):
    """Henüz kapanmamış (oluşmakta olan) saatlik mumu at."""
    if h.index.tz is None: h.index=h.index.tz_localize('UTC')
    h=h.tz_convert('America/New_York')
    son_bitis=h.index+pd.Timedelta(minutes=60)
    son_bitis=son_bitis.where(~((h.index.hour==15)&(h.index.minute==30)),h.index+pd.Timedelta(minutes=30))   # son mum 15:30-16:00
    return h[son_bitis<=simdi]

def yaz(o):
    os.makedirs(OUT,exist_ok=True); json.dump(o,open(os.path.join(OUT,'saatlik.json'),'w'),ensure_ascii=False,separators=(',',':'))

def main():
    simdi=pd.Timestamp.now(tz='America/New_York'); bugun=str(simdi.date())
    onceki={}
    try:
        onceki=json.load(open(ONCEKI)) if ONCEKI else {}
        if onceki.get('gun')!=bugun: onceki={}
    except Exception: onceki={}
    AL=list(onceki.get('al') or [])
    taban=dict(ts=int(time.time()),gun=bugun,al=AL)
    if not ZORLA and (simdi.weekday()>=5 or not (dt.time(10,30)<=simdi.time()<=dt.time(16,15))):
        print('seans dışı',simdi); yaz(dict(taban,durum='seans dışı',spy200_alti=onceki.get('spy200_alti'))); return
    T=evren(); DD=indir(T+['SPY'],'1y','1d',100)
    spy=DD.get('SPY')
    if spy is None or len(spy)<200: print('SPY verisi yok'); yaz(dict(taban,durum='veri eksik',spy200_alti=onceki.get('spy200_alti'))); return
    c=spy.Close[spy.index.normalize()<pd.Timestamp(bugun)]          # dünkü kapanışa kadar (gece analiziyle aynı ölçü)
    alti=bool(c.iloc[-1]<=c.iloc[-200:].mean())
    if not alti and not ZORLA:
        print('SPY 200 günlük ortalamanın üstünde: günlük AL kapalı'); yaz(dict(taban,durum='kapalı (SPY 200 üstünde)',spy200_alti=False)); return
    H=indir(T,'60d','60m')
    tam=sum(1 for t in T if t in H and t in DD)/len(T)
    print(f'veri: {len(H)} saatlik, {len(DD)} günlük / {len(T)} ({tam:.0%})')
    if tam<ESIK:
        print('veri eksik: bu tur karar üretilmedi'); yaz(dict(taban,durum=f'veri eksik (%{round(tam*100)}), sonraki turda',spy200_alti=alti)); return
    sp=DD['SPY'].Close.pct_change(); var=set((a['t'],a['sinyal_saat']) for a in AL); yeni=[]
    for t in T:
        if t not in H or t not in DD: continue
        try:
            h1=TE.ind(kapanmis(H[t].copy(),simdi))
            if len(h1)<80 or str(h1.index[-1].date())!=bugun: continue              # bugün kapanmış bir saatlik mum yoksa sinyal yok
            ss=h1.index[-1].strftime('%H:%M')
            if any(a['t']==t for a in AL): continue                                   # gün içinde bir hisseye bir AL
            h4=TE.ind(TE.to4h(h1)); dd=TE.ind(DD[t][DD[t].index.normalize()<pd.Timestamp(bugun)])
            if len(dd)<130: continue
            atrp=float(dd.ATR.iloc[-1]/dd.Close.iloc[-1]*100)
            x=pd.concat([DD[t].Close.pct_change(),sp],axis=1).dropna().iloc[-252:]
            bt=float(x.iloc[:,0].cov(x.iloc[:,1])/x.iloc[:,1].var()) if len(x)>=120 else None
            if atrp<MIN_ATR or not ((bt is not None and bt>=MIN_BETA) or atrp>=HIZLI_ATR): continue
            for s in TE.setup(h1,TE.trend(h4) if len(h4)>=60 else 0,1.5,'1 saatlik'):
                if s['side']!='LONG' or s['type']=='Tetik bekliyor' or s['t2']<s['t1']: continue
                e,b,_=_beklenti(s,h1,dd,atrp,False)
                if b[1] in ('zayıf','orta'): continue
                if abs(s['entry']-s['stop'])/s['entry']<MIN_STOP_GUNLUK or abs(s['t2']/s['entry']-1)<MIN_HEDEF['gunluk']: continue
                if (t,ss) in var: continue
                k=dict(w='gunluk',grp='long',t=t,side='LONG',tip=s['type'],entry=round(s['entry'],4),stop=round(s['stop'],4),t1=round(s['t1'],4),t2=round(s['t2'],4),
                       rr=round(s['rr'],2),puan=int(round(min(100,50+150*(e-BEKLENTI0)+min(s['rr'],4)))),sinyal=bugun,sinyal_saat=ss,acildi=bugun,bitis=bitis(bugun,'gunluk'),
                       ref=round(float(h1.Close.iloc[-1]),4),why=s['why'],saatlik=True)
                yeni.append(k); AL.append(k); break
        except Exception as ex: print('hata',t,type(ex).__name__,ex)
    print('yeni AL:',[(k['t'],k['sinyal_saat']) for k in yeni])
    yaz(dict(taban,al=AL,yeni=[k['t'] for k in yeni],durum='tamam',spy200_alti=alti,kapsam=round(tam,3)))

if __name__=='__main__': main()
