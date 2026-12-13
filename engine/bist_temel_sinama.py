"""BIST'e özgü temel skor sınaması (araştırma; motor çalıştırmaz). Kullanım: python bist_temel_sinama.py
Soru: BIST uzun vade listesinde ABD için yazılmış mutlak eşikli temel skor (wl_fund.fscore; BIST'te hisse sayısı gelmediği için değerleme puanları hep boş)
yerine BIST içinde sıralanan bir "kalite + makul fiyat" skoru daha iyi hisse seçer mi?
Yöntem:
- Veri: engine/fundcache_bist/*.json yıllık tablolar (2022–2025 mali yılları, Yahoo), Yahoo düzeltilmiş günlük fiyatlar, USDTRY.
  Hisse sayısı ve raporlama para birimi TradingView tarayıcısından (bugünkü değer; düzeltilmiş fiyat × bugünkü hisse sayısı = o günün piyasa değeri, bedelsizler dahil).
- Oluşum: her yıl 30 Haziran (önceki mali yılın tablosu Mart–Mayıs'ta açıklanmış olur). Tutma 12 ay, son dönem (Haz 2026 →) yarım.
- Getiri USD bazında, eşit ağırlık. Evren: oluşum günü 20 günlük ortalama işlem hacmi en yüksek %60 (likit) hisse.
- TMS 29 (enflasyon muhasebesi): yıllık büyüme kullanılmaz; yalnız aynı yılın içindeki oranlar (kârlılık, nakit akışı, borç, değerleme) kullanılır.
Skorlar:
- MEVCUT: wl_fund.fscore mantığı yıllık veriyle (büyüme + faaliyet marjı + serbest nakit + net nakit; değerleme puanı BIST'te bugün de boş olduğu için yok).
  Seçim kuralı: skor ≥ 60 ya da (≥ 50 ve büyüme ≥ %20) — uzun vade listesinin bugünkü eşiği.
- BIST_KF: kalite (özkaynak kârlılığı, faaliyet marjı, serbest nakit/varlık, düşük borç/özkaynak) ve değerleme (kazanç getirisi, defter/piyasa, serbest nakit/piyasa değeri)
  ölçülerinin BIST içindeki yüzdelik sıralarının ortalaması (0–100). Seçim: en iyi %20. Eksik ölçü atlanır (bankalarda marj, serbest nakit yok).
- Ayrıca: yalnız kalite, yalnız değerleme; ve her seçim uzun vade listesinin trend şartıyla (fiyat ≥ 0,85 × SMA200).
Önyargılar: evren bugün işlem gören hisseler (borsadan çıkanlar yok); bugünkü hisse sayısı geçmişteki nakit sermaye artırımlarını yok sayar; dönem sayısı az (3,5 yıl)."""
import os, json, glob, math, warnings
import numpy as np, pandas as pd, requests
warnings.filterwarnings('ignore')
HERE=os.path.dirname(os.path.abspath(__file__))
OLUSUM=['2023-06-30','2024-06-28','2025-06-30','2026-06-30']

def tv_bilgi():
    body={'filter':[{'left':'exchange','operation':'equal','right':'BIST'},{'left':'type','operation':'in_range','right':['stock','dr']}],
          'columns':['name','total_shares_outstanding','fundamental_currency_code','sector'],'range':[0,1500],'markets':['turkey']}
    r=requests.post('https://scanner.tradingview.com/turkey/scan',json=body,headers={'User-Agent':'Mozilla/5.0','Origin':'https://www.tradingview.com'},timeout=30); r.raise_for_status()
    return {x['d'][0]+'.IS':dict(sh=x['d'][1],para=x['d'][2] or 'TRY',sek=x['d'][3] or '') for x in r.json()['data']}

def fscore_yillik(y):
    """wl_fund.fscore'un BIST'te bugün fiilen çalışan kısmı (hisse sayısı yok → değerleme puanı yok), yıllık kayıtla."""
    s=0; yoy=y.get('yoy'); om=y.get('om'); fcf=y.get('fcf'); rev=y.get('rev'); cash=y.get('cash'); debt=y.get('debt') or 0
    if yoy is not None: s+=30 if yoy>40 else 24 if yoy>20 else 16 if yoy>10 else 8 if yoy>0 else 0
    if om is not None: s+=20 if om>25 else 15 if om>10 else 10 if om>0 else 0
    if fcf is not None and fcf>0: s+=15+(5 if rev and fcf/rev>0.15 else 0)
    if cash is not None:
        nc=cash-debt
        if nc>0: s+=10
        elif rev and rev>0 and -nc/rev<1: s+=5
    return min(s,100),yoy

