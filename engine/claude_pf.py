"""Claude'un uzun vadeli portföyü – 20 hisse.
Çekirdek: geleceğin temaları (uzay, savunma, biyoteknoloji, robotik) + ucuz kalmış ve bilançosu güçlü yapay zekâ altyapısı
(çip, donanım, bellek, veri merkezi/güç/ağ) + en fazla 1 yazılım.
Seçim 'Uzun Vadeli Yatırım: Ucuz Kalmış ve Büyüme Potansiyeli Yüksek Hisseler' dokümanındaki birleşik skora dayanır;
kârsız inovasyon şirketleri (uzay/biyotek/robotik) için büyüme + bilanço + değerleme (F/S) + trend ağırlıklı ayrı skor kullanılır.
'Akıllı para' sinyali: Q3 2026 13F bildirimleri (30 Eylül 2026 itibarıyla, Kasım 2026'da açıklandı) – her çeyrek güncellenmeli."""
import json, os, math, datetime as dt, numpy as np, pandas as pd
FN='claude_pf2.json'
BUCKETS=[  # (anahtar, ad, hedef adet, tür, evren)
 ('uzay','Uzay',3,'inov',"SPCX RKLB ASTS LUNR PL RDW BKSY SATS IRDM KRMN FLY VOYG SPIR GSAT VSAT"),
 ('savunma','Savunma',3,'deger',"LMT NOC GD LHX RTX HII KTOS AVAV BWXT CW MRCY DRS ESLT TDG HEI LDOS CACI BAH SAIC HONA AXON ONDS RCAT TXT WWD HXL ATRO"),
 ('biyotek','Biyoteknoloji',3,'inov',"NTRA RVMD KYMR IRON VRDN XNCR ADMA VRTX REGN AMGN GILD ALNY ARGX INSM INCY NBIX BMRN UTHR HALO EXEL IONS MDGL CRSP BEAM NTLA TWST VKTX AXSM CYTK PCVX LEGN ASND KRYS TGTX RYTM MRNA BNTX SRPT ROIV BBIO CPRX LGND"),
 ('robotik','Robotik ve otomasyon',3,'inov',"ISRG TER SYM ROK ZBRA CGNX PRCT SERV RR TSLA EMR NOVT AUR MBLY HSAI PONY OUST NDSN GXO JOBY ACHR"),
 ('ai','Yapay zekâ altyapısı',7,'deger',"NVDA AVGO AMD TSM MU MRVL ARM QCOM ASML AMAT LRCX KLAC ALAB CRDO SKHY SNDK WDC STX NTAP PSTG SMCI DELL HPE ANET CLS VRT APH GLW COHR LITE CIEN FN ETN GEV CEG VST TLN BE NRG CRWV NBIS IREN APLD AMKR ONTO MPWR ENTG FORM CAMT NVMI MTSI SITM RMBS CBRS"),
 ('yazilim','Yazılım',1,'deger',"MSFT ORCL NOW CRM ADBE PLTR SNOW DDOG CRWD PANW ZS NET MDB CDNS SNPS APP INTU WDAY FTNT TEAM HUBS TYL FICO"),
]
AI_SUB={'cip':"NVDA AVGO AMD TSM MRVL ARM QCOM ALAB CRDO MPWR MTSI SITM RMBS CBRS AMKR",'ekipman':"ASML AMAT LRCX KLAC ONTO ENTG FORM CAMT NVMI",'bellek':"MU SKHY SNDK WDC STX NTAP PSTG",
        'donanim':"SMCI DELL HPE ANET CLS APH GLW COHR LITE CIEN FN",'guc':"VRT ETN GEV CEG VST TLN BE NRG",'bulut':"CRWV NBIS IREN APLD"}
