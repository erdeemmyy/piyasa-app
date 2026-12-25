"""Kırılım denetimi (25 Ara, erdem: "Bazı al dediklerinde tam kırılım göremiyorum hacimli", "iğne atmış").
Takipteki LONG kayıtlarını (girdi/takip_canli_20261225.json = main engine/takip.json, 25 Ara) sinyal günündeki mumla yeniden ölçer:
kapanış kırılan seviyenin kaç ATR üstünde, üst fitil payı, kapanışın mum içindeki yeri, hacim / 20 g ort., kırılım mumu ile AL mumu
arası gün, sonraki 5 seansta seviyenin altına kapanış. Kural yeniden üretilir (abd_liste.kurulum_sec / formasyon_kurulumu) ve kayıttaki
tiple karşılaştırılır. Kırılım kuralı (3c436f1) 19 Ara'da canlıya girdi: sinyal < 2026-12-21 kayıtlar 'eski kural'. Yalnız ölçüm; kural değişmez.
Çıktı: kirilim_denetim.json"""
import os, sys, json, datetime as dt
import numpy as np, pandas as pd, yfinance as yf
HERE=os.path.dirname(os.path.abspath(__file__)); ENG=os.path.dirname(HERE); sys.path.insert(0,ENG)
import trade_engine as TE, abd_liste as AL
K=json.load(open(os.path.join(HERE,'girdi','takip_canli_20261225.json')))['kayit']
K=[k for k in K if k.get('side')=='LONG' and k.get('sinyal') and k.get('durum') not in ('bekliyor','tetiklenmedi','iptal')]
T=sorted({k['t'] for k in K})
D={}
for i in range(0,len(T),50):
    x=yf.download(T[i:i+50],period='2y',interval='1d',auto_adjust=True,group_by='ticker',progress=False,threads=True)
    for t in T[i:i+50]:
        try:
            d=(x[t] if isinstance(x.columns,pd.MultiIndex) else x).dropna(subset=['Close'])
            if len(d)>120: D[t]=d
        except Exception: pass
print('fiyat',len(D),'/',len(T))
def mum(df,i):
    o,h,l,c=(float(df[k].iloc[i]) for k in ('Open','High','Low','Close')); r=h-l
    return dict(tarih=str(df.index[i].date()),acilis=round(o,4),yuksek=round(h,4),dusuk=round(l,4),kapanis=round(c,4),
                ust_fitil=round((h-max(o,c))/r,3) if r>0 else None,kapanis_yeri=round((c-l)/r,3) if r>0 else None,
                hacim_kat=round(float(df.Volume.iloc[i])/float(df.VMA.iloc[i]),2) if df.VMA.iloc[i]>0 else None,atr=round(float(df.ATR.iloc[i]),4))
