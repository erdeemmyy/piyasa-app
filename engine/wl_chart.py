import numpy as np, pandas as pd
from wl_engine import ind
from tvchart import render
BUY='#2962FF'; SELL='#089981'; STOP='#B71C1C'; PAT='#131722'; UPC='#2962FF'; DNC='#ef5350'; ORG='#FF6D00'
PUR='#8E24AA'
def arc(df,li,bi,ri,lv,rv,bv,d,xmax=None):
    """yarım daire/elips yay: sol kenar -> dip -> sağ kenar, her bar için bir nokta"""
    pts=[]
    for x in range(li,min(ri,xmax if xmax is not None else ri)+1):
        rim=lv+(rv-lv)*(x-li)/max(ri-li,1); D=(lv+(rv-lv)*(bi-li)/max(ri-li,1))-bv
        u=(x-bi)/max(bi-li,1) if x<bi else (x-bi)/max(ri-bi,1)
        u=min(1.0,abs(u)); y=rim-D*np.sqrt(max(0.0,1-u*u))
        pts.append((d(x),float(y)))
    return pts
def pick_pats(r):
    out=[]; seen=set()
    pri=lambda p:(0 if p['type'] in('cup','saucer','bflag','sflag') else 1)
    for p in sorted(r['pats'],key=lambda p:(pri(p),-p['score'])):
        if p['type'] in seen: continue
        if p['type'] in ('dbot','dtop','hs','ihs','asc','desc','sym','rect') and any(q['type'] in ('dbot','dtop','hs','ihs','asc','desc','sym','rect') for q in out): continue
        out.append(p); seen.add(p['type'])
        if len(out)==2: break
    return out
