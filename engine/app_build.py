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
import trade_engine as TE, longterm
OUT=sys.argv[1] if len(sys.argv)>1 else '../docs/data'
CUT=sys.argv[2] if len(sys.argv)>2 else (dt.datetime.utcnow()-dt.timedelta(hours=1)).strftime('%Y-%m-%d')
os.makedirs(OUT+'/t',exist_ok=True)
D=pd.read_pickle('wl_daily.pkl'); R=pickle.load(open('wl_res.pkl','rb')); F=pickle.load(open('wl_fund.pkl','rb'))
EXT=json.load(open('ext_mult.json')) if os.path.exists('ext_mult.json') else {}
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
for t,r in R.items():
    if 'fd' not in r: continue
    if r['src']=='etf' and r['cls'] not in LONGCATS: continue
    tech=r['tscore']; fs=r['fs'] if pd.notna(r['fs']) else tech; a=WS.general(r,r['price'])[0]; mt=r['ts']['mtf']['score']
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
    row=dict(t=t,src=r['src'],sector=r.get('sector',''),under=r.get('under',''),cls=r['cls'],puan=puan,mtf=r['ts']['mtf'],tscore=tech,fs=r['fs'],
             close=r['price'],chg1=r['chg1'],chg5=r['chg5'],rsi=r['rsi'],wtrend=r['wtrend'],risk=risk,
             pattern=dict(name=q['name'],bull=q.get('bull'),trigger=q.get('trigger'),target=q.get('target'),stop=q.get('stop')) if q else None,
             swing=r['swing'],buys=r['buys'],sells=r['sells'],stop=r['stop'],poc=(r['ts']['vp'] or {}).get('poc'),
             mcap=d.get('mcap'),yoy=d.get('yoy'),name=MN.get(t,''))
    if t in MN: macro.append(row)
    if r['src']!='makro': rows.append(row)
    # hisse detayı
    try:
        _cap.clear(); wl_chart.chart(t,D[t],r,'x.png',cutoff=CUT,swing_levels=bool(r['swing']))
        v=_cap['v']; spec=_cap['spec']
        bars=[[i.strftime('%Y-%m-%d'),round(float(x.Open),4),round(float(x.High),4),round(float(x.Low),4),round(float(x.Close),4),float(x.Volume)] for i,x in v.iterrows()]
        indc={c:[None if pd.isna(z) else round(float(z),4) for z in v[c]] for c in ('EMA20','SMA50','SMA200','RSI','MACD','SIG','HIST') if c in v}
        f=F.get(t) or {}; Q=f.get('Q')
        det=dict(t=t,bars=bars,ind=indc,spec=spec,texts=ts_feat.texts(r['ts'],r['price']),
                 info=dict(s50=r['s50'],s200=r['s200'],d200=r['d200'],dhi=r['dhi'],atrp=r['atrp'],rs3=r['rs3'],macd_up=r.get('macd_up'),up=r['up'] and r['up']['now'],dn=r['dn'] and r['dn']['now'],pats=[dict(name=p['name'],bull=p.get('bull'),trigger=p.get('trigger'),target=p.get('target')) for p in r['pats'][:3]]),
                 fund=dict(src=f.get('src'),Q=Q.to_dict('records') if isinstance(Q,pd.DataFrame) else [],fd=d,ext=EXT.get(t),fcf_ttm=f.get('fcf_ttm')))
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
        for win,s_,df,intra in cand:
            if r['src']=='etf' and s_['side']!='LONG': continue
            if r['src']=='makro' and t not in ('QQQ','SPY','GLD','SLV','BTC-USD'): continue
            pot=abs(s_['t2']/s_['entry']-1)*100 if s_['entry'] else 0
            s_.update(t=t,src=r['src'],under=r.get('under',''),name=MN.get(t,''),cls=r['cls'],close=float(df.Close.iloc[-1]),mtf=r['ts']['mtf'],risk=False,
                      pot=pot,atrp=float(r.get('atrp') or 0),sector=r.get('sector',''),mcap=(r.get('fd') or {}).get('mcap'))
            W[win].append(s_)
            fn=f"{OUT}/tf/{win}_{t}.json"
            if not os.path.exists(fn): json.dump(clean(bars_json(df,intra)),open(fn,'w'),separators=(',',':'))
    except Exception as e: print('trade hatası',t,e)
TR={}
# yüksek risk / yüksek ödül: H2'ye potansiyel getiri pencere eşiğinin üstünde + oynak (günlük ATR ≥ %3,5) veya küçük/orta ölçekli hisse
RISK_POT={'gunluk':4.0,'haftalik':8.0,'aylik':15.0}
def _risky(s,win):
    if s['src'] in ('etf','makro') or s['pot']<RISK_POT[win] or s['rr']<2.0: return False
    mc=s.get('mcap'); small=mc is not None and not (isinstance(mc,float) and math.isnan(mc)) and mc<25e9
    return s['atrp']>=3.5 or small
for win,L in W.items():
    L.sort(key=lambda s:(-s['score'],-s['rr']))
    stock=[s for s in L if s['src'] not in ('etf',)]
    rk=[s for s in stock if _risky(s,win)]
    for s in rk: s['risk']=True
    rk.sort(key=lambda s:-(s['pot']*min(s['rr'],4)*(0.5+s['score']/200)))
    TR[win]=dict(long=[s for s in stock if s['side']=='LONG'][:15],short=[s for s in stock if s['side']=='SHORT'][:12],etf=[s for s in L if s['src']=='etf'][:10],risk=rk[:15])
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
                    fs=r.get('fs'),tscore=r['tscore'],mtf=r['ts']['mtf'],yoy=d.get('yoy'),om=d.get('om'),gm=d.get('gm'),pe=d.get('pe'),ps=d.get('ps'),pfcf=d.get('pfcf'),mcap=d.get('mcap'),
                    fpe=e.get('fpe'),pt=e.get('pt'),cons=e.get('cons'),n=e.get('n'),fsrc=f.get('src')))
ltm.sort(key=lambda x:-(x['fs'] or 0))
riskl=[x for x in rows if x.get('risk')]
qq=D['QQQ'].dropna(); qq=qq[qq.index<CUT]
regime=dict(qqq=qq.Close.iloc[-1],s50=qq.Close.rolling(50).mean().iloc[-1],s200=qq.Close.rolling(200).mean().iloc[-1])
summ=dict(built=dt.datetime.utcnow().strftime('%Y-%m-%dT%H:%MZ'),close_date=str(qq.index[-1].date()),regime=regime,macro=macro,rows=rows,trades=TR,longterm=dict(members=ltm,log=LT['log'][:40],last_eval=LT['last_eval']),risk=riskl)
json.dump(clean(summ),open(f'{OUT}/summary.json','w'),ensure_ascii=False,separators=(',',':'))
print('yazıldı:',len(rows),'satır,',len(macro),'makro ·',{w:{k:len(v) for k,v in d.items()} for w,d in TR.items()},'· uzun vade',len(ltm))