out=[]
for k in K:
    t=k['t']; r=dict(t=t,w=k['w'],tip=k.get('tip'),src=k.get('src'),sinyal=k['sinyal'],durum=k.get('durum'),arsiv=bool(k.get('arsiv')),
                    giris=k.get('giris'),R=k.get('R'),eski_kural=k['sinyal']<'2026-12-21')
    if t not in D: r['hata']='fiyat yok'; out.append(r); continue
    full=TE.ind(D[t]); idx=full.index[full.index.date<=dt.date.fromisoformat(k['sinyal'])]
    if not len(idx) or str(idx[-1].date())!=k['sinyal']: r['hata']='sinyal günü fiyatı yok'; out.append(r); continue
    n=full.index.get_loc(idx[-1]); df=full.iloc[:n+1]; a=float(df.ATR.iloc[-1]); c=float(df.Close.iloc[-1])
    r['al_mumu']=mum(df,-1)
    if k.get('giris') and abs(float(k['giris'])-c)/c>0.02: r['fiyat_farki']=round(float(k['giris'])/c-1,4)   # Yahoo düzeltmesi / farklı veri
    hi20=float(df.High.iloc[-21:-1].max()); r['zirve20']=round(hi20,4); r['zirve20_ust_atr']=round((c-hi20)/a,2)
    seviye=None; kir_i=n
    # kuralı yeniden üret
    try:
        wk=TE.ind(df.resample('W-FRI').agg({'Open':'first','High':'max','Low':'min','Close':'last','Volume':'sum'}).dropna()); ks=AL.kurulum_sec(df,TE.trend(wk),2.0,'günlük'); lg=[s for s in ks if s['side']=='LONG']; r['yeniden']=dict(tip=lg[0]['type'],kirilim=AL.kirilim_mi(lg[0]),why=lg[0]['why']) if lg else None
    except Exception as e: r['yeniden']=dict(hata=type(e).__name__)
    if k.get('tip')=='Formasyon kırılımı':
        try:
            f=AL.formasyon_kurulumu(df)
            if f:
                F=f[0]['formasyon']; r['formasyon']=F; seviye=float(F['seviye']); kir_i=full.index.get_loc(pd.Timestamp(F['gun']))
                r['kirilim_mumu']=mum(full,kir_i); r['kirilimdan_al_gun']=int(n-kir_i)
                r['seviye_ust_atr_kirilim']=round((float(full.Close.iloc[kir_i])-seviye)/float(full.ATR.iloc[kir_i]),2)
            else: r['formasyon']=None
        except Exception as e: r['formasyon']=dict(hata=type(e).__name__)
    elif k.get('tip')=='Kırılım': seviye=hi20
    elif k.get('tip')=='Tepe kırılımı':
        tp=AL.tepe_kirilimi(df)
        if tp:
            import re; m=re.search(r'\(([\d,\.]+)\)',tp['why']); seviye=float(m.group(1).replace(',','')) if m else None
    if seviye is not None:
        r['seviye']=round(seviye,4); r['seviye_ust_atr']=round((c-seviye)/a,2)
        son=full.Close.iloc[n+1:n+6]; r['sonraki_5_kapanis']=[round(float(v),4) for v in son]
        r['seviye_alti_kapanis_5g']=bool((son<seviye).any()) if len(son) else None
        r['son_kapanis']=round(float(full.Close.iloc[-1]),4); r['son_tarih']=str(full.index[-1].date())
    out.append(r)
yeni=[r for r in out if not r['eski_kural'] and 'al_mumu' in r]
def oz(L):
    q=lambda f:[f(r) for r in L if f(r) is not None]
    hk=q(lambda r:r['al_mumu']['hacim_kat']); uf=q(lambda r:r['al_mumu']['ust_fitil']); sa=q(lambda r:r.get('seviye_ust_atr'))
    return dict(n=len(L),hacim_kat_medyan=float(np.median(hk)) if hk else None,hacim_13_alti=sum(1 for v in hk if v<1.3),
                ust_fitil_medyan=float(np.median(uf)) if uf else None,ust_fitil_05_ustu=sum(1 for v in uf if v>=0.5),
                seviye_ust_atr_medyan=float(np.median(sa)) if sa else None,seviye_ust_025atr_alti=sum(1 for v in sa if v<0.25),
                geri_dondu_5g=sum(1 for r in L if r.get('seviye_alti_kapanis_5g')))
ozet={tip:oz([r for r in yeni if r['tip']==tip]) for tip in sorted({r['tip'] for r in yeni})}
ozet['eski_kural_tum']=oz([r for r in out if r['eski_kural'] and 'al_mumu' in r])
json.dump(dict(olusturma=str(dt.datetime.utcnow()),ozet=ozet,kayit=out),open(os.path.join(HERE,'kirilim_denetim.json'),'w'),ensure_ascii=False,indent=1,default=str)
print(json.dumps(ozet,ensure_ascii=False,indent=1))
for r in yeni: print(r['t'],r['w'],r['tip'],r['sinyal'],r['al_mumu'],r.get('seviye_ust_atr'),r.get('kirilimdan_al_gun'),(r.get('kirilim_mumu') or {}).get('hacim_kat'),r.get('seviye_alti_kapanis_5g'),(r.get('yeniden') or {}).get('tip'))