AI_SUBN={'cip':'çip','ekipman':'çip ekipmanı','bellek':'bellek/depolama','donanim':'donanım/ağ','guc':'veri merkezi gücü','bulut':'AI bulut/veri merkezi'}
SMART={  # Q3 2026 13F (30.09.2026)
 'SPCX':'Renaissance, Appaloosa, Duquesne, Nvidia, ARK yeni/artırdı','RKLB':'ARK Ağustos–Eylül 2026’da ~45 M$ aldı','MU':'Bridgewater (2 katı), Renaissance (en büyük pozisyon), Appaloosa (+%28)',
 'SNDK':'Bridgewater pozisyon açtı','STX':'Duquesne +%180','WDC':'Duquesne yeni pozisyon','AMAT':'Appaloosa yeni pozisyon','QCOM':'Bridgewater yüklü alım','AMD':'Renaissance 2 katına çıkardı',
 'NVDA':'Tiger, Appaloosa, ARK, Third Point aldı (Bridgewater/Renaissance azalttı)','TSM':'Viking’in en büyük pozisyonu','MRVL':'11 yöneticide yeni pozisyon','SKHY':'14 yöneticide yeni pozisyon',
 'CBRS':'Tiger artırdı','NTRA':'Duquesne’nin en büyük pozisyonu (%29)','RVMD':'Caligan’ın en büyük pozisyonu (%25)','KYMR':'7 biyotek fonu yeni (Atlas, Avoro)','IRON':'7 fon yeni (Atlas, Foresite)',
 'VRDN':'Caligan, Fairmount, Paradigm yeni','XNCR':'J&J ve Lynx1 yeni','ADMA':'Caligan yeni','MRNA':'Merck ve fonlar yeni','BEAM':'ARK 2026 başı ekledi','NTLA':'ARK ekledi','TWST':'ARK ekledi','TSLA':'ARK’ın en büyük pozisyonu','HONA':'3 yöneticide yeni (+855 M$)'}
R_DISC=0.095; G_TERM=0.025

def _n(x):
    try: x=float(x); return x if math.isfinite(x) else None
    except Exception: return None

def metrics(t,r,f,ext):
    d=r.get('fd') or {}; p=r['price']; Q=f.get('Q') if f else None
    m=dict(pe=_n(d.get('pe')),ps=_n(d.get('ps')),eve=_n(d.get('eve')),pfcf=_n(d.get('pfcf')),roe=_n(d.get('roe')),gm=_n(d.get('gm')),om=_n(d.get('om')),
           yoy=_n(d.get('yoy')),mcap=_n(d.get('mcap')),netcash=_n(d.get('netcash')),fpe=_n((ext or {}).get('fpe')),pt=_n((ext or {}).get('pt')))
    m['fcfy']=100/m['pfcf'] if m['pfcf'] and m['pfcf']>0 else None
    eg=None
    if isinstance(Q,pd.DataFrame) and len(Q)>=5:
        e0,e4=_n(Q.iloc[0].get('eps')),_n(Q.iloc[4].get('eps'))
        if e0 is not None and e4 and e4>0: eg=(e0/e4-1)*100
    m['epsg']=eg; gr=eg if eg is not None else m['yoy']
    m['peg']=m['pe']/gr if m['pe'] and m['pe']>0 and gr and gr>0 else None
    fcf=_n(f.get('fcf_ttm')) if f else None; ni=_n(f.get('ni_ttm')) if f else None; m['fcf']=fcf
    m['fcfconv']=fcf/ni*100 if fcf is not None and ni and ni>0 else None
    m['nc_mc']=m['netcash']/m['mcap'] if m['netcash'] is not None and m['mcap'] else None
    m['trend']=(p/r['s200']-1)*100 if r.get('s200') else None
    iv=None
    if fcf and fcf>0 and m['mcap'] and p:
        g0=min(max((m['yoy'] or 5)/100,0.05),0.25); pv=0; c=fcf
        for y in range(1,11): g=g0+(0.03-g0)*(y-1)/9; c*=1+g; pv+=c/(1+R_DISC)**y
        tv=c*(1+G_TERM)/(R_DISC-G_TERM)/(1+R_DISC)**10; sh=m['mcap']/p
        iv=(pv+tv+(m['netcash'] or 0))/sh if sh>0 else None
    m['iv']=iv; m['mos']=(iv-p)/iv*100 if iv and iv>0 else None
    return m

