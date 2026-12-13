"""BIST uzun vade listesi: KALİTE skoru (13 Ara 2026, erdem: "hangi yöntem daha çok kazandıracaksa onu seçelim").
Dayanak: bist_temel_sinama.py, 2009–2025 (17 yıl, USD, İş Yatırım yıllık tabloları). Yalnız kalite skoru + tek seferde giriş yıllık %14,6; bugünkü kural %8,6, likit BIST %11,0.
Kademe bekleme (%8,7) ve kademeli / genel gösterge zamanlaması getiriyi düşürdü → giriş şartı değil. A1–A3 kademeleri, hedefler ve stop ekranda bilgi olarak durur.
UYARI: üstünlük çoğunlukla 2017–2025'ten geliyor (2009–2016'da evrenin biraz gerisinde). Düzenli sınamada kötüleşirse eski kurala (longterm.py) dönülecek.
Kalite = BIST içi yüzdelik ortalaması: özkaynak kârlılığı (net kâr/özkaynak), faaliyet marjı, serbest nakit/toplam varlık, düşük borç/özkaynak. Son mali yıl (Y[0]).
Yıllık büyüme kullanılmaz (TMS 29 / enflasyon bozar). Sıralama evreni: likit (günlük ≥ 10 M TL) ve kalite ölçüsü hesaplanabilen hisseler.
Ekleme (haftada bir; liste 10'dan kısayken her çalışmada): kalite en iyi %20'de + fiyat ≥ 0,85 × SMA200 (sınamadaki trend şartı) + aktif/teyitli ayı formasyonu yok. En çok 30 hisse, kaliteye göre.
Çıkarma (her çalışmada): kalite sırası en iyi %30'un dışına düştü (sınamada yıllık yenileme vardı; burada %20 giriş / %30 çıkış ile gereksiz alım-satım önlenir).
Kayıt biçimi longterm.py ile aynı (members / log / last_eval), dosya longterm_bist.json."""
import os, json, datetime as dt
import numpy as np, pandas as pd
P='longterm_bist.json'; AZAMI=30; GIRIS=0.80; CIKIS=0.70

def load():
    try: return json.load(open(P))
    except Exception: return dict(members={},log=[],last_eval=None)

GYO_MOD='cekirdek'      # GYO düzeltmesi: 'yok' | 'nakit' | 'ayri' | 'haric' | 'cekirdek' (13 Ara 2026, aşağıda)
# 'cekirdek': GYO'ların net kârı çoğu zaman gayrimenkul DEĞER ARTIŞINDAN geliyor (nakit değil; ör. RYGYO 2025 bildirilen ROE %31, esas faaliyet ROE %3,6).
# GYO'lar kendi içinde sıralanır: esas faaliyet kârı/özkaynak (değer artışı ve ertelenmiş vergi hariç), faaliyet marjı, işletme nakit akışı/özkaynak,
# serbest nakit/varlık, düşük borç, defter/piyasa (NAV iskontosu). Kaynak İş Yatırım (3DF esas faaliyet kârı) + TradingView piyasa değeri; alınamazsa 'ayri'ya düşer.
# Sınama 2009–2025: yıllık %15,4, en kötü yıl −19,5 (düzeltmesiz %14,5 / −21,6; GYO'lar hariç %15,2 / −21,8). arastirma/gyo_analiz.py, bist_temel_sinama.py kal_cek_nav.
GYO_ISY=None      # {t: dict(op,equity,rev,ocf,fcf,assets,findebt,mcap)}; update() doldurur
def gyo_isy(kodlar,here='.'):
    """GYO'ların son yıllık İş Yatırım kalemleri (7 gün önbellek) + TradingView piyasa değeri (her çalışmada)."""
    import requests, time
    fn=os.path.join(here,'gyo_isy.json')
    try: C=json.load(open(fn))
    except Exception: C={}
    bugun=dt.date.today().isoformat(); eksik=[t for t in kodlar if t not in C or (dt.date.fromisoformat(bugun)-dt.date.fromisoformat(C[t].get('tarih','2000-01-01'))).days>=7]
    if eksik:
        try:
            import isy_mali as I
            s=requests.Session(); t0=time.time()
            for t in eksik:
                if time.time()-t0>120: break
                v=I._al(t[:-3],'XI_29',I.YIL_GRUP[0],s); m={x.get('itemCode'):x for x in v}
                if not v: continue
                for i in range(1,5):
                    o={ad:I._f(m[c].get(f'value{i}')) if c in m else None for c,ad in (('3DF','op'),('2O','equity'),('3C','rev'),('4C','ocf'),('4CB','fcf'),('1BL','assets'))}
                    if o.get('assets'):
                        o['findebt']=sum(I._f(x.get(f'value{i}')) or 0 for x in v if x.get('itemCode') in ('2AA','2BA')); o['yil']=I.YIL_GRUP[0][i-1]; o['tarih']=bugun; C[t]=o; break
            json.dump(C,open(fn,'w'))
        except Exception as e: print('  GYO İş Yatırım hatası:',e)
    try:
        r=requests.post('https://scanner.tradingview.com/turkey/scan',json={'filter':[{'left':'exchange','operation':'equal','right':'BIST'}],'columns':['name','market_cap_basic'],'range':[0,1500],'markets':['turkey']},
                        headers={'User-Agent':'Mozilla/5.0','Origin':'https://www.tradingview.com','Referer':'https://www.tradingview.com/'},timeout=30).json()
        MC={d['d'][0]+'.IS':d['d'][1] for d in r.get('data',[])}
    except Exception: MC={}
    return {t:dict(C[t],mcap=MC.get(t)) for t in kodlar if t in C}