def build_spec(t,df,r,swing_levels=False):
    d=lambda i: df.index[int(i)].strftime('%Y-%m-%d')
    n=len(df); polys=[]; lines=[]; boxes=[]; markers=[]; levels=[]
    for p in pick_pats(r):
        ty=p['type']
        if ty in ('cup','saucer'):
            li,bi,ri,bv=p['li'],p['bi'],p['ri'],p['bv']
            lv=p['lv']; rv=p.get('rv',p['rim'])
            if ty=='saucer':
                s0,W,A,B,C0=p['fit']; xs=np.linspace(-1,1,W); off=(bv-min(A*xs*xs+B*xs+C0)) if p['bull'] else (bv-max(A*xs*xs+B*xs+C0))
                polys.append(dict(pts=[(d(s0+j),float(A*xs[j]**2+B*xs[j]+C0+off)) for j in range(W)],color=ORG if p['bull'] else DNC,width=4))
            else:
                polys.append(dict(pts=arc(df,li,bi,ri,lv,rv,bv,d,xmax=n-1),color=ORG,width=4))
            lines.append(dict(p1=(d(li),p['rim']),p2=(d(n-1),p['rim']),color=PAT,width=2))
            if ty=='cup':
                markers+=[dict(time=d(bi),position='belowBar',shape='arrowUp',color=ORG,text='Fincan'),dict(time=d(li),position='aboveBar',shape='arrowDown',color=PAT,text='Sol kenar'),dict(time=d(ri),position='aboveBar',shape='arrowDown',color=PAT,text='Sağ kenar')]
                if p['handle']:
                    hs,he,hl=p['handle']; hli=hs+int(np.argmin(df.Low.values[hs:he+1]))
                    if hli>hs and he>hli:
                        polys.append(dict(pts=arc(df,hs,hli,he,rv,float(max(df.High.values[he],df.Close.values[he])),hl,d),color=PUR,width=4))
                    markers.append(dict(time=d(hli),position='belowBar',shape='arrowUp',color=PUR,text='Kulp'))
                    if 'KIRILDI' in p['name']: markers.append(dict(time=d(he),position='aboveBar',shape='circle',color=SELL,text='Kırılım'))
            else:
                markers+=[dict(time=d(bi),position=('belowBar' if p['bull'] else 'aboveBar'),shape=('arrowUp' if p['bull'] else 'arrowDown'),color=ORG if p['bull'] else DNC,text=('Çanak dip' if p['bull'] else 'Ters çanak'))]
            if p.get('target'): levels.append(dict(price=float(p['target']),color=ORG,title='Formasyon hedefi',dashed=True))
        elif ty in ('dbot','dtop'):
            p1,pm,p2=p['p1'],p['pm'],p['p2']
            polys.append(dict(pts=[(d(p1[0]),p1[2]),(d(pm[0]),pm[2]),(d(p2[0]),p2[2])],color=ORG,width=2))
            lines.append(dict(p1=(d(pm[0]),pm[2]),p2=(d(n-1),pm[2]),color=PAT,width=2))
            pos='belowBar' if ty=='dbot' else 'aboveBar'; sh='arrowUp' if ty=='dbot' else 'arrowDown'
            markers+=[dict(time=d(p1[0]),position=pos,shape=sh,color=ORG,text=('Dip 1' if ty=='dbot' else 'Tepe 1')),dict(time=d(p2[0]),position=pos,shape=sh,color=ORG,text=('Dip 2' if ty=='dbot' else 'Tepe 2')),
                      dict(time=d(pm[0]),position=('aboveBar' if ty=='dbot' else 'belowBar'),shape='circle',color=PAT,text='Boyun')]
        elif ty in ('hs','ihs'):
            pts=p['pts']; polys.append(dict(pts=[(d(q[0]),q[2]) for q in pts],color=ORG,width=2))
            b,dd=p['neck']; lines.append(dict(p1=(d(b[0]),b[2]),p2=(d(dd[0]),dd[2]),extend=True,color=PAT,width=2))
            pos='aboveBar' if ty=='hs' else 'belowBar'; sh='arrowDown' if ty=='hs' else 'arrowUp'
            for q,lab in zip([pts[0],pts[2],pts[4]],['Sol omuz','Baş','Sağ omuz']): markers.append(dict(time=d(q[0]),position=pos,shape=sh,color=ORG,text=lab))
        elif ty in ('asc','desc','sym'):
            hs,ls=p['hs'],p['ls']
            if ty=='asc': lines.append(dict(p1=(d(hs[0][0]),p['top']),p2=(d(n-1),p['top']),color=PAT,width=2))
            else: lines.append(dict(p1=(d(hs[0][0]),hs[0][2]),p2=(d(hs[-1][0]),hs[-1][2]),extend=True,color=PAT,width=2))
            if ty=='desc': lines.append(dict(p1=(d(ls[0][0]),p['bot']),p2=(d(n-1),p['bot']),color=PAT,width=2))
            else: lines.append(dict(p1=(d(ls[0][0]),ls[0][2]),p2=(d(ls[-1][0]),ls[-1][2]),extend=True,color=PAT,width=2))
            markers.append(dict(time=d(hs[0][0]),position='aboveBar',shape='arrowDown',color=ORG,text=p['name']))
        elif ty=='rect':
            boxes.append(dict(t1=d(p['start']),t2=d(n-1),top=p['top'],bottom=p['bot'],color=PAT))
            markers.append(dict(time=d(p['start']),position='aboveBar',shape='arrowDown',color=ORG,text='Dikdörtgen'))
        elif ty in ('bflag','sflag'):
            pi,ph,fs=p['pi'],p['ph'],p['fs']; bull=ty=='bflag'
            y0=df.Low.values[pi] if bull else df.High.values[pi]; y1=df.High.values[ph] if bull else df.Low.values[ph]
            col=SELL if bull else DNC
            polys.append(dict(pts=[(d(pi),float(y0)),(d(ph),float(y1))],color=col,width=5))
            m,uh,ul=p['m'],p['uh'],p['ul']
            lines.append(dict(p1=(d(fs),float(uh+m*fs)),p2=(d(n-1),float(uh+m*(n-1))),color=col,width=3))
            lines.append(dict(p1=(d(fs),float(ul+m*fs)),p2=(d(n-1),float(ul+m*(n-1))),color=col,width=3))
            markers.append(dict(time=d(pi),position=('belowBar' if bull else 'aboveBar'),shape=('arrowUp' if bull else 'arrowDown'),color=col,text='Direk'))
            markers.append(dict(time=d(ph),position=('aboveBar' if bull else 'belowBar'),shape='circle',color=col,text=('Boğa bayrağı' if bull else 'Ayı bayrağı')))
            levels.append(dict(price=float(p['target']),color=col,title='Bayrak hedefi',dashed=True))
    for tl,col in [(r['up'],UPC),(r['dn'],DNC)]:
        if tl:
            i1=tl['i1']; lines.append(dict(p1=(d(i1),tl['y1']),p2=(d(n-1),tl['now']),color=col,width=2))
    sw=r['swing']
    if swing_levels and sw:
        c_e=BUY if sw['side']=='LONG' else STOP
        levels=[dict(price=sw['entry'],color=c_e,title=('Giriş ' if sw['side']=='LONG' else 'Short ')+f"{sw['entry']:.2f}"),dict(price=sw['stop'],color=PAT if sw['side']=='SHORT' else STOP,title=f"Stop {sw['stop']:.2f}"),
                dict(price=sw['t1'],color=SELL,title=f"H1 {sw['t1']:.2f}"),dict(price=sw['t2'],color=SELL,title=f"H2 {sw['t2']:.2f}",dashed=False)]
    else:
        for k,(y,lab) in enumerate(r['buys']): levels.append(dict(price=y,color=BUY,title=f"A{k+1} {y:.2f}"))
        for k,(y,lab) in enumerate(r['sells']): levels.append(dict(price=y,color=SELL,title=f"S{k+1} {y:.2f}",dashed=(k<len(r['sells'])-1)))
        levels.append(dict(price=r['stop'],color=STOP,title=f"Stop {r['stop']:.2f}"))
    markers.sort(key=lambda m:m['time'])
    return dict(polys=polys,lines=lines,boxes=boxes,levels=levels,markers=markers)
