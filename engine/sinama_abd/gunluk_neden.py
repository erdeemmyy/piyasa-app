"""Motor-ABD sınaması 15: günlük (1 saatlik) kurulumlar SPY 200 günlük üstündeyken neden kazandırmıyor? (kullanıcı, 15 Ara)
islemler_takip2.csv.gz'deki günlük kurulumlar (uygulamadaki filtreler) yayındaki kuralla yeniden izlenir: kapanışta AL, 10 işlem günü, yarı H1, gerçekçi stop.
SPY 200 üstü/altı ayrı: isabet, ortalama kazanç/kayıp, sahte kırılım (ertesi gün kapanış girişin altında), gece boşluğu payı (stop açılışta boşlukla geçildi),
1. hedefe hiç ulaşmadan stop, en iyi anda kâr (MFE) ve hisse-SPY'ye göre fazla getiri. Çıktı: sonuc_gunluk_neden.json"""
import os, sys, json
import pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import kisa_sinama as K
MAL=0.002
def izle(k,d,spy):
    e,st,t1,t2=k['ref'],k['stop_px'],k['t1'],k['t2']; risk=abs(e-st) or 1e-9; g=e
    i0=d.index.searchsorted(pd.Timestamp(k['gun']),side='right'); b=d.iloc[i0:i0+10]
    if len(b)<10: return None
    O,H,L,C=b.Open.values,b.High.values,b.Low.values,b.Close.values; h1=False; mfe=0.0
    R=lambda x:(((0.5*(t1-g)+0.5*(x-g)) if h1 else (x-g))/risk)-MAL*g/risk
    sahte=bool(C[0]<e); gap1=(O[0]-e)/risk
    out=None
    for i in range(10):
        mfe=max(mfe,(H[i]-g)/risk)
        if O[i]<=st: out=dict(R=R(O[i]),durum='stop',gece=True,gun=i+1); break
        if L[i]<=st: out=dict(R=R(st),durum='stop',gece=False,gun=i+1); break
        if H[i]>=t2: h1=True; out=dict(R=R(t2),durum='h2',gun=i+1); break
        if H[i]>=t1: h1=True
    if out is None: out=dict(R=R(C[-1]),durum='sure',gun=10)
    s0=spy.Close.asof(pd.Timestamp(k['gun'])); s1=spy.Close.asof(b.index[out['gun']-1])
    out.update(h1=h1,sahte=sahte,gap1=gap1,mfe=mfe,hisse_ret=(C[out['gun']-1]/e-1)*100,spy_ret=(s1/s0-1)*100)
    return out
if __name__=='__main__':
    H,D=K.veri(); spy=D['SPY']
    X=pd.read_csv(os.path.join(HERE,'islemler_takip2.csv.gz')); X=X[X.w=='gunluk']
    rows=[]
    for _,k in X.iterrows():
        if k['t'] not in D: continue
        v=izle(k,D[k['t']],spy)
        if v: rows.append(dict(spy200=bool(k['spy200']),**v))
    Y=pd.DataFrame(rows); S={}
    for ad,g in (('spy_ustu',Y[Y.spy200]),('spy_alti',Y[~Y.spy200])):
        kaz=g[g.R>0]; kay=g[g.R<=0]; st=g[g.durum=='stop']
        S[ad]=dict(n=int(len(g)),R=round(g.R.mean(),3),isabet=round(len(kaz)/len(g),3),ort_kazanc=round(kaz.R.mean(),3),ort_kayip=round(kay.R.mean(),3),
                   h2_orani=round((g.durum=='h2').mean(),3),stop_orani=round(len(st)/len(g),3),h1siz_stop=round(((g.durum=='stop')&~g.h1).mean(),3),
                   stop_ilk2gun=round(((g.durum=='stop')&(g.gun<=2)).mean(),3),gece_boslugu_stop_payi=round(float(st.gece.mean()),3) if len(st) else None,
                   gece_boslugu_R_kaybi=round(float((st[st.gece==True].R+1).sum()/len(g)),3),sahte_kirilim=round(g.sahte.mean(),3),
                   sahte_R=round(g[g.sahte].R.mean(),3),gercek_R=round(g[~g.sahte].R.mean(),3),ilk_acilis_bosluk_R=round(g.gap1.mean(),3),
                   mfe_medyan=round(g.mfe.median(),2),hisse_ret=round(g.hisse_ret.mean(),2),spy_ret=round(g.spy_ret.mean(),2))
    json.dump(S,open(os.path.join(HERE,'sonuc_gunluk_neden.json'),'w'),ensure_ascii=False,indent=1); print(json.dumps(S,ensure_ascii=False,indent=1))