def gyo_mu(t,ad=''):
    import re
    return bool(re.search(r'(GYO|GY)\.IS$',t) or re.search(r'(?i)gayr[iı]menkul yat',ad or ''))
def kalite(F,ADLAR=None,mod=None):
    """F: {t: Y[0] kaydı}. {t: (kalite 0–100, sıra 0–1, ölçüler)} döner; yüzdelik sıralar verilen hisseler içinde."""
    mod=mod or GYO_MOD; ADLAR=ADLAR or {}
    D=[]
    for t,y in F.items():
        g=lambda a:(y.get(a) if isinstance(y.get(a),(int,float)) else np.nan)
        ni,eq,ast,fcf,debt=g('ni'),g('equity'),g('assets'),g('fcf'),g('debt')
        ocf=g('ocf')
        D.append(dict(t=t,gyo=gyo_mu(t,ADLAR.get(t,'')),ocfe=ocf/eq if eq==eq and eq>0 and ocf==ocf else np.nan,roe=ni/eq if eq==eq and eq>0 else np.nan,om=g('om'),fcfa=fcf/ast if ast==ast and ast>0 else np.nan,de=-(debt/eq) if eq==eq and eq>0 and debt==debt else np.nan))
    D=pd.DataFrame(D)
    if D.empty: return {}
    for c in ('roe','om','fcfa','de','ocfe'): D['p_'+c]=D[c].rank(pct=True)*100
    D['kal']=D[['p_roe','p_om','p_fcfa','p_de']].mean(axis=1,skipna=True)
    if mod=='nakit': D.loc[D.gyo,'kal']=D.loc[D.gyo,['p_ocfe','p_fcfa','p_de']].mean(axis=1,skipna=True)
    D=D[D[['roe','om','fcfa','de']].notna().sum(axis=1)>=2]      # en az iki ölçü
    D['sira']=D.kal.rank(pct=True)
    if mod=='cekirdek' and GYO_ISY and D.gyo.sum()>=5:
        G=D[D.gyo].copy(); X=[]
        for t in G.t:
            y=GYO_ISY.get(t) or {}; f=lambda a:(y.get(a) if isinstance(y.get(a),(int,float)) else np.nan); eq=f('equity')
            ok=eq==eq and eq>0
            X.append(dict(roec=f('op')/eq if ok else np.nan,omc=f('op')/f('rev') if f('rev')>0 else np.nan,ocfe=f('ocf')/eq if ok else np.nan,
                          fcfa=f('fcf')/f('assets') if f('assets')>0 else np.nan,de=-f('findebt')/eq if ok else np.nan,bp=eq/f('mcap') if f('mcap')>0 and ok else np.nan))
        X=pd.DataFrame(X,index=G.index)
        if X.notna().sum(axis=1).ge(3).sum()>=5:
            sk=X.rank(pct=True).mean(axis=1); sk[X.notna().sum(axis=1)<3]=np.nan
            D.loc[D.gyo,'sira']=sk.rank(pct=True).fillna(0); D.loc[D.gyo,'kal']=(sk.rank(pct=True)*100).fillna(0)
            for i in X.index: D.at[i,'roe']=X.at[i,'roec']; D.at[i,'om']=X.at[i,'omc']*100 if X.at[i,'omc']==X.at[i,'omc'] else np.nan
        else: mod='ayri'
    elif mod=='cekirdek': mod='ayri'
    if mod=='ayri' and D.gyo.sum()>=5: D.loc[D.gyo,'sira']=D.loc[D.gyo,['ocfe','fcfa','de']].rank(pct=True).mean(axis=1).rank(pct=True)
    if mod=='haric': D=D[~D.gyo]; D['sira']=D.kal.rank(pct=True)
    return {r.t:(float(r.kal),float(r.sira),dict(roe=None if r.roe!=r.roe else round(r.roe*100,1),om=None if r.om!=r.om else round(r.om,1))) for r in D.itertuples()}

