"""Dinamik teknik puan (endeks + sektör ETF'leri). Piyasa yönü algoritmasından (phantom_direction) bağımsızdır; onun durumunu değiştirmez.

Her teknik gösterge +1 (olumlu) / 0 / −1 (olumsuz) işaret verir:
  yapı (tepe–dip dizilimi), yükselen/alçalan trend çizgisi, ADX yönü, fiyat–50 günlük ort., fiyat–200 günlük ort.,
  50–200 kesişimi, RSI 50 çizgisi, RSI aşırı bölge, MACD, destek/direnç yakınlığı, teyitli formasyon, oluşan formasyon.
Ağırlık = göstergenin işareti ile SONRAKİ 3 AYIN getirisi arasındaki korelasyon; son PENCERE ayın, sonucu kesinleşmiş
ay sonu gözlemlerinden (12 varlık birlikte) hesaplanır. Her çalışmada baştan hesaplandığı için, bir gösterge tutmaya
başladıkça ağırlığı kendiliğinden artar, tutmamaya başladıkça azalır; ters çalışan göstergenin ağırlığı eksiye döner.
Puan = Σ ağırlık×işaret / Σ|ağırlık| × 100  (−100…+100)."""
import re, json, os, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore')
import hb_ta, patterns2
KEYS=['yapi','cizgi_yuk','cizgi_alc','adx','ma50','ma200','kesisim','rsi50','rsi_asiri','macd','destek_direnc','formasyon','formasyon_olusan']
AD={'yapi':'Trend yapısı (tepe–dip dizilimi)','cizgi_yuk':'Yükselen trend çizgisi','cizgi_alc':'Alçalan trend çizgisi','adx':'ADX yönü','ma50':'Fiyat – 50 günlük ortalama','ma200':'Fiyat – 200 günlük ortalama',
    'kesisim':'50 – 200 günlük ortalama kesişimi','rsi50':'RSI 50 çizgisi','rsi_asiri':'RSI aşırı alım / satım','macd':'MACD','destek_direnc':'Destek / direnç yakınlığı','formasyon':'Teyitli formasyon','formasyon_olusan':'Oluşan formasyon'}
HOR=63; PENCERE=60; MIN_GOZLEM=150; SR_YAKIN=0.02
_num=lambda s:float(s.replace('.','').replace(',','.')) if s.count(',')==1 else float(s)

