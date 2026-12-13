"""GitHub Actions'ta çalışır: veri + analiz + temel veri -> docs/data/*.json (telefon uygulaması bunları okur)."""
import sys, os, types, json, pickle, math, datetime as dt
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
# grafik çizimi uygulamada yapılır: tvchart.render yerine spec yakalayıcı
_cap={}
tv=types.ModuleType('tvchart'); tv.render=lambda v,spec,out,*a,**k: _cap.update(v=v,spec=spec); tv.close=lambda:None; sys.modules['tvchart']=tv
import wl_chart, ts_feat, wl_status as WS
from wl_engine import ind
from wl_fund import fscore, ETF
from etf_map import ETF_UNIV
import trade_engine as TE, longterm, hb_ta, patterns2, claude_pf, key_pf, funds, yon
_pp=wl_chart.pick_pats
import pat_fix
wl_chart.pick_pats=lambda r:pat_fix.secim(r,_pp)   # klasik formasyonlar patterns2'den
OUT=sys.argv[1] if len(sys.argv)>1 else '../docs/data'
CUT=sys.argv[2] if len(sys.argv)>2 else (dt.datetime.utcnow()-dt.timedelta(hours=1)).strftime('%Y-%m-%d')
os.makedirs(OUT+'/t',exist_ok=True)
D=pd.read_pickle('wl_daily.pkl'); R=pickle.load(open('wl_res.pkl','rb')); F=pickle.load(open('wl_fund.pkl','rb'))
EXT=json.load(open('ext_mult.json')) if os.path.exists('ext_mult.json') else {}
NEWS=json.load(open('news.json')) if os.path.exists('news.json') else {}
def clean(o):
    if isinstance(o,dict): return {str(k):clean(v) for k,v in o.items()}
    if isinstance(o,(list,tuple)): return [clean(v) for v in o]
    if isinstance(o,(np.floating,float)): return None if (math.isnan(o) or math.isinf(o)) else round(float(o),4)
    if isinstance(o,(np.integer,)): return int(o)
    if isinstance(o,(np.bool_,)): return bool(o)
    if isinstance(o,(pd.Timestamp,dt.date)): return o.strftime('%Y-%m-%d')
    return o
LONGCATS=('SWING LONG','ALIM BÖLGESİNDE','TEKNİK OLUMLU'); SHORTCAT=('SWING SHORT','ZAYIF / BEKLE')
rows=[]; macro=[]
MN={'QQQ':'Nasdaq-100 (QQQ)','SPY':'S&P 500 (SPY)','GLD':'Altın (GLD)','SLV':'Gümüş (SLV)','BTC-USD':'Bitcoin (BTC)'}
for t,r in R.items():
    try:
        df=ind(D[t]); df=df[df.index<CUT]
        r['ts']=ts_feat.features(df,r)
        s,fd=fscore(F.get(t),r['price']) if (t not in ETF and r['src'] not in ('etf','makro')) else (np.nan,{})
        r['fs'],r['fd']=s,fd
    except Exception as e: print('hata',t,e); continue
try:
    import temel2; temel2.hesapla(R)      # temel skor v2 (makul fiyatlı büyüme); uzun vade listesi bunu kullanır — Motor-ABD sınaması 13 Ara 2026