def eligible(kind,t,r,m):
    why=[]
    if r['src'] not in ('izleme','tarama'): why.append('tür')
    if not m['mcap'] or m['mcap']<1e9: why.append('piyasa değeri')
    if kind=='deger':
        if not m['pe'] or m['pe']<=0 or m['pe']>80: why.append('F/K')
        if not m['fcfy'] or m['fcfy']<=0: why.append('FCF')
        if m['yoy'] is None or m['yoy']<3: why.append('büyüme')
        if m['nc_mc'] is not None and m['nc_mc']<-0.4: why.append('borç')
        if m['trend'] is not None and m['trend']<-25: why.append('uzun düşüş trendi')
        if m['iv'] and r['price']>1.3*m['iv']: why.append('aşırı değerli')
    else:   # inovasyon: kâr şartı yok; büyüme + bilanço
        if m['yoy'] is None or m['yoy']<10: why.append('büyüme')
        if not ((m['nc_mc'] or 0)>0 or (m['fcf'] or 0)>0): why.append('bilanço (net borçlu ve nakit yakıyor)')
        if m['ps'] is not None and m['ps']>60: why.append('aşırı değerleme')
        if m['trend'] is not None and m['trend']<-35: why.append('uzun düşüş trendi')
    return not why, why

def _pct(vals,x,higher=True):
    v=[a for a in vals if a is not None]
    if x is None or not v: return 50.0
    return 100*(sum(1 for a in v if (a<x if higher else a>x))+0.5*sum(1 for a in v if a==x))/len(v)

def score(kind,C):
    out={}; col=lambda k:[m[k] for (_,m) in C.values()]
    for t,(r,m) in C.items():
        if kind=='deger':
            V=np.mean([_pct(col('eve'),m['eve'],False),_pct(col('fcfy'),m['fcfy']),_pct(col('pe'),m['pe'],False),_pct(col('peg'),m['peg'],False),_pct(col('mos'),m['mos'])])
            Qs=np.mean([_pct(col('roe'),m['roe']),_pct(col('gm'),m['gm']),_pct(col('om'),m['om']),_pct(col('fcfconv'),m['fcfconv'])])
            G=np.mean([_pct(col('yoy'),m['yoy']),_pct(col('epsg'),m['epsg'])]); S=_pct(col('nc_mc'),m['nc_mc'])
            tot=0.30*V+0.30*Qs+0.25*G+0.15*S
        else:
            V=_pct(col('ps'),m['ps'],False); G=_pct(col('yoy'),m['yoy']); S=_pct(col('nc_mc'),m['nc_mc'])
            Qs=np.mean([_pct(col('gm'),m['gm']),_pct(col('trend'),m['trend'])])
            tot=0.35*G+0.25*S+0.20*V+0.20*Qs
        sm=10 if t in SMART else 0
        out[t]=dict(V=round(V),Q=round(Qs),G=round(G),S=round(S),SM=sm,total=round(min(100,tot+sm),1))
    return out

def thesis(t,r,m,bk,kind):
    f=lambda x,d=1:'—' if x is None else f"{x:.{d}f}".replace('.',',')
    if kind=='deger':
        parts=[f"Değer: F/K {f(m['pe'])}, FD/FAVÖK {f(m['eve'])}, FCF verimi %{f(m['fcfy'])}, PEG {f(m['peg'],2)}",
               f"Kalite: ROE %{f(m['roe'],0)}, brüt marj %{f(m['gm'],0)}, faaliyet marjı %{f(m['om'],0)}",f"Büyüme: gelir %{f(m['yoy'],0)}"+(f", HBK %{f(m['epsg'],0)}" if m['epsg'] is not None else '')]
        if m['mos'] is not None: parts.append(f"DCF içsel değer {f(m['iv'],2)} → güvenlik marjı %{f(m['mos'],0)}")
        br=['Gelir büyümesi sıfırın altına inerse','İki çeyrek üst üste faaliyet marjı daralırsa','FCF negatife dönerse']
    else:
        parts=[f"İnovasyon teması ({bk}): gelir büyümesi %{f(m['yoy'],0)}, brüt marj %{f(m['gm'],0)}, F/S {f(m['ps'])}",
               ('Bilanço: net nakit ' + f"(piyasa değerinin %{f((m['nc_mc'] or 0)*100,0)}'i)" if (m['nc_mc'] or 0)>0 else 'Bilanço: nakit üretiyor')]
        br=['Gelir büyümesi %10’un altına inerse','Net nakit eriyip seyreltici sermaye artırımı gelirse','Ana ürün/test (fırlatma, klinik, sözleşme) başarısız olursa']
    if t in SMART: parts.append('Akıllı para: '+SMART[t])
    br.append('Fiyat alımdan %25 düşerse tez zorunlu gözden geçirilir (otomatik stop değil)')
    return ' · '.join(parts)+'.', br