def update(R,F,today,force=False,ADLAR=None):
    """R: {t: dict(price,s200,pats,buys,sells,cls,tscore,stop,pattern,fs)} (likit hisseler). F: {t: son mali yıl kaydı}."""
    global GYO_ISY
    if GYO_MOD=='cekirdek':
        G=[t for t in R if t in F and gyo_mu(t,(ADLAR or {}).get(t,''))]
        GYO_ISY=gyo_isy(G,os.path.dirname(os.path.abspath(P))) if G else None
        print('  GYO çekirdek verisi:',len(GYO_ISY or {}),'/',len(G))
    L=load(); M=L['members']; K=kalite({t:F[t] for t in R if t in F},ADLAR)
    for t in list(M):      # çıkarma
        k=K.get(t); r=R.get(t)
        if r is None or k is None: continue
        if k[1]<CIKIS:
            L['log'].insert(0,dict(date=today,t=t,action='ÇIKARILDI',reason=(f'GYO: değer artışı ayıklanınca kalite sırası en iyi %30 dışında (skor {k[0]:.0f})' if GYO_MOD=='cekirdek' and GYO_ISY and t in GYO_ISY else f'kalite sırası en iyi %30 dışına düştü (skor {k[0]:.0f})'),price=r['price'])); del M[t]
    due=force or len(M)<10 or not L.get('last_eval') or (dt.date.fromisoformat(today)-dt.date.fromisoformat(L['last_eval'])).days>=7
    if due:
        c=[]
        for t,r in R.items():
            k=K.get(t)
            if t in M or k is None or k[1]<GIRIS: continue
            if pd.isna(r['s200']) or r['price']<0.85*r['s200']: continue
            if any(q.get('bull') is False and ('TAMAMLANDI' in q['name'] or 'KIRILDI' in q['name']) for q in r['pats']): continue
            c.append((k[0],t))
        c.sort(reverse=True)
        for sc,t in c[:max(0,AZAMI-len(M))]:
            r=R[t]; k=K[t]
            tg=sorted(set([round(x,2) for x,_ in r['sells']]+([round(r['pattern']['target'],2)] if r['pattern'] and r['pattern'].get('bull') and r['pattern'].get('target') else [])))
            tg=[x for x in tg if x>r['price']*1.03]
            gy=GYO_MOD=='cekirdek' and bool(GYO_ISY) and gyo_mu(t,(ADLAR or {}).get(t,''))
            why=f"kalite skoru {sc:.0f} ("+(f"GYO'ların en iyi %{max(1,round((1-k[1])*100))}'i, değer artışı hariç" if gy else f"BIST'in en iyi %{max(1,round((1-k[1])*100))}'i")+(f"; {'esas faaliyet' if gy else 'özkaynak'} kârlılığı %{k[2]['roe']:.0f}" if k[2]['roe'] is not None else '')+(f", faaliyet marjı %{k[2]['om']:.0f}" if k[2]['om'] is not None else '')+')'
            M[t]=dict(added=today,price_add=r['price'],zones=[[round(x,2),lab] for x,lab in r['buys']],targets=tg[:4],stop=round(r['stop'],2) if r.get('stop') else None,fs_add=r.get('fs'),kal_add=round(sc,1),score=round(sc,1),why=why)
            L['log'].insert(0,dict(date=today,t=t,action='EKLENDİ',reason=why,price=r['price']))
        L['last_eval']=today
    for t,m in M.items():      # güncel kalite skoru (ekranda sıralama için)
        if t in K: m['kal']=round(K[t][0],1)
    L['log']=L['log'][:80]; json.dump(L,open(P,'w'),ensure_ascii=False,indent=1); return L,K