except Exception as e: print('temel skor v2 hesaplanamadı',type(e).__name__,e)
for t,r in R.items():
    if 'fd' not in r: continue
    if r['src']=='etf' and r['cls'] not in LONGCATS: continue
    tech=r['tscore']; fs=r['fs2'] if r.get('fs2') is not None else (r['fs'] if pd.notna(r['fs']) else tech); a=WS.general(r,r['price'])[0]; mt=r['ts']['mtf']['score']   # puanda temel skor v2 öncelikli (eski fscore sınamada getiriyi sıralamadı)
    if r['cls'] in SHORTCAT:
        aS=100 if a.startswith(('SHORT','SAT')) else 60 if a.startswith(('BEKLE','DİKKAT','ALMA')) else 40 if a.startswith('KÂR') else 0
        opp=(0.5*min(100,r['swing']['rr']*25)+0.5*aS) if r['swing'] else aS
        puan=0.45*(100-tech)+0.3*(100-fs)+0.2*opp+0.05*((3-mt)/6*100)
    else:
        aS=100 if a.startswith(('AL','TUT')) else 60 if a.startswith('BEKLE') else 30 if a.startswith('DİKKAT') else 0
        opp=(0.5*min(100,r['swing']['rr']*25)+0.5*aS) if r['swing'] else aS
        puan=0.45*tech+0.3*fs+0.2*opp+0.05*((mt+3)/6*100)
    d=r['fd']; q=r['pattern']; up=(max([x for x,_ in r['sells']]+[r['price']])/r['price']-1)*100 if r['sells'] else 0
    bear=any(p.get('bull') is False for p in r['pats']); bullset=r['cls'] in LONGCATS or any(p.get('bull') is True for p in r['pats'])
    risk=bool(r['src'] not in ('etf','makro') and t not in ETF and not bear and bullset and (r['atrp']>=4 or (pd.notna(d.get('mcap',np.nan)) and d['mcap']<25e9)) and pd.notna(d.get('yoy',np.nan)) and d['yoy']>=25 and up>=30)
    row=dict(t=t,src=r['src'],sector=r.get('sector',''),under=r.get('under',''),cls=r['cls'],puan=puan,mtf=r['ts']['mtf'],tscore=tech,fs=r['fs'],fs2=r.get('fs2'),
             close=r['price'],chg1=r['chg1'],chg5=r['chg5'],rsi=r['rsi'],wtrend=r['wtrend'],risk=risk,
             pattern=dict(name=q['name'],bull=q.get('bull'),trigger=q.get('trigger'),target=q.get('target'),stop=q.get('stop')) if q else None,
             swing=r['swing'],buys=r['buys'],sells=r['sells'],stop=r['stop'],poc=(r['ts']['vp'] or {}).get('poc'),
             mcap=d.get('mcap'),yoy=d.get('yoy'),name=MN.get(t,''),pt=((NEWS.get(t) or {}).get('an') or {}).get('mean'))
    if t in MN: macro.append(row)
    if r['src']!='makro': rows.append(row)
    # hisse detayı
    try:
        _cap.clear(); wl_chart.chart(t,D[t],r,'x.png',cutoff=CUT,swing_levels=bool(r['swing']))
        v=_cap['v']; spec=_cap['spec']
        CN={'Yutan boğa','Yutan ayı','Çekiç','Kayan yıldız','Sabah yıldızı','Akşam yıldızı','Doji'}
        spec['polys']=[p for p in spec.get('polys',[]) if not p.get('dashed')]          # sade grafik: çapalı VWAP eğrileri kaldırıldı
        spec['markers']=[m for m in spec.get('markers',[]) if m.get('text') not in CN]
        hb=None; p2=None
        try:
            p2=patterns2.analyze(v,lambda i:i.strftime('%Y-%m-%d'),tam=D[t][D[t].index<=v.index[-1]])
            if p2: spec['lines']=spec.get('lines',[])+p2['lines']; spec['markers']=spec['markers']+p2['markers']; spec['levels']=spec.get('levels',[])+p2['levels']
        except Exception as e: print('formasyon hatası',t,e)
        try:
            hb=hb_ta.uzun(D[t][D[t].index<CUT],v,lambda i:i.strftime('%Y-%m-%d'),'günlük')
            if hb: spec['lines']=[l for l in spec.get('lines',[]) if not (l.get('color') in (wl_chart.UPC,wl_chart.DNC) and not l.get('extend'))]+hb['lines']; spec['markers']=sorted(spec['markers']+hb['markers'],key=lambda m:m['time']); spec['levels']=spec.get('levels',[])+hb['levels']
        except Exception as e: print('el kitabı hatası',t,e)
        bars=[[i.strftime('%Y-%m-%d'),round(float(x.Open),4),round(float(x.High),4),round(float(x.Low),4),round(float(x.Close),4),float(x.Volume)] for i,x in v.iterrows()]
        indc={c:[None if pd.isna(z) else round(float(z),4) for z in v[c]] for c in ('EMA20','SMA50','SMA200','RSI','MACD','SIG','HIST') if c in v}
        f=F.get(t) or {}; Q=f.get('Q')
        nw=NEWS.get(t) or {}
        det=dict(t=t,hb=((p2 or {}).get('texts') or [])+((hb or {}).get('texts') or []),p2=p2 and p2['pats'],hbi=hb and hb['info'],news=nw.get('news'),an=nw.get('an'),sector=r.get('sector',''),bars=bars,ind=indc,spec=spec,texts=ts_feat.texts(r['ts'],r['price']),
                 info=dict(s50=r['s50'],s200=r['s200'],d200=r['d200'],dhi=r['dhi'],atrp=r['atrp'],rs3=r['rs3'],macd_up=r.get('macd_up'),up=r['up'] and r['up']['now'],dn=r['dn'] and r['dn']['now'],pats=[dict(name=p['name'],bull=p.get('bull'),trigger=p.get('trigger'),target=p.get('target')) for p in r['pats'][:3]]),
                 fund=dict(src=f.get('src'),Y=f.get('Y') or [],Q=Q.to_dict('records') if isinstance(Q,pd.DataFrame) else [],fd=d,ext=EXT.get(t),fcf_ttm=f.get('fcf_ttm')))
        json.dump(clean(det),open(f'{OUT}/t/{t}.json','w'),ensure_ascii=False,separators=(',',':'))
    except Exception as e: print('detay hatası',t,e)
