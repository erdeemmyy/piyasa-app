import pandas as pd, numpy as np
from swing import veri, stratejiler as st, backtest as bt
from calistir_backtest import faktor_tablosu
smap=veri.sektor_haritasi(); sek=veri.sektor_kapanis(); durum=veri.piyasa_durumu()
p1=veri.panel_yukle('data/evren1.pkl'); spy=p1['Close']['SPY']
out=[]
for ev in ['evren1','evren2']:
    px=veri.panel_yukle(f'data/{ev}.pkl')
    px={k:v.drop(columns=[c for c in ['SPY','QQQ','IWM','DIA','^VIX'] if c in v.columns]) for k,v in px.items()}
    B=st.hazirla(px, faktor_tablosu(px['Close'],smap,sek), spy, durum=durum, sektor=smap)
    rj=B['rejim']; lo=st._yay(rj.map(lambda x: st.LONG_BETA[x][0]),B['C']); hi=st._yay(rj.map(lambda x: st.LONG_BETA[x][1]),B['C'])
    beta_ok=(B['beta252']>=lo)&(B['beta252']<=hi)
    maskeler={'yok':None,'piyango':~B['piyango'],'beta':beta_ok,'sektor3':'S','hepsi':st.long_kurallari(B)}
    for ad in ['gunluk_donus','haftalik_artik_donus','aylik_momentum']:
        sk,p=st.STRATEJILER[ad](B)
        for mn,mk in maskeler.items():
            pp=dict(p); s2=sk
            if isinstance(mk,str): pp['sektor_siniri']=3
            elif mk is not None: s2=sk.where(mk)
            if mn=='hepsi': pp['sektor_siniri']=3
            gz='kapanis' if ad=='gunluk_donus' else 'acilis'
            for dn,(b,e) in {'2001-18':('2001','2018-12-31'),'2019-26':('2019','2026-12-31')}.items():
                r,i,m=bt.calistir(B,s2,pp,bas=b,bit=e,giris_zamani=gz)
                o=bt.ozet(r,i,m); out.append(dict(ev=ev[-1],s=ad,maske=mn,donem=dn,getiri=o['yillik_getiri'],sharpe=o['sharpe'],mdd=o['azami_dusus']))
D=pd.DataFrame(out)
print(D.pivot_table(index=['s','maske'],columns=['donem','ev'],values='sharpe').round(2).to_string())
print(D.pivot_table(index=['s','maske'],columns=['donem','ev'],values='mdd').round(2).to_string())
D.to_csv('sonuclar/kural_ablasyon.csv',index=False)