def update(R,F,EXT,today,force=False):
    st=json.load(open(FN)) if os.path.exists(FN) else dict(created=None,members={},log=[],last_eval=None,bench={})
    mem=st['members']; M={}; SC={}; CAND={}; RX={}
    for key,name,cnt,kind,uni in BUCKETS:
        C={}
        for t in uni.split():
            r=R.get(t)
            if not r or not r.get('fd'): continue
            m=metrics(t,r,F.get(t) or {},EXT.get(t)); M[t]=m
            ok,why=eligible(kind,t,r,m)
            if ok: C[t]=(r,m)
            elif m['mcap'] and m['mcap']>=1e9 and r['src'] in ('izleme','tarama') and 'uzun düşüş trendi' not in why and 'aşırı değerli' not in why and 'bilanço (net borçlu ve nakit yakıyor)' not in why: RX.setdefault(key,{})[t]=(r,m)
        RLX=RX.get(key,{}) if len(C)<2*cnt else {}
        SC[key]=score(kind,{**C,**RLX}) if (C or RLX) else {}
        for t in RLX: SC[key][t]['total']=round(SC[key][t]['total']-12,1); SC[key][t]['relaxed']=True   # esnek kriterle giren aday: ceza
        CAND[key]=C
    bucket_of=lambda t:next((b for b in BUCKETS if t in b[4].split()),None)
    sub_of=lambda t:next((k for k,v in AI_SUB.items() if t in v.split()),'diger')
    last=st.get('last_eval'); due=force or not mem or not last or (dt.date.fromisoformat(today)-dt.date.fromisoformat(last)).days>=28
    if due:
        for t in list(mem):                                       # tez bozulanlar
            b=bucket_of(t); m=M.get(t); r=R.get(t); bad=None
            if not b or m is None or r is None: bad='veri yok / tema dışı'
            elif b[3]=='deger' and ((m['yoy'] is not None and m['yoy']<0) or (m['fcfy'] is not None and m['fcfy']<=0)): bad='büyüme ya da nakit akışı bozuldu'
            elif b[3]=='deger' and m['iv'] and r['price']>1.3*m['iv']: bad='fiyat içsel değerin %30 üstüne çıktı'
            elif b[3]=='inov' and m['yoy'] is not None and m['yoy']<5: bad='büyüme %5 altına indi'
            if bad: st['log'].insert(0,dict(date=today,t=t,action='ÇIKARILDI',price=r['price'] if r else None,reason=bad)); mem.pop(t)
        for key,name,cnt,kind,uni in BUCKETS:                     # kovaları doldur
            S=SC[key]; rank=sorted(S,key=lambda t:-S[t]['total'])
            have=[t for t in mem if bucket_of(t) and bucket_of(t)[0]==key]
            for t in rank:
                if len(have)>=cnt: break
                if t in mem: continue
                if key=='ai':                                     # AI altyapısında alt dal çeşitliliği: aynı daldan en fazla 2
                    if sum(1 for u in have if sub_of(u)==sub_of(t))>=2: continue
                mem[t]=dict(added=today,price_add=R[t]['price']); have.append(t)
                st['log'].insert(0,dict(date=today,t=t,action='EKLENDİ',price=R[t]['price'],reason=f"{name} · skor {S[t]['total']}"+(' · akıllı para' if t in SMART else '')))
            # daha iyi aday (kova içinde, ayda en fazla 1 değişim)
            have=[t for t in mem if bucket_of(t) and bucket_of(t)[0]==key]
            if have and rank:
                w=min(have,key=lambda u:S.get(u,{}).get('total',0))
                for t in rank:
                    if t in mem: continue
                    if S[t]['total']>=S.get(w,{}).get('total',0)+15 and (key!='ai' or sub_of(t)==sub_of(w) or sum(1 for u in have if sub_of(u)==sub_of(t))<2):
                        st['log'].insert(0,dict(date=today,t=w,action='ÇIKARILDI',price=R[w]['price'],reason=f"daha iyi aday: {t}")); mem.pop(w)
                        mem[t]=dict(added=today,price_add=R[t]['price']); st['log'].insert(0,dict(date=today,t=t,action='EKLENDİ',price=R[t]['price'],reason=f"{name} · skor {S[t]['total']}"))
                    break
        # bir kova dolmazsa kalan yerler en yüksek skorlu diğer adaylarla (yazılım hariç) doldurulur → toplam 20
        pool=sorted([(SC[k][t]['total'],t,k) for k in SC if k!='yazilim' for t in SC[k] if t not in mem],reverse=True)
        for sc_,t,k in pool:
            if len(mem)>=sum(b[2] for b in BUCKETS): break
            if t in mem: continue
            mem[t]=dict(added=today,price_add=R[t]['price']); st['log'].insert(0,dict(date=today,t=t,action='EKLENDİ',price=R[t]['price'],reason=f"boş kalan yer · skor {sc_}"))
        st['last_eval']=today
        if not st.get('created'): st['created']=today; st['bench']={b:R[b]['price'] for b in ('SPY','QQQ') if b in R}
    # ağırlıklar: inovasyon hisseleri %3–5, değer/AI %4–7; toplam %100
    raw={}
    for t in mem:
        b=bucket_of(t); s=SC.get(b[0],{}).get(t,{}).get('total',50) if b else 50
        raw[t]=(0.6 if b and b[3]=='inov' else 1.0)*max(20,s)
    w={t:x/sum(raw.values()) for t,x in raw.items()} if raw else {}
    for _ in range(6):
        w={t:min(0.07,max(0.03,x)) for t,x in w.items()}; s_=sum(w.values()); w={t:x/s_ for t,x in w.items()}
    st['log']=st['log'][:80]; json.dump(st,open(FN,'w'),ensure_ascii=False,indent=1)
    out=[]
    for t,info in mem.items():
        r=R[t]; m=M.get(t) or {}; b=bucket_of(t); s=SC.get(b[0],{}).get(t,{}) if b else {}
        bn=b[1]+(f" · {AI_SUBN.get(sub_of(t),'')}" if b and b[0]=='ai' else '') if b else ''
        th,br=thesis(t,r,m,bn,b[3] if b else 'deger')
        out.append(dict(t=t,bucket=b[0] if b else '',bucket_name=bn,kind=b[3] if b else '',sector=r.get('sector',''),cls=r['cls'],close=r['price'],added=info['added'],price_add=info['price_add'],
                        weight=round(w.get(t,0.05)*100,1),score=s,smart=SMART.get(t),metrics={k:(round(v,2) if isinstance(v,float) else v) for k,v in m.items()},
                        thesis=th,breakers=br,buys=r.get('buys'),stop_review=round(info['price_add']*0.75,2),above200=bool(r.get('s200') and r['price']>r['s200']),mtf=(r.get('ts') or {}).get('mtf')))
    order=[b[0] for b in BUCKETS]; out.sort(key=lambda x:(order.index(x['bucket']) if x['bucket'] in order else 9,-x['weight']))
    ret=sum(x['weight']/100*(x['close']/x['price_add']-1) for x in out)*100 if out else 0
    bench={b:((R[b]['price']/v-1)*100 if b in R and v else None) for b,v in (st.get('bench') or {}).items()}
    return dict(created=st.get('created'),last_eval=st.get('last_eval'),members=out,log=st['log'][:30],ret=ret,bench=bench,
                ncand={b[1]:len(CAND[b[0]]) for b in BUCKETS},buckets=[dict(key=b[0],name=b[1],n=b[2]) for b in BUCKETS],smart_asof='Q3 2026 13F (30.09.2026)')