def isaretler(df):
    """Bir varlığın son günü için gösterge işaretleri ve açıklamaları."""
    df=df.dropna(subset=['Close']).iloc[-520:]; c=df.Close; px=float(c.iloc[-1]); S={}; T={}
    fm=lambda i:i.strftime('%Y-%m-%d')
    hb=hb_ta.analyze(df,fm,'günlük'); I=hb['info']; st=I['struct']
    S['yapi']=1 if st=='up' else -1 if st=='dn' else 0; T['yapi']='yükselen tepe ve dipler' if st=='up' else 'alçalan tepe ve dipler' if st=='dn' else 'belirgin yön yok'
    u,d=I.get('tl_up'),I.get('tl_dn')
    S['cizgi_yuk']=1 if u and not u['broken'] else 0; T['cizgi_yuk']='korunuyor' if S['cizgi_yuk'] else 'yok ya da kırıldı'
    S['cizgi_alc']=-1 if d and not d['broken'] else 0; T['cizgi_alc']='aşılamadı' if S['cizgi_alc'] else 'yok ya da aşıldı'
    S['adx']=(1 if I['pdi']>I['mdi'] else -1) if I['adx']>=25 else 0; T['adx']='ADX %.0f, %s'%(I['adx'],('yön yukarı' if I['pdi']>I['mdi'] else 'yön aşağı') if I['adx']>=25 else 'trend zayıf')
    s50=float(c.rolling(50).mean().iloc[-1]); s200=float(c.rolling(200).mean().iloc[-1]) if len(c)>=200 else np.nan
    S['ma50']=1 if px>s50 else -1; T['ma50']='fiyat %+.1f%% %s'%((px/s50-1)*100,'üstünde' if px>s50 else 'altında')
    if s200==s200:
        S['ma200']=1 if px>s200 else -1; T['ma200']='fiyat %+.1f%% %s'%((px/s200-1)*100,'üstünde' if px>s200 else 'altında')
        S['kesisim']=1 if s50>s200 else -1; T['kesisim']='50 günlük, 200 günlüğün '+('üstünde' if s50>s200 else 'altında')
    else: S['ma200']=S['kesisim']=0; T['ma200']=T['kesisim']='veri yetersiz'
    r=float(hb_ta._rsi(c).iloc[-1])
    S['rsi50']=1 if r>=50 else -1; T['rsi50']='RSI %.0f'%r
    S['rsi_asiri']=1 if r<=30 else -1 if r>=70 else 0; T['rsi_asiri']='aşırı satım' if r<=30 else 'aşırı alım' if r>=70 else 'aşırı bölgede değil'
    m=c.ewm(span=12,adjust=False).mean()-c.ewm(span=26,adjust=False).mean(); h=float((m-m.ewm(span=9,adjust=False).mean()).iloc[-1])
    S['macd']=1 if h>0 else -1; T['macd']='sinyal çizgisinin '+('üstünde' if h>0 else 'altında')
    sup=[_num(x) for t in hb['texts'] for x in re.findall(r'^Destek ([\d.,]+?)[ .,]*\(',t)]; res=[_num(x) for t in hb['texts'] for x in re.findall(r'^Direnç ([\d.,]+?)[ .,]*\(',t)]
    ns=max([s for s in sup if s<=px],default=None); nr=min([x for x in res if x>=px],default=None)
    ds=(px/ns-1) if ns else 9; dr=(nr/px-1) if nr else 9
    S['destek_direnc']=1 if ds<=SR_YAKIN and ds<dr else -1 if dr<=SR_YAKIN and dr<=ds else 0
    T['destek_direnc']=('desteğe yakın (%.2f)'%ns if S['destek_direnc']==1 else 'dirence yakın (%.2f)'%nr if S['destek_direnc']==-1 else 'yakında seviye yok')+((' · destek %.2f'%ns) if ns and S['destek_direnc']!=1 else '')+((' · direnç %.2f'%nr) if nr and S['destek_direnc']!=-1 else '')
    S['formasyon']=S['formasyon_olusan']=0; T['formasyon']=T['formasyon_olusan']='yok'
    try:
        p2=patterns2.analyze(df,fm)
        for q in (p2 or {}).get('pats',[]):
            k='formasyon' if q['state']=='teyitli' else 'formasyon_olusan' if q['state']=='oluşuyor' else None
            if k and S[k]==0: S[k]=1 if q['bull'] else -1; T[k]='%s (%s)'%(q['name'],'yükseliş yönlü' if q['bull'] else 'düşüş yönlü')
    except Exception: pass
    return S,T,dict(rsi=round(r,1),adx=I['adx'],destek=ns,direnc=nr)

def gecmis(X):
    """Her varlık için ay sonu gösterge işaretleri + sonraki HOR günün getirisi (gerçekleşmişse)."""
    rows=[]
    for t,d in X.items():
        d=d.dropna(subset=['Close']); c=d.Close.values
        me=d.groupby([d.index.year,d.index.month]).tail(1).index
        for m in me[:-1] if len(me) and me[-1]==d.index[-1] else me:
            i=d.index.get_loc(m)
            if i<260: continue
            try: S,_,_=isaretler(d.iloc[max(0,i-520):i+1])
            except Exception: continue
            rows.append(dict(t=t,d=m,son=d.index[i+HOR] if i+HOR<len(d) else pd.NaT,f=c[i+HOR]/c[i]-1 if i+HOR<len(d) else np.nan,**S))
    return pd.DataFrame(rows)