def main():
    import yfinance as yf
    TV=tv_bilgi(); print('TradingView bilgi:',len(TV),'hisse · para birimleri:',pd.Series([v['para'] for v in TV.values()]).value_counts().to_dict())
    F={}
    for fn in glob.glob(os.path.join(HERE,'fundcache_bist','*.json')):
        d=json.load(open(fn)); t=os.path.basename(fn)[:-5]
        if d.get('Y') and t in TV: F[t]={y['y'][:4]:y for y in d['Y']}
    T=sorted(F); print('yıllık tablosu olan:',len(T))
    P=yf.download(T+['USDTRY=X'],start='2022-06-01',auto_adjust=True,group_by='ticker',progress=False,threads=True)
    kur=P['USDTRY=X']['Close'].dropna(); kur.index=kur.index.tz_localize(None) if kur.index.tz else kur.index
    C={};V={}
    for t in T:
        try:
            d=P[t].dropna(subset=['Close']); d.index=d.index.tz_localize(None) if d.index.tz else d.index
            if len(d)>250: C[t]=d.Close; V[t]=d.Close*d.Volume
        except Exception: pass
    C=pd.DataFrame(C); V=pd.DataFrame(V); kurd=kur.reindex(C.index).ffill(); U=C.div(kurd,axis=0)
    fxa={}      # mali yıl sonu kuru (USD/EUR raporlayanlar için TL'ye çevirme)
    for yil in ('2022','2023','2024','2025'):
        k=kur[kur.index<=f'{yil}-12-31']; fxa[yil]=float(k.iloc[-1])
    sonuc=[]; kayit=[]
    for i,o in enumerate(OLUSUM):
        o_=C.index[C.index<=o]
        if not len(o_): continue
        o_=o_[-1]; yil=str(int(o[:4])-1); bit=OLUSUM[i+1] if i+1<len(OLUSUM) else str(C.index[-1].date())
        b_=C.index[C.index<=bit][-1]
        if (b_-o_).days<60: continue
        hac=V.loc[:o_].iloc[-20:].mean(); likit=hac[hac.notna()].sort_values(ascending=False); likit=set(likit.index[:int(len(likit)*0.6)])
        rows=[]
        for t in T:
            if t not in C or t not in likit or yil not in F[t]: continue
            p=C[t].loc[:o_].dropna()
            if len(p)<200 or pd.isna(U[t].loc[b_]) or pd.isna(U[t].loc[o_]): continue
            y=F[t][yil]; k=fxa[yil] if TV[t]['para'] in ('USD',) else (fxa[yil]*1.08 if TV[t]['para']=='EUR' else 1.0)
            if TV[t]['para'] not in ('TRY','USD','EUR'): continue
            sh=TV[t]['sh']; mcap=sh*float(p.iloc[-1]) if sh else np.nan
            g=lambda a:(y.get(a)*k if y.get(a) is not None else np.nan)
            ni,eq,ast,fcf,rev,debt=g('ni'),g('equity'),g('assets'),g('fcf'),g('rev'),g('debt')
            fs,yoy=fscore_yillik(y)
            rows.append(dict(t=t,fs=fs,yoy=yoy,sec_mevcut=(fs>=60 or (fs>=50 and yoy is not None and yoy>=20)),
                roe=ni/eq if eq and eq>0 else np.nan,om=y.get('om') if y.get('om') is not None else np.nan,fcfa=fcf/ast if ast and ast>0 else np.nan,de=-(debt/eq) if eq and eq>0 and debt==debt else np.nan,
                ey=ni/mcap if mcap==mcap and mcap>0 else np.nan,bp=eq/mcap if mcap==mcap and mcap>0 and eq==eq else np.nan,fy=fcf/mcap if mcap==mcap and mcap>0 else np.nan,
                trend=float(p.iloc[-1])>=0.85*float(p.iloc[-200:].mean()),r=float(U[t].loc[b_]/U[t].loc[o_]-1)*100))
        D=pd.DataFrame(rows)
        if D.empty: continue
        for c_ in ('roe','om','fcfa','de','ey','bp','fy'):
            D[c_]=D[c_].replace([np.inf,-np.inf],np.nan)
            if c_ in ('ey','fy'): D.loc[D[c_]>2,c_]=np.nan      # aşırı uç (hatalı hisse sayısı)
            D['p_'+c_]=D[c_].rank(pct=True)*100
        D['kal']=D[['p_roe','p_om','p_fcfa','p_de']].mean(axis=1,skipna=True); D['deg']=D[['p_ey','p_bp','p_fy']].mean(axis=1,skipna=True)
        D['kf']=D[['p_roe','p_om','p_fcfa','p_de','p_ey','p_bp','p_fy']].mean(axis=1,skipna=True)
        for sk in ('kf','kal','deg'): D['sec_'+sk]=D[sk]>=D[sk].quantile(0.8)
        D['q_kf']=pd.qcut(D['kf'].rank(method='first'),5,labels=[1,2,3,4,5])
        r=dict(olusum=str(o_.date()),bitis=str(b_.date()),yil=yil,n=len(D),evren=D.r.mean())
        for sk in ('mevcut','kf','kal','deg'):
            s=D[D['sec_'+sk]]; st=s[s.trend]
            r[sk]=s.r.mean(); r[sk+'_n']=len(s); r[sk+'_tr']=st.r.mean() if len(st) else np.nan; r[sk+'_trn']=len(st)
        for q in range(1,6): r[f'Q{q}']=D[D.q_kf==q].r.mean()
        sonuc.append(r); kayit.append(D.assign(olusum=str(o_.date())))
    S=pd.DataFrame(sonuc); pd.set_option('display.width',250); pd.set_option('display.max_columns',40)
    print('\nUSD getiri %, eşit ağırlık (n = seçilen hisse sayısı; _tr = trend şartıyla)'); print(S.round(1).to_string(index=False))
    tam=S[S.bitis!=S.bitis.max()] if len(S)>1 else S
    print('\nTam yıllar ortalaması:',{c:round(float(tam[c].mean()),1) for c in ('evren','mevcut','mevcut_tr','kf','kf_tr','kal','deg','Q1','Q2','Q3','Q4','Q5')})
    print('Tam yıllarda BIST_KF > MEVCUT:',int((tam.kf>tam.mevcut).sum()),'/',len(tam),'· BIST_KF > evren:',int((tam.kf>tam.evren).sum()),'/',len(tam),'· Q5 > Q1:',int((tam.Q5>tam.Q1).sum()),'/',len(tam))
    pd.concat(kayit).to_csv('bist_temel_sinama.csv',index=False)

if __name__=='__main__': main()
