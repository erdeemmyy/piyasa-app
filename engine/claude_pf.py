"""Claude'un uzun vadeli portföyü (10 hisse) – 'Uzun Vadeli Yatırım: Ucuz Kalmış ve Büyüme Potansiyeli Yüksek Hisseler' dokümanı.
Huni: geleceğin sektörleri → zorunlu filtreler → birleşik skor (Değer %30, Kalite %30, Büyüme %25, Sağlamlık %15, sektör içi yüzdelik)
→ basit DCF ile içsel değer ve güvenlik marjı → sektör tavanı (en fazla 3 hisse / %30) → skora göre ağırlık (%7–%13).
Yeniden dengeleme ayda bir; üye yalnız tez bozulunca, fiyat içsel değeri %30 aşınca ya da belirgin daha iyi aday çıkınca değişir."""
import json, os, math, datetime as dt, numpy as np, pandas as pd
FN='claude_pf.json'
FUTURE={'Çip/Yarı iletken','Yazılım','Uzay/Savunma','Biyoteknoloji','Robotik/Otomasyon','Bellek/Depolama','Donanım','Sağlık','Yapay zeka','Donanım/Yarı iletken'}
CLEAN_ENERGY={'CEG','VST','TLN','NRG','GEV','FSLR','ENPH','RUN','ARRY','NXT','SHLS','BE','PLUG','OKLO','SMR','NNE','LEU','CCJ','UEC','UUUU','DNN','NXE','EOSE','FLNC','QS','ENVX','AES','NEE','IREN','APLD','CORZ','ETN','VRT','BWXT'}
R_DISC=0.095; G_TERM=0.025

def _num(x):
    try: x=float(x); return x if math.isfinite(x) else None
    except Exception: return None

def metrics(t,r,f,ext):
    d=r.get('fd') or {}; p=r['price']; Q=f.get('Q') if f else None
    m=dict(pe=_num(d.get('pe')),eve=_num(d.get('eve')),pfcf=_num(d.get('pfcf')),roe=_num(d.get('roe')),gm=_num(d.get('gm')),om=_num(d.get('om')),
           yoy=_num(d.get('yoy')),mcap=_num(d.get('mcap')),netcash=_num(d.get('netcash')),nm=_num(d.get('nm')),fpe=_num((ext or {}).get('fpe')),pt=_num((ext or {}).get('pt')))
    m['fcfy']=100/m['pfcf'] if m['pfcf'] and m['pfcf']>0 else None
    eg=None
    if isinstance(Q,pd.DataFrame) and len(Q)>=5:
        e0,e4=_num(Q.iloc[0].get('eps')),_num(Q.iloc[4].get('eps'))
        if e0 is not None and e4 and e4>0: eg=(e0/e4-1)*100
    m['epsg']=eg; gr=eg if eg is not None else m['yoy']
    m['peg']=m['pe']/gr if m['pe'] and gr and gr>0 else None
    fcf=_num(f.get('fcf_ttm')) if f else None; ni=_num(f.get('ni_ttm')) if f else None
    m['fcfconv']=fcf/ni*100 if fcf is not None and ni and ni>0 else None
    m['nc_mc']=m['netcash']/m['mcap'] if m['netcash'] is not None and m['mcap'] else None
    # basit DCF: büyüme min(max(gelir büyümesi,%5),%25) → 10 yılda %3'e iner, iskonto %9,5, kalıcı %2,5
    iv=None
    if fcf and fcf>0 and m['mcap'] and p:
        g0=min(max((m['yoy'] or 5)/100,0.05),0.25); pv=0; c=fcf
        for y in range(1,11):
            g=g0+(0.03-g0)*(y-1)/9; c*=1+g; pv+=c/(1+R_DISC)**y
        tv=c*(1+G_TERM)/(R_DISC-G_TERM)/(1+R_DISC)**10
        eq=pv+tv+(m['netcash'] or 0); sh=m['mcap']/p; iv=eq/sh if sh>0 else None
    m['iv']=iv; m['mos']=(iv-p)/iv*100 if iv and iv>0 else None
    return m