# ---------- kısa vadeli işlem pencereleri ----------
D1=pd.read_pickle('wl_1h.pkl') if os.path.exists('wl_1h.pkl') else {}
os.makedirs(OUT+'/tf',exist_ok=True)
def bars_json(df,intraday):
    tf=(lambda i:int(i.timestamp())) if intraday else (lambda i:i.strftime('%Y-%m-%d'))
    v=df.iloc[-160:]
    return dict(bars=[[tf(i),round(float(x.Open),4),round(float(x.High),4),round(float(x.Low),4),round(float(x.Close),4),float(x.Volume)] for i,x in v.iterrows()],
                ind={c:[None if pd.isna(z) else round(float(z),4) for z in v[c]] for c in ('EMA20','EMA50','RSI','MACD','SIG','HIST')},intraday=intraday)
W={'gunluk':[],'haftalik':[],'aylik':[]}
def riskp(t,r):   # yüksek risk profili: oynaklık / küçük şirket / zarar
    d=r.get('fd') or {}; a=r['atrp']; mc=d.get('mcap'); nm=d.get('nm'); why=[]
    small=mc is not None and pd.notna(mc) and mc<5e9; loss=nm is not None and pd.notna(nm) and nm<0
    if a>=4.5: why.append(f'yüksek oynaklık (ATR %{a:.1f})'.replace('.',','))
    if small: why.append(f'küçük şirket ({mc/1e9:.1f} Mr$)'.replace('.',','))
    if loss: why.append('zarar ediyor')
    ok=r['src'] in ('izleme','tarama') and (a>=4.5 or (a>=3 and (small or loss)))
    return (' · '.join(why) or 'yüksek oynaklık') if ok else None
# --- işlem filtresi: en az hedef getirisi, hız (beta / oynaklık) ve sektör çeşitliliği
MIN_HEDEF={'gunluk':0.05,'haftalik':0.10,'aylik':0.10}     # son hedefin (H2) girişe uzaklığı
MIN_BETA=1.0; HIZLI_ATR=3.5; MIN_ATR=2.0                    # beta >= 1 ya da günlük oynaklık >= %3,5; her durumda oynaklık >= %2
# --- kurulum puanı: uygulamanın kendi kurulumlarının geçmiş sınamasına dayanır (9 Ara 2026).
# Sınama: 535 ABD hissesi, günlük grafik, Ara 2022 – Eki 2026, 38.095 kurulum; giriş sonrası 40 işlem günü izlendi, her işlemde %0,2 maliyet.
#   Alım kurulumları: ortalama +0,19R, %42 kazanan; her yıl artıda.   Açığa satış kurulumları: ortalama −0,14R; her yıl ekside -> hisse listelerinden çıkarıldı.
#   Eski puan (üst zaman dilimi uyumu, mum teyidi vb.) sonucu sıralayamadı. Aşağıdaki etkenler iki ayrı dönemde (<=2024, 2025+) aynı yönde çalıştı:
BEKLENTI0=0.18
ETKEN=dict(hacim=0.056,rsi65=0.067,m6neg=0.12,m6yuk=-0.078,stopgenis=0.062,atr23=-0.074)
BANT=[(0.28,'güçlü',0.28,0.47),(0.20,'iyi',0.27,0.455),(0.12,'orta',0.15,0.40),(-9,'zayıf',0.05,0.35)]   # (eşik, ad, sınamadaki ort. R, kazanma oranı)
TRADE_TEST=dict(tarih='2026-12-09',n=38095,hisse=535,donem='Ara 2022 – Eki 2026',long_R=0.185,long_kazan=0.417,short_R=-0.136,short_kazan=0.339,
    bant={b[1]:dict(R=b[2],kazan=b[3]) for b in BANT})
