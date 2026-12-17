import json, urllib.request
B='https://erdeemmyy.github.io/piyasa-app/data/'
g=lambda u: json.load(urllib.request.urlopen(B+u,timeout=60))
S=g('summary.json'); print('built',S.get('built'),'rejim',json.dumps(S.get('swing',{}).get('mod')),json.dumps(S.get('yon',{}).get('ozet') if isinstance(S.get('yon'),dict) else None)[:300])
row={r['t']:r for r in S.get('rows',[])}
def ts(s,p):
    L=s['side']=='LONG';E=s['entry'];band=max(0.35*(s.get('atr') or 0),E*0.004)
    if s.get('izleme'): return 'İZLEME'
    if (p<=s['stop']) if L else (p>=s['stop']): return 'STOP'
    if (p>=s['t2']) if L else (p<=s['t2']): return 'HEDEF 2'
    if (p>=s['t1']) if L else (p<=s['t1']): return 'H1'
    if s.get('pending'): return 'TETİKLENDİ' if ((p>=E) if L else (p<=E)) else 'BEKLE'
    if abs(p-E)<=band: return 'AL'
    if (p>E) if L else (p<E): return 'KAÇTI' if abs(p-E)/abs(s['t1']-E)>0.5 else 'AL (yakın)'
    return 'BEKLE'
TK=S.get('takip',{}); cnt={}; ornek=[]
for w in ('gunluk','haftalik','aylik'):
    d=S['trades'].get(w,{}); acik={(k['t'],k['side']):k for k in (TK.get(w) or {}).get('acik',[])}
    for grp in ('long','short','etf','risk'):
        for s in d.get(grp,[]):
            p=(row.get(s['t']) or {}).get('close') or s.get('close'); k=acik.get((s['t'],s['side']))
            tav=k.get('tavsiye') if k else None; st=ts(s,p)
            if s['t'] in ('IRDM','RVTY','HUM'):
                print('\n==',w,grp,s['t'],'liste/ilk3 etiketi(takip):',tav,'| hisse sayfası tradeStatus(fiyat):',st,'| fiyat',p,'giriş',s['entry'],'stop',s['stop'],'H1',s['t1'],'H2',s['t2'],'tip',s.get('type'),'pending',s.get('pending'),'atr',s.get('atr'))
                if k: print('   takip:',{x:k.get(x) for x in ('durum','tavsiye','giris','giris_t','sinyal','acildi','bitis','kv','w_eski')})
            if tav in ('AL','TUT') and st not in ('AL','AL (yakın)','H1','HEDEF 2','STOP'):
                cnt[(tav,st)]=cnt.get((tav,st),0)+1; ornek.append(f"{w}:{s['t']}:{tav}->{st}")
print('\nTUTARSIZ (takip AL/TUT ama sayfa başka):',sum(cnt.values()),{f'{a}->{b}':v for (a,b),v in cnt.items()}); print(ornek)
D=g('t/IRDM.json'); print('\nIRDM hb metinleri:'); [print(' -',x) for x in (D.get('hb') or [])]
print('hbi mumlar:',json.dumps((D.get('hbi') or {}).get('candles'),ensure_ascii=False)[:800])
for z in ('bist/','kripto/'):
    try:
        S2=g(z+'summary.json'); r2={r['t']:r for r in S2.get('rows',[])}; T2=S2.get('takip',{}); n=0
        for w in ('haftalik','aylik'):
            ac={(k['t'],k['side']):k for k in (T2.get(w) or {}).get('acik',[])}
            for grp in ('long','short','etf','risk'):
                for s in S2['trades'].get(w,{}).get(grp,[]):
                    k=ac.get((s['t'],s['side'])); p=(r2.get(s['t']) or {}).get('close') or s.get('close')
                    if k and k.get('tavsiye') in ('AL','TUT') and ts(s,p) not in ('AL','AL (yakın)','H1','HEDEF 2','STOP'): n+=1
        print(z,'tutarsız',n)
    except Exception as e: print(z,e)