def eligible(t,r,m):
    sec=r.get('sector','')
    fut=sec in FUTURE or t in CLEAN_ENERGY
    why=[]
    if not fut: why.append('sektör')
    if r['src'] not in ('izleme','tarama'): why.append('tür')
    if not m['mcap'] or m['mcap']<2e9: why.append('piyasa değeri')
    if not m['pe'] or m['pe']<=0 or m['pe']>70: why.append('F/K')
    if not m['fcfy'] or m['fcfy']<=0: why.append('FCF')
    if m['yoy'] is None or m['yoy']<8: why.append('büyüme')
    if m['nc_mc'] is not None and m['nc_mc']<-0.35: why.append('borç')
    if r.get('s200') and r['price']<0.8*r['s200']: why.append('uzun düşüş trendi')
    return not why, why

def _pct(vals,x,higher=True):
    v=[a for a in vals if a is not None]
    if x is None or not v: return 50.0
    k=sum(1 for a in v if (a<x if higher else a>x))+0.5*sum(1 for a in v if a==x)
    return 100*k/len(v)

def score(C):
    """C: {t:(r,m)} uygun adaylar. Sektör içi (≥5 aday) yoksa genel yüzdelik."""
    out={}
    by={}
    for t,(r,m) in C.items(): by.setdefault(r.get('sector') or 'Enerji',[]).append(t)
    for t,(r,m) in C.items():
        grp=by[r.get('sector') or 'Enerji']; pool=grp if len(grp)>=5 else list(C)
        col=lambda k:[C[u][1][k] for u in pool]
        V=np.mean([_pct(col('eve'),m['eve'],False),_pct(col('fcfy'),m['fcfy']),_pct(col('pe'),m['pe'],False),_pct(col('peg'),m['peg'],False),_pct(col('mos'),m['mos'])])
        Qs=np.mean([_pct(col('roe'),m['roe']),_pct(col('gm'),m['gm']),_pct(col('om'),m['om']),_pct(col('fcfconv'),m['fcfconv'])])
        G=np.mean([_pct(col('yoy'),m['yoy']),_pct(col('epsg'),m['epsg'])])
        S=_pct(col('nc_mc'),m['nc_mc'])
        out[t]=dict(V=round(V),Q=round(Qs),G=round(G),S=round(S),total=round(0.30*V+0.30*Qs+0.25*G+0.15*S,1))
    return out

def thesis(t,r,m,s):
    f=lambda x,d=1:'—' if x is None else f"{x:.{d}f}".replace('.',',')
    parts=[f"Değer: F/K {f(m['pe'])}, FD/FAVÖK {f(m['eve'])}, FCF verimi %{f(m['fcfy'])}, PEG {f(m['peg'],2)}",
           f"Kalite: ROE %{f(m['roe'],0)}, brüt marj %{f(m['gm'],0)}, faaliyet marjı %{f(m['om'],0)}",
           f"Büyüme: gelir %{f(m['yoy'],0)}"+(f", HBK %{f(m['epsg'],0)}" if m['epsg'] is not None else ''),
           ('Bilanço: net nakit' if (m['netcash'] or 0)>0 else 'Bilanço: net borç taşınabilir')]
    if m['mos'] is not None: parts.append(f"DCF içsel değer {f(m['iv'],2)} → güvenlik marjı %{f(m['mos'],0)}")
    br=['Gelir büyümesi %5’in altına inerse','İki çeyrek üst üste faaliyet marjı daralırsa','FCF negatife dönerse',
        'Fiyat alımdan %25 düşerse tez zorunlu gözden geçirilir (otomatik stop değil)']
    return ' · '.join(parts)+'.', br