# Pencere bazında sınama (uygulamadaki filtrelerle: en az hedef, zayıf bant yok; yalnızca alım). kazan = maliyet sonrası artıda kapanan işlem oranı.
#   günlük: 1 saatlik mum, giriş sonrası 3 işlem günü, 219 hisse.  haftalık: 4 saatlik mum, 10 işlem günü, 219 hisse.  aylık: günlük mum, 40 işlem günü, 535 hisse.
# 13 Ara 2026 Motor-ABD yeniden sınaması (engine/sinama_abd/kisa_sinama.py), uygulamadaki filtrelerle: 'orta'/'zayıf' bant yok, günlük/haftalıkta 'Tetik bekliyor' yok.
TRADE_TEST['pencere']=dict(
    gunluk=dict(n=21154,hisse=495,donem='Şub 2024 – Ara 2026',R=-0.002,kazan=0.47,h1=0.218,h2=0.053,stop=0.28,yil={'2024': -0.025, '2025': 0.019, '2026': -0.005}),
    haftalik=dict(n=16758,hisse=488,donem='Nis 2024 – Kas 2026',R=0.074,kazan=0.489,h1=0.286,h2=0.094,stop=0.342,yil={'2024': 0.033, '2025': 0.12, '2026': 0.048}),
    aylik=dict(n=2492,hisse=427,donem='Şub 2023 – Eki 2026',R=0.237,kazan=0.511,h1=0.431,h2=0.226,stop=0.427,yil={'2023': 0.194, '2024': 0.202, '2025': 0.332, '2026': 0.187}))
MIN_STOP_GUNLUK=0.027     # 1 saatlik kurulumlarda stop %2,7'den yakınsa maliyet kazancı yiyor (sınamada üç yılda da ekside)
def _beklenti(s_,df,dd,atrp,gunluk):
    """Alım kurulumu için sınamaya dayalı beklenen R ve bant."""
    e=BEKLENTI0; ned=[]
    if 'hacimli' in s_['why']: e+=ETKEN['hacim']; ned.append('hacim teyidi')
    if float(df.RSI.iloc[-1])>65: e+=ETKEN['rsi65']; ned.append('güçlü momentum (RSI 65+)')
    m6=float(dd.Close.iloc[-1]/dd.Close.iloc[-127]-1) if len(dd)>127 else None
    if m6 is not None and m6<0: e+=ETKEN['m6neg']; ned.append('6 aylık düşüşten dönüş')
    elif m6 is not None and m6>0.2: e+=ETKEN['m6yuk']; ned.append('6 ayda çok yükselmiş (−)')
    if gunluk and abs(s_['entry']-s_['stop'])/s_['entry']>=0.07: e+=ETKEN['stopgenis']; ned.append('geniş stop')
    if 2<atrp<=3: e+=ETKEN['atr23']; ned.append('orta oynaklık (−)')
    b=next(x for x in BANT if e>=x[0])
    return e,b,ned
