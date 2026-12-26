"""Motor-ABD sınaması 11: kaldıraçlı ETF'ler (kullanıcı, 14 Ara: testere piyasada spota göre daha çok eritir; düşüşten sonra eski yere dönmek için çok daha fazla yükseliş gerekir).
Günlük mumlar, 5 yıl. Evren: etf_map.ETF_UNIV (kaldıraçlı LONG ve ters ETF'ler); dayanak: tek hisse, QQQ/SPY/GLD/SLV/BTC-USD, SOXX (SOXL/SOXS), XBI (LABU/LABD).
1) Erime: her 10 ve 40 işlem günlük dönemde ETF getirisi − kaldıraç × dayanak getirisi; dayanağın verimlilik oranına (ER = |net hareket| / günlük hareketler toplamı) göre:
   testere ER<0,2 · orta · trend ER≥0,4.
2) İşlemler: uygulamadaki gibi ETF'in kendi grafiğinde TE.setup (yalnız LONG, R/Ö ≥ 2, H2 ≥ %10, üst zaman dilimi = haftalık trend), haftada en çok bir kurulum.
   takip2_sinama.izle ile izlenir: haftalık (10 gün, dokunuşla giriş) ve aylık (40 gün, kapanışta AL). Aynı günlerde dayanağın kendi kurulumu da izlenir.
   Seçenekler: hepsi · dayanak ER20 ≥ 0,3 (testerede ETF yok) · dayanakta da LONG kurulum var · dayanak trendi yukarı.
Çıktı: sinama_abd/sonuc_etf.json"""
import os, sys, json, time, datetime as dt, re
import pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); ENG=os.path.dirname(HERE); sys.path.insert(0,ENG); sys.path.insert(0,HERE)
import trade_engine as TE
from etf_map import ETF_UNIV
from takip2_sinama import izle

DAY={'Nasdaq-100':'QQQ','S&P 500':'SPY','Altın':'GLD','Gümüş':'SLV','Bitcoin':'BTC-USD','Yarı iletken':'SOXX','Biyoteknoloji':'XBI'}
def esle():
    out={}
    for e,v in ETF_UNIV.items():
        m=re.match(r'(.+) (-?\d+(?:\.\d+)?)x$',v)
        if not m: continue
        u=DAY.get(m.group(1),m.group(1)); out[e]=(u,float(m.group(2)))
    return out

def indir(T):
    import yfinance as yf
    D={}
    for i in range(0,len(T),50):
        try: x=yf.download(T[i:i+50],period='5y',interval='1d',auto_adjust=True,group_by='ticker',progress=False,threads=True)
        except Exception as ex: print('hata',ex); continue
        for t in T[i:i+50]:
            try:
                d=x[t][['Open','High','Low','Close','Volume']].dropna(subset=['Close'])
                if len(d)>150: D[t]=d
            except Exception: pass
    return D

def er(c,n):
    return (c.diff(n).abs()/c.diff().abs().rolling(n).sum())

def erime(M,D):
    rows=[]
    for e,(u,lev) in M.items():
        if e not in D or u not in D: continue
        x=pd.concat([D[e].Close,D[u].Close],axis=1,join='inner').dropna(); x.columns=['e','u']
        if len(x)<120: continue
        for n in (10,40):
            for i in range(n,len(x),n):
                a,b=x.iloc[i-n],x.iloc[i]; re_=b.e/a.e-1; ru=b.u/a.u-1
                cu=x.u.iloc[i-n:i+1]; d=cu.diff().abs().sum(); E=abs(cu.iloc[-1]-cu.iloc[0])/d if d>0 else 0
                rows.append(dict(e=e,lev=lev,n=n,gun=str(x.index[i].date()),ret=re_,beklenen=lev*ru,fark=re_-lev*ru,er=E))
    return pd.DataFrame(rows)

