import pandas as pd, numpy as np, warnings; warnings.filterwarnings('ignore')
from wl_engine import *
ETF={'DRAM','NASA','ARKK','ARKG','GLD'}
def analyze(t,raw,cutoff=None,qqq3=0.0):
    raw=raw.dropna(subset=['Close'])
    live=float(raw.Close.iloc[-1])
    df=raw[raw.index<cutoff] if cutoff else raw
    df=ind(df); n=len(df); L=df.iloc[-1]; P=df.iloc[-2]; price=float(L.Close); atr=float(L.ATR); atrp=atr/price
    w=weekly(df); W=w.iloc[-1]
    piv=zigzag(df.iloc[-300:].reset_index(drop=False).set_index(df.index[-min(300,n):]),max(0.05,2.2*atrp)) if n>=30 else []
    # zigzag indices relative to last 300 window -> convert to absolute
    off=n-min(300,n); piv=[(i+off,k,y) for (i,k,y) in piv]
    pats=detect(df,piv) if n>=60 else []
    up=trendlines(df,piv,'L'); dn=trendlines(df,piv,'H')
    sup,res=levels(df,piv,price,atr); fb=fib(df) if n>=60 else None
    s200=float(L.SMA200) if pd.notna(L.SMA200) else np.nan; s50=float(L.SMA50) if pd.notna(L.SMA50) else np.nan
    wtrend_up= pd.notna(W.SMA40) and W.Close>W.SMA40 and w.SMA40.iloc[-1]>=w.SMA40.iloc[-5]
    wtrend_dn= pd.notna(W.SMA40) and W.Close<W.SMA40 and w.SMA40.iloc[-1]<w.SMA40.iloc[-5]
    lt_up = pd.notna(W.SMA40) and w.SMA40.iloc[-1]>=w.SMA40.iloc[-9]   # 40w MA rising over 2 months
    # ---- candidate supports (buy) / resistances (sell)
    cands=[]
    for c in sup[:4]: cands.append((c['y'],f"destek ({c['n']} temas)" if c['n']>1 else 'önceki dip'))
    if pd.notna(s200) and s200<price: cands.append((s200,'SMA200'))
    if pd.notna(s50) and s50<price: cands.append((s50,'SMA50'))
    if fb:
        for k,lab in [('f382','Fib %38,2'),('f50','Fib %50'),('f618','Fib %61,8')]:
            if fb[k]<price*0.995: cands.append((fb[k],lab))
    if up and up['now']<price: cands.append((up['now'],f"yükselen TL ({up['touches']} temas)"))
    cands=[c for c in cands if c[0]>=price*0.62]
    cands.sort(key=lambda c:-c[0])
    # merge within 1 ATR
    buys=[]
    for y,lab in cands:
        if buys and abs(buys[-1][0]-y)<=0.9*atr: buys[-1]=( (buys[-1][0]+y)/2, buys[-1][1]+' + '+lab)
        else: buys.append((y,lab))
    buys=buys[:3]
    rcands=[(c['y'],f"direnç ({c['n']} temas)" if c['n']>1 else 'önceki tepe') for c in res[:4]]
    if pd.notna(s200) and s200>price: rcands.append((s200,'SMA200'))
    if pd.notna(s50) and s50>price: rcands.append((s50,'SMA50'))
    hi52=float(df.High.iloc[-252:].max()); 
    if hi52>price*1.01: rcands.append((hi52,'52h zirve'))
    if dn and dn['now']>price: rcands.append((dn['now'],f"düşen TL ({dn['touches']} temas)"))
    pat=pats[0] if pats else None
    if pat and pat.get('target') and pat['bull'] and pat['target']>price: rcands.append((pat['target'],'formasyon hedefi'))
    rcands=[c for c in rcands if c[0]<=price*1.8]; rcands.sort(key=lambda c:c[0])
    sells=[]
    for y,lab in rcands:
        if sells and abs(sells[-1][0]-y)<=0.9*atr: sells[-1]=((sells[-1][0]+y)/2,sells[-1][1]+' + '+lab)
        else: sells.append((y,lab))
    sells=sells[:3]
    stop=(buys[-1][0]-1.0*atr) if buys else price-2.5*atr
    # ---- metrics
    rs3=((price/float(df.Close.iloc[-64])-1)-qqq3)*100 if n>64 else np.nan
    d200=(price/s200-1)*100 if pd.notna(s200) else np.nan
    dist_a1=(price/buys[0][0]-1)*100 if buys else np.nan
    vol_ratio=float(L.Volume/L.VMA) if L.VMA else np.nan
    # tech score
    ts=0
    ts+=15 if wtrend_up else (0 if wtrend_dn else 7)
    ts+=10 if pd.notna(s200) and price>s200 else 0
    ts+=8 if pd.notna(s50) and price>s50 else 0
    ts+=7 if L.HIST>P.HIST else 0
    ts+=5 if L.HIST>0 else 0
    ts+=8 if pd.notna(W.HIST) and W.HIST>w.HIST.iloc[-2] else 0
    ts+= (np.clip(rs3,-20,20)/2+10) if pd.notna(rs3) else 10
    ts+=10 if 40<L.RSI<68 else (-5 if L.RSI>=75 else 0)
    if pat: ts+= 10 if pat['bull'] else (-10 if pat['bull'] is False else 0)
    ts=float(np.clip(ts,0,100))
    # ---- classification (Murphy: haftalık yön + günlük zamanlama, R/Ö >= 2)
    near = lambda lvl: abs(price-lvl)<=max(1.0*atr,0.03*price)
    rr = lambda e,s,t: (t-e)/(e-s) if e>s and t>e else np.nan
    rrs= lambda e,s,t: (e-t)/(s-e) if s>e and t<e else np.nan
    strong_sup = buys and any(k in buys[0][1] for k in ('SMA200','Fib %50','Fib %61,8','temas','TL'))
    bear_active = pat is not None and pat['bull'] is False
    bull_active = pat is not None and pat['bull'] is True
    bear_any = any(q.get('bull') is False for q in pats)   # ters çanak, ayı bayrağı, OBO, ikili tepe vb.
    bull_any = any(q.get('bull') is True for q in pats)
    macd_up = L.HIST>P.HIST
    swing=None; cands=[]
    # L1: boğa formasyonu kırıldı / tetikte
    if bull_active and not wtrend_dn and not (bear_any and not bull_active) and pat.get('target'):
        done=('KIRILDI' in pat['name'] or 'TAMAMLANDI' in pat['name'])
        if done or price>=pat['trigger']*0.96:
            e=price if done else pat['trigger']; s_=max(min(pat['stop'],e-1.0*atr),e*0.85); t_=pat['target']
            cands.append(dict(side='LONG',entry=e,stop=s_,t1=min([x for x,_ in sells if x>e*1.02]+[t_]),t2=t_,rr=rr(e,s_,t_),why=pat['name']+(' — tetik bekleniyor' if not done else '')))
    # L2: yükselen trendde desteğe/TL'ye geri çekilme + MACD dönüşü
    if wtrend_up and not bear_any and buys and near(buys[0][0]) and strong_sup and macd_up and 38<=L.RSI<=62 and sells:
        e=price; s_=buys[0][0]-1.0*atr; t_=sells[1][0] if len(sells)>1 else sells[0][0]
        cands.append(dict(side='LONG',entry=e,stop=s_,t1=sells[0][0],t2=t_,rr=rr(e,s_,t_),why='yükselen trendde desteğe geri çekilme ('+buys[0][1].split(' + ')[0]+')'))
    # S1: ayı formasyonu tamamlandı/tetikte
    if bear_active and not wtrend_up and pat.get('target'):
        done='TAMAMLANDI' in pat['name']
        if done or price<=pat['trigger']*1.04:
            e=price if done else pat['trigger']; s_=min(max(pat['stop'],e+1.0*atr),e*1.15); t_=pat['target']
            cands.append(dict(side='SHORT',entry=e,stop=s_,t1=max([x for x,_ in buys if x<e*0.98]+[t_]),t2=t_,rr=rrs(e,s_,t_),why=pat['name']+(' — tetik bekleniyor' if not done else '')))
    # S2: düşen trendde dirence (düşen TL / EMA20 / SMA50) yükseliş
    if wtrend_dn and not macd_up and buys:
        rlev=None
        if dn and price>=dn['now']*0.96 and price<=dn['now']*1.01: rlev=(dn['now'],f"düşen TL ({dn['touches']} temas)")
        elif price>=L.EMA20*0.98 and price<=L.EMA20*1.02: rlev=(float(L.EMA20),'EMA20')
        elif pd.notna(s50) and price>=s50*0.97 and price<=s50*1.01: rlev=(s50,'SMA50')
        if rlev:
            e=price; s_=rlev[0]*1.04+0.5*atr; t_=buys[1][0] if len(buys)>1 else buys[0][0]
            cands.append(dict(side='SHORT',entry=e,stop=s_,t1=buys[0][0],t2=t_,rr=rrs(e,s_,t_),why='düşen trendde dirence yükseliş ('+rlev[1]+')'))
    cands=[c for c in cands if pd.notna(c['rr']) and 1.8<=c['rr']<=8 and abs(c['t2']/c['entry']-1)<=0.45]
    if cands: swing=max(cands,key=lambda c:c['rr'])
    if swing: cls='SWING '+swing['side']
    elif buys and near(buys[0][0]) and lt_up and strong_sup and not bear_any and (pd.isna(s200) or price>=s200*0.93): cls='ALIM BÖLGESİNDE'
    elif ts>=70 and not bear_any: cls='TEKNİK OLUMLU'
    elif ts<35 and wtrend_dn: cls='ZAYIF / BEKLE'
    else: cls='İZLE'
    return dict(t=t,price=price,live=live,chg1=(price/float(P.Close)-1)*100,chg5=(price/float(df.Close.iloc[-6])-1)*100 if n>6 else np.nan,
        rsi=float(L.RSI),atrp=atrp*100,s50=s50,s200=s200,d200=d200,rs3=rs3,hi52=hi52,dhi=(price/hi52-1)*100,vol_ratio=vol_ratio,
        wtrend='↑' if wtrend_up else ('↓' if wtrend_dn else '→'),lt_up=lt_up,tscore=ts,cls=cls,pattern=pat,pats=pats,up=up,dn=dn,buys=buys,sells=sells,stop=stop,
        swing=swing,dist_a1=dist_a1,piv=piv,fib=fb,n=n,macd_up=bool(L.HIST>P.HIST))