SEKTOR_SINIR=3                                              # bir listede aynı sektörden en çok 3 hisse
_spy=D['SPY'].Close.pct_change() if 'SPY' in D else None
def _beta(t):
    try:
        x=pd.concat([D[t].Close.pct_change(),_spy],axis=1).dropna().iloc[-252:]
        return float(x.iloc[:,0].cov(x.iloc[:,1])/x.iloc[:,1].var()) if len(x)>=120 else None
    except Exception: return None
def _cesitli(L,n,sinir=SEKTOR_SINIR):
    out=[]; say={}
    for s_ in L:
        k=s_.get('sector') or s_['t']
        if say.get(k,0)>=sinir: continue
        say[k]=say.get(k,0)+1; out.append(s_)
        if len(out)>=n: break
    return out
# ---- swing kuralları katmanı (kullanıcının raporu): ölçüler ve rejim; kurulum motoruna dokunmaz ----
try:
    import swing_kural
    SK=swing_kural.olcum(D,CUT,[t_ for t_,r_ in R.items() if r_.get('src') in ('izleme','tarama')]); REJ=swing_kural.rejim(D,CUT)
except Exception as e: print('swing kuralları hesaplanamadı',type(e).__name__,e); swing_kural=None; SK={}; REJ={}
for t,r in R.items():
    if 'fd' not in r or t not in D: continue
    try:
        dd=TE.ind(D[t][D[t].index<CUT]); wk=TE.ind(dd.resample('W-FRI').agg({'Open':'first','High':'max','Low':'min','Close':'last','Volume':'sum'}).dropna())
        h1=TE.ind(D1[t]) if t in D1 else None; h4=TE.ind(TE.to4h(D1[t])) if t in D1 else None
        tr_d,tr_w=TE.trend(dd),TE.trend(wk); tr_4=TE.trend(h4) if h4 is not None else 0
        cand=[]
        if h1 is not None: cand+= [('gunluk',s_,h1,True) for s_ in TE.setup(h1,tr_4,1.5,'1 saatlik')]
        if h4 is not None: cand+= [('haftalik',s_,h4,True) for s_ in TE.setup(h4,tr_d,1.8,'4 saatlik')]
        for s_ in TE.setup(dd,tr_w,2.0,'günlük'):
            if (s_['side']=='LONG' and tr_4>0) or (s_['side']=='SHORT' and tr_4<0): s_['score']+=5; s_['why']+=' · 4 saatlik teyit'
            elif (s_['side']=='LONG' and tr_4<0) or (s_['side']=='SHORT' and tr_4>0): s_['why']+=' · 4 saatlik henüz ters (zamanlama bekle)'
            cand.append(('aylik',s_,dd,False))
        HB={}; P2D={}
        for win,s_,df,intra in cand:
            if win not in HB:
                try: P2D[win]=patterns2.analyze(df.iloc[-160:],(lambda i:int(i.timestamp())) if intra else (lambda i:i.strftime('%Y-%m-%d')))
                except Exception: P2D[win]=None
                try: HB[win]=hb_ta.analyze(df.iloc[-160:],(lambda i:int(i.timestamp())) if intra else (lambda i:i.strftime('%Y-%m-%d')),{'gunluk':'1 saatlik','haftalik':'4 saatlik','aylik':'günlük'}[win])
                except Exception: HB[win]=None
            hbw=HB[win]
            if hbw:
                adj=max(-5,min(5,hbw['info']['score']/4))*(1 if s_['side']=='LONG' else -1); s_['score']+=adj
                if hbw['info']['adx']>=25: s_['why']+=f" · ADX {hbw['info']['adx']:.0f} güçlü trend"
                cf_=[c_ for c_ in hbw['info']['candles'] if c_['status']=='teyitli' and c_['bull']==(s_['side']=='LONG')]
                if cf_: s_['score']+=3; s_['why']+=f" · teyitli {cf_[-1]['name'].lower()}"

            if r['src']=='etf' and s_['side']!='LONG': continue
            if r['src']=='makro' and t not in ('QQQ','SPY','GLD','SLV','BTC-USD'): continue
            if s_.get('t1') is not None and s_.get('t2') is not None and ((s_['side']=='LONG' and s_['t2']<s_['t1']) or (s_['side']=='SHORT' and s_['t2']>s_['t1'])): s_['t1'],s_['t2']=s_['t2'],s_['t1']
            if r['src'] in ('izleme','tarama'):
                if s_['side']=='SHORT': continue                      # sınamada açığa satış kurulumları her yıl zarar etti
                e_,b_,ned_=_beklenti(s_,df,dd,r['atrp'],win=='aylik')
                if b_[1] in ('zayıf','orta'): continue                # sınamada beklentisi sıfıra yakın; 'orta' bant da üç pencerede, iki dönemde ortalamayı düşürdü (Motor-ABD sınaması, 12 Ara 2026)
                if win!='aylik' and s_['type']=='Tetik bekliyor': continue   # 1s/4s 'tetik bekliyor' kurulumları iki dönemde de başa baş/ekside (−0,05R / −0,01R)
                s_['eski_puan']=s_['score']; s_['score']=float(round(50+150*(e_-BEKLENTI0)+min(s_['rr'],4)))
                s_['expR']=float(e_); s_['bant']=b_[1]
                if win=='gunluk' and abs(s_['entry']-s_['stop'])/s_['entry']<MIN_STOP_GUNLUK: continue
                if win=='aylik': s_['why']+=(' · sınama bandı %s: benzer kurulumlar ortalama +%.2fR, %%%d kazanan'%(b_[1],b_[2],round(b_[3]*100))).replace('.',',')+((' ('+', '.join(ned_)+')') if ned_ else '')
                else:
                    pw=TRADE_TEST['pencere'][win]; s_['why']+=(' · sınamada bu pencere: ortalama %+.2fR, %%%d kazanan'%(pw['R'],round(pw['kazan']*100))).replace('.',',')
            tp=abs(s_['t2']/s_['entry']-1)
            if tp<MIN_HEDEF[win]: continue
            bt=_beta(t) if r['src']!='etf' else None
            if r['src'] in ('izleme','tarama'):
                if r['atrp']<MIN_ATR or not ((bt is not None and bt>=MIN_BETA) or r['atrp']>=HIZLI_ATR): continue
            s_['tp']=float(tp); s_['beta']=bt
            rk=riskp(t,r)
            s_.update(t=t,src=r['src'],under=r.get('under',''),sector=r.get('sector',''),name=MN.get(t,''),cls=r['cls'],close=float(df.Close.iloc[-1]),mtf=r['ts']['mtf'],risk=bool(rk),rk=rk)
            if swing_kural and r['src'] in ('izleme','tarama') and s_['side']=='LONG':
                try:
                    s_['kural']=swing_kural.degerlendir(s_,SK.get(t),REJ,win,None,CUT)
                    if s_['kural']['piyango'] and not s_['risk']: s_['risk']=True; s_['rk']='piyango profili: '+s_['kural']['neden']     # rapordaki eleme: normal listeden çıkar, Riskli'ye taşı
                except Exception: pass
            W[win].append(s_)
            fn=f"{OUT}/tf/{win}_{t}.json"
            if not os.path.exists(fn):
                bj=bars_json(df,intra)
                if hbw:
                    pw=P2D.get(win) or {'lines':[],'markers':[],'levels':[],'texts':[]}
                    bj['spec']=dict(lines=hbw['lines']+pw['lines'],markers=sorted(hbw['markers']+pw['markers'],key=lambda m:m['time']),levels=hbw['levels']+pw['levels']); bj['hb']=pw['texts']+hbw['texts']
                json.dump(clean(bj),open(fn,'w'),separators=(',',':'))
    except Exception as e: print('trade hatası',t,e)