def chart(t,raw,r,out,cutoff=None,width=1400,height=860,fmt='png',scale=2,swing_levels=False,name=''):
    df=ind(raw.dropna(subset=['Close'])); df=df[df.index<cutoff] if cutoff else df
    spec=build_spec(t,df,r,swing_levels)
    # window: from earliest drawn object - 15 bars, at least 130 bars, at most 260
    first=len(df)-130
    cand=[]
    for p in pick_pats(r):
        for k in ('li','start','pi','hs_'):
            if k in p: cand.append(p[k])
        for k in ('p1',):
            if k in p: cand.append(p[k][0])
        if 'pts' in p: cand.append(p['pts'][0][0])
        if 'hs' in p: cand.append(min(p['hs'][0][0],p['ls'][0][0]))
    for tl in (r['up'],r['dn']):
        if tl: cand.append(tl['i1'])
    if cand: first=min(first,min(cand)-15)
    first=max(first,len(df)-260,0)
    v=df.iloc[first:]
    # drop drawings that start before window
    t0=v.index[0].strftime('%Y-%m-%d')
    for L in spec['lines']:
        if L['p1'][0]<t0: L['p1']=(t0,L['p1'][1]) if L['p1'][1]==L['p2'][1] else L['p1']
    spec['lines']=[L for L in spec['lines'] if L['p1'][0]>=t0]
    spec['polys']=[P for P in spec['polys'] if P['pts'][0][0]>=t0]
    spec['markers']=[m for m in spec['markers'] if m['time']>=t0]
    L_=v.iloc[-1]; P_=v.iloc[-2]
    spec['title']=f'{t} · 1G'; spec['subtitle']=f"{name}  A {L_.Open:.2f}  Y {L_.High:.2f}  D {L_.Low:.2f}  K {L_.Close:.2f}  {(L_.Close/P_.Close-1)*100:+.2f}%"
    # TrendSpider tarzı katmanlar: çapalı VWAP, hacim profili POC, mum formasyonları
    try:
        import ts_feat
        f=r.get('ts') or ts_feat.features(df,r)
        for key,col,lab in (('low','#0E7C86','AVWAP dip'),('high','#C2185B','AVWAP tepe')):
            a=f['av'].get(key)
            if a:
                srs=a['series']; srs=srs[srs.index>=v.index[0]]
                if len(srs)>2: spec['polys'].append(dict(pts=[(i.strftime('%Y-%m-%d'),float(y)) for i,y in srs.items()],color=col,width=2,dashed=True))
        if f.get('vp'): spec['levels'].append(dict(price=f['vp']['poc'],color='#C08A1E',title='POC',dashed=True))
        for cd in f.get('candles',[]):
            if cd['bull'] is None: continue
            tdt=df.index[cd['i']].strftime('%Y-%m-%d')
            if tdt>=v.index[0].strftime('%Y-%m-%d'):
                spec['markers'].append(dict(time=tdt,position='belowBar' if cd['bull'] else 'aboveBar',shape='arrowUp' if cd['bull'] else 'arrowDown',color='#15803D' if cd['bull'] else '#B91C1C',text=cd['name'][:14]))
        spec['markers'].sort(key=lambda m:m['time'])
    except Exception as e: print('ts katman hatası',t,e)
    render(v,spec,out,width,height,fmt=fmt,scale=scale)