def agirliklar(H,when,pencere=PENCERE):
    """when günü itibarıyla sonucu kesinleşmiş, son `pencere` aydaki gözlemlerden gösterge ağırlıkları (korelasyon) ve isabet oranları."""
    if H is None or not len(H): return {},{},0
    b=H[(H.son<=when)&(H.d>when-pd.DateOffset(months=pencere))].dropna(subset=['f'])
    if len(b)<MIN_GOZLEM: return {},{},len(b)
    f=b.f-b.f.mean()      # ortalamadan arındırılmış getiri
    W={}; HIT={}
    for k in KEYS:
        s=b[k]; a=s!=0
        if a.sum()<30 or s.std()==0: W[k]=0.0; HIT[k]=None; continue
        c=np.corrcoef(s,f)[0,1]; W[k]=0.0 if c!=c else float(c)
        HIT[k]=dict(n=int(a.sum()),isabet=float((np.sign(f[a])==s[a]).mean()))
    return W,HIT,len(b)

def puan(S,W):
    tot=sum(abs(W.get(k,0)) for k in KEYS)
    if tot<=0: return None
    return float(100*sum(W.get(k,0)*S.get(k,0) for k in KEYS)/tot)

def indir(syms,start='2003-01-01'):
    import yfinance as yf
    x=yf.download(list(syms),start=start,interval='1d',auto_adjust=True,group_by='ticker',progress=False,threads=True); X={}
    for t in syms:
        try:
            d=x[t].dropna(subset=['Close'])
            if d.index.tz is not None: d.index=d.index.tz_localize(None)
            if len(d)>=300: X[t]=d
        except Exception: pass
    return X

ESIK=25
def etiket(p): return None if p is None else 'YUKARI' if p>=ESIK else 'AŞAĞI' if p<=-ESIK else 'YATAY'

def sinama(H):
    """Yürüyen sınama: her ay sonunda ağırlıklar yalnızca o güne kadar sonucu kesinleşmiş gözlemlerden hesaplanır, puan sonraki 3 ayla kıyaslanır."""
    rows=[]
    for d in sorted(H.d.unique()):
        W,_,_=agirliklar(H,pd.Timestamp(d))
        if not W: continue
        for _,r in H[H.d==d].iterrows():
            p=puan(r,W)
            if p is not None and r.f==r.f: rows.append((d,etiket(p),p,r.f))
    if len(rows)<200: return None
    B=pd.DataFrame(rows,columns=['d','e','p','f']); out=dict(n=int(len(B)),bas=str(B.d.min())[:4],kor=float(B.p.corr(B.f,method='spearman')))
    for e in ('YUKARI','YATAY','AŞAĞI'):
        b=B[B.e==e]; out[e]=dict(n=int(len(b)),ort=float(b.f.mean()),art=float((b.f>0).mean())) if len(b)>=20 else None
    return out

def hepsi(syms,X=None):
    """Tüm varlıklar için bugünkü dinamik teknik puan + model özeti."""
    X=indir(syms) if X is None else X
    if not X: return {},None
    H=gecmis(X); son=max(d.index[-1] for d in X.values())
    W,HIT,n=agirliklar(H,son); W0,_,_=agirliklar(H,son-pd.DateOffset(months=12))
    tot=sum(abs(v) for v in W.values()) or None; out={}
    for t,d in X.items():
        try: S,T,ek=isaretler(d)
        except Exception: continue
        p=puan(S,W) if W else None
        out[t]=dict(puan=None if p is None else round(p),etiket=etiket(p),rsi=ek['rsi'],adx=ek['adx'],destek=ek['destek'],direnc=ek['direnc'],
            maddeler=[dict(k=k,ad=AD[k],i=S[k],t=T[k],w=round(W.get(k,0),3),katki=round(100*W.get(k,0)*S[k]/tot,1) if tot else 0) for k in KEYS])
    model=dict(pencere_ay=PENCERE,ufuk_gun=HOR,gozlem=n,esik=ESIK,tarih=str(son.date()),
        agirlik=[dict(k=k,ad=AD[k],w=round(W.get(k,0),3),w_1yil_once=round(W0.get(k,0),3) if W0 else None,isabet=(HIT.get(k) or {}).get('isabet'),n=(HIT.get(k) or {}).get('n')) for k in KEYS] if W else [],
        sinama=sinama(H) if W else None)
    return out,model