TR={}
for win,L in W.items():
    L.sort(key=lambda s:(-s['score'],-s['rr']))
    stock=[s for s in L if s['src'] not in ('etf',) and not s['risk']]; rk=[s for s in L if s['risk']]
    TR[win]=dict(long=_cesitli([s for s in stock if s['side']=='LONG'],15),short=_cesitli([s for s in stock if s['side']=='SHORT'],12),etf=[s for s in L if s['src']=='etf'][:10],
                 risk=_cesitli([s for s in rk if s['side']=='LONG'],12)+_cesitli([s for s in rk if s['side']=='SHORT'],6))
if swing_kural:      # bilanço tarihi: yalnızca listeye giren hisseler için (az sayıda istek)
    try:
        LT_=sorted({s['t'] for d in TR.values() for k in d for s in d[k] if s.get('kural')}); BIL=swing_kural.bilanco(LT_)
        for w_,d in TR.items():
            for k in d:
                for s in d[k]:
                    if s.get('kural'): s['kural']=swing_kural.degerlendir(s,SK.get(s['t']),REJ,w_,BIL.get(s['t']),CUT)
    except Exception as e: print('bilanço tarihleri alınamadı',type(e).__name__)
keep={f"{w}_{s['t']}.json" for w,d in TR.items() for k in d for s in d[k]}
for fn in os.listdir(OUT+'/tf'):
    if fn not in keep: os.remove(f"{OUT}/tf/{fn}")