def islemler(M,D):
    out=[]
    for e,(u,lev) in M.items():
        if e not in D or u not in D: continue
        de=TE.ind(D[e].copy()); du=TE.ind(D[u].copy())
        wk=TE.ind(D[e].resample('W-FRI').agg({'Open':'first','High':'max','Low':'min','Close':'last','Volume':'sum'}).dropna())
        wku=TE.ind(D[u].resample('W-FRI').agg({'Open':'first','High':'max','Low':'min','Close':'last','Volume':'sum'}).dropna())
        eru=er(du.Close,20); son=None
        for i in range(120,len(de)):
            g=de.index[i]
            if son is not None and (g-son).days<7: continue
            w_=wk[wk.index<g]
            if len(w_)<30: continue
            S=[s for s in TE.setup(de.iloc[:i+1],TE.trend(w_),2.0,'etf') if s['side']=='LONG' and s['t2']>=s['t1'] and s['t2']/s['entry']-1>=0.10]
            if not S: continue
            s=S[0]; son=g
            ju=du.index.searchsorted(g,side='right')-1
            if ju<120: continue
            su=du.iloc[:ju+1]; wu=wku[wku.index<g]
            Su=[x for x in TE.setup(su,TE.trend(wu) if len(wu)>=30 else 0,2.0,'d') if x['side']=='LONG']
            k=dict(t=e,u=u,lev=lev,gun=str(g.date()),yil=g.year,tip=s['type'],entry=s['entry'],stop_px=s['stop'],t1=s['t1'],t2=s['t2'],ref=float(de.Close.iloc[i]),
                   er20=float(eru.iloc[ju]) if pd.notna(eru.iloc[ju]) else None,u_kurulum=bool(Su),u_trend=int(TE.trend(su)))
            for w in ('haftalik','aylik'):
                kk=dict(k,w=w); v=izle(kk,D[e],'dokun' if w=='haftalik' else 'hemen')
                k['R_'+w]=None if v is None else v['R']
                if Su:
                    x=Su[0]; ku=dict(w=w,gun=k['gun'],tip=x['type'],entry=x['entry'],stop_px=x['stop'],t1=x['t1'],t2=x['t2'],ref=float(su.Close.iloc[-1]))
                    vu=izle(ku,D[u],'dokun' if w=='haftalik' else 'hemen'); k['Ru_'+w]=None if vu is None else vu['R']
            out.append(k)
    return pd.DataFrame(out)

def oz(s,sinir='2025-01-01',gun=None):
    s=s.dropna()
    if not len(s): return None
    o=dict(n=int(len(s)),R=round(float(s.mean()),3),kazan=round(float((s>0).mean()),3))
    if gun is not None:
        g=gun.loc[s.index]; o['d1']=round(float(s[g<sinir].mean()),3) if (g<sinir).any() else None; o['d2']=round(float(s[g>=sinir].mean()),3) if (g>=sinir).any() else None
    return o

if __name__=='__main__':
    t0=time.time(); M=esle(); T=sorted(set(M)|{u for u,_ in M.values()}); D=indir(T)
    print(len(M),'ETF',len(D),'sembol')
    S=dict(tarih=str(dt.date.today()),etf=len([e for e in M if e in D]))
    E=erime(M,D); E.to_csv(os.path.join(HERE,'etf_erime.csv.gz'),index=False)
    E['kova']=pd.cut(E.er,[-1,0.2,0.4,2],labels=['testere','orta','trend'])
    S['erime']={f'{n}g':{str(k):dict(n=int(len(g)),fark_ort=round(float(g.fark.mean()),4),fark_medyan=round(float(g.fark.median()),4)) for k,g in E[E.n==n].groupby('kova',observed=True)} for n in (10,40)}
    S['erime_2x']={f'{n}g':{str(k):round(float(g.fark.median()),4) for k,g in E[(E.n==n)&(E.lev.abs()==2)].groupby('kova',observed=True)} for n in (10,40)}
    S['erime_ters']={f'{n}g':{str(k):round(float(g.fark.median()),4) for k,g in E[(E.n==n)&(E.lev<0)].groupby('kova',observed=True)} for n in (10,40)}
    X=islemler(M,D); X.to_csv(os.path.join(HERE,'etf_islemler.csv.gz'),index=False)
    for w in ('haftalik','aylik'):
        c='R_'+w; g=X.gun
        S[w]=dict(hepsi=oz(X[c],gun=g),testere_yok=oz(X[X.er20>=0.3][c],gun=g),testere=oz(X[X.er20<0.2][c],gun=g),
                  dayanak_kurulum=oz(X[X.u_kurulum][c],gun=g),dayanak_trend=oz(X[X.u_trend>0][c],gun=g),dayanak_trend_degil=oz(X[X.u_trend<=0][c],gun=g),
                  ayni_gun_dayanak_islemi=oz(X['Ru_'+w],gun=g) if 'Ru_'+w in X else None,ayni_gun_etf_islemi=oz(X[X['Ru_'+w].notna()][c],gun=g) if 'Ru_'+w in X else None,
                  ters_etf=oz(X[X.lev<0][c],gun=g),uzun_etf=oz(X[X.lev>0][c],gun=g))
    S['sure_sn']=round(time.time()-t0)
    json.dump(S,open(os.path.join(HERE,'sonuc_etf.json'),'w'),ensure_ascii=False,indent=1,default=str); print(json.dumps(S,ensure_ascii=False,indent=1,default=str))