def update(R,F,EXT,today,force=False):
    st=json.load(open(FN)) if os.path.exists(FN) else dict(created=None,members={},log=[],last_eval=None,bench={})
    M={}; C={}; reasons={}
    for t,r in R.items():
        if 'fd' not in r or not r.get('fd'): continue
        m=metrics(t,r,F.get(t) or {},EXT.get(t)); M[t]=m
        ok,why=eligible(t,r,m); reasons[t]=why
        if ok: C[t]=(r,m)
    S=score(C) if C else {}
    last=st.get('last_eval'); due=force or not st['members'] or not last or (dt.date.fromisoformat(today)-dt.date.fromisoformat(last)).days>=28
    mem=st['members']
    if due:
        # 1) tez bozulan / aşırı değerlenen üyeler çıkar
        for t in list(mem):
            m=M.get(t); r=R.get(t)
            bad=None
            if m is None or r is None: bad='veri yok'
            else:
                if m['yoy'] is not None and m['yoy']<5: bad='gelir büyümesi %5 altına indi'
                elif m['fcfy'] is not None and m['fcfy']<=0: bad='FCF negatife döndü'
                elif m['iv'] and r['price']>1.3*m['iv']: bad='fiyat içsel değerin %30 üstüne çıktı'
            if bad:
                st['log'].insert(0,dict(date=today,t=t,action='ÇIKARILDI',price=r['price'] if r else None,reason=bad)); mem.pop(t)
        # 2) boş yerleri doldur (sektör tavanı 3), ayda en fazla 2 değişim "daha iyi aday" için
        rank=sorted(S,key=lambda t:-S[t]['total'])
        secs=lambda: [R[u].get('sector') or 'Enerji' for u in mem]
        swaps=0
        for t in rank:
            if len(mem)>=10: break
            if t in mem: continue
            if secs().count(R[t].get('sector') or 'Enerji')>=3: continue
            mem[t]=dict(added=today,price_add=R[t]['price']); st['log'].insert(0,dict(date=today,t=t,action='EKLENDİ',price=R[t]['price'],reason=f"birleşik skor {S[t]['total']}"))
        if len(mem)==10:
            weakest=min(mem,key=lambda u:S.get(u,{}).get('total',0))
            for t in rank:
                if swaps>=2: break
                if t in mem: continue
                if S[t]['total']>=S.get(weakest,{}).get('total',0)+15 and (secs().count(R[t].get('sector') or 'Enerji')<3 or R[weakest].get('sector')==R[t].get('sector')):
                    st['log'].insert(0,dict(date=today,t=weakest,action='ÇIKARILDI',price=R[weakest]['price'],reason=f"daha iyi aday: {t}"))
                    mem.pop(weakest); mem[t]=dict(added=today,price_add=R[t]['price'])
                    st['log'].insert(0,dict(date=today,t=t,action='EKLENDİ',price=R[t]['price'],reason=f"birleşik skor {S[t]['total']}"))
                    swaps+=1; weakest=min(mem,key=lambda u:S.get(u,{}).get('total',0))
        st['last_eval']=today
        if not st.get('created'):
            st['created']=today; st['bench']={b:R[b]['price'] for b in ('SPY','QQQ') if b in R}
    # ağırlık: skora orantılı, %7–%13, sektör tavanı %30
    tot={t:max(1,S.get(t,{}).get('total',50)) for t in mem}
    w={t:tot[t]/sum(tot.values()) for t in tot} if tot else {}
    for _ in range(5):
        w={t:min(0.13,max(0.07,x)) for t,x in w.items()}; s_=sum(w.values()); w={t:x/s_ for t,x in w.items()}
    st['log']=st['log'][:60]; json.dump(st,open(FN,'w'),ensure_ascii=False,indent=1)
    out=[]
    for t,info in mem.items():
        r=R[t]; m=M.get(t) or {}; s=S.get(t) or {}
        th,br=thesis(t,r,m,s)
        out.append(dict(t=t,sector=r.get('sector',''),cls=r['cls'],close=r['price'],added=info['added'],price_add=info['price_add'],weight=round(w.get(t,0.1)*100,1),
                        score=s,metrics={k:(round(v,2) if isinstance(v,float) else v) for k,v in m.items()},thesis=th,breakers=br,buys=r.get('buys'),stop_review=round(info['price_add']*0.75,2),
                        above200=bool(r.get('s200') and r['price']>r['s200']),mtf=r['ts']['mtf']))
    out.sort(key=lambda x:-x['weight'])
    ret=sum(x['weight']/100*(x['close']/x['price_add']-1) for x in out)*100 if out else 0
    bench={b:((R[b]['price']/v-1)*100 if b in R and v else None) for b,v in (st.get('bench') or {}).items()}
    return dict(created=st.get('created'),last_eval=st.get('last_eval'),members=out,log=st['log'][:25],ret=ret,bench=bench,ncand=len(C))