# ---------- uzun vade alım listesi ----------
LT=longterm.update(R,EXT,today=CUT,force=os.environ.get('LT_FORCE')=='1')
ltm=[]
for t,m in LT['members'].items():
    r=R.get(t); 
    if not r: continue
    d=r.get('fd') or {}; e=EXT.get(t) or {}; f=F.get(t) or {}
    ltm.append(dict(t=t,src=r['src'],cls=r['cls'],close=r['price'],added=m['added'],price_add=m['price_add'],zones=m['zones'],targets=m['targets'],stop=m['stop'],why=m['why'],
                    fs=r.get('fs'),fs2=r.get('fs2'),tscore=r['tscore'],mtf=r['ts']['mtf'],yoy=d.get('yoy'),om=d.get('om'),gm=d.get('gm'),pe=d.get('pe'),ps=d.get('ps'),pfcf=d.get('pfcf'),mcap=d.get('mcap'),
                    fpe=e.get('fpe'),pt=e.get('pt'),cons=e.get('cons'),n=e.get('n'),fsrc=f.get('src')))
ltm.sort(key=lambda x:-(x['fs2'] if x.get('fs2') is not None else (x['fs'] or 0)))
riskl=[x for x in rows if x.get('risk')]
qq=D['QQQ'].dropna(); qq=qq[qq.index<CUT]
regime=dict(qqq=qq.Close.iloc[-1],s50=qq.Close.rolling(50).mean().iloc[-1],s200=qq.Close.rolling(200).mean().iloc[-1])
_sn=[]
for _t,_v in NEWS.items():
    if _t=='_market' or _t not in R or R[_t]['src'] not in ('izleme','tarama'): continue
    for _x in (_v.get('news') or [])[:2]:
        if _x.get('ts') and _x['ts']>dt.datetime.utcnow().timestamp()-4*86400: _sn.append(dict(t=_t,**_x))
_sn.sort(key=lambda x:-x['ts'])
NWS=dict(market=(NEWS.get('_market') or {}).get('news',[])[:40],stocks=_sn[:120])
CPF=key_pf.update(R,F,EXT,NEWS,today=CUT)
import re as _re
try: APPV=_re.search(r"const APPV='([^']+)'",open(os.path.join(os.path.dirname(os.path.abspath(OUT)),'app.js')).read()).group(1)
except Exception: APPV=None
try:
    import takip; TAKIP=takip.guncelle(TR,D,CUT,R)
except Exception as e: print('takip yazılamadı',type(e).__name__,e); TAKIP={}
summ=dict(swing=REJ,takip=TAKIP,appver=APPV,trade_test=TRADE_TEST,yon=yon.export(),gurus=funds.export(R),claude_pf=CPF,news=NWS,built=dt.datetime.utcnow().strftime('%Y-%m-%dT%H:%MZ'),close_date=str(qq.index[-1].date()),regime=regime,macro=macro,rows=rows,trades=TR,longterm=dict(members=ltm,log=LT['log'][:40],last_eval=LT['last_eval']),risk=riskl)
json.dump(clean(summ),open(f'{OUT}/summary.json','w'),ensure_ascii=False,separators=(',',':'))
print('yazıldı:',len(rows),'satır,',len(macro),'makro ·',{w:{k:len(v) for k,v in d.items()} for w,d in TR.items()},'· uzun vade',len(ltm))
