"""erdem 18 Ara: "trend kırılımı olduktan sonra iyi bilanço ... boğa piyasası ... düşük fiyatlı hisseler sağlam kırılım yaptıktan sonra
opsiyon fiyatı da düşükse ona göre opsiyon alınabilir". Kırılım sonrası call sınaması.
Kırılım: kapanış önceki 50 günün en yükseğinin üstünde, hacim ≥1,5× 20g ortalama, kapanış > 200g ort. (sağlam kırılım).
Opsiyon: 3 aylık ATM ve %10 OTM call, Black-Scholes; IV: A) DoltHub gerçek ATM IV (94 büyük hisse, 2019-26),
B) geniş evren (OCC'de en hacimli 600 hisse, 2005-26): IV yerine 20g gerçekleşen oynaklık ×1,15 (yaklaşık; gerçek IV yok).
Maliyet: girişte +%3, çıkışta −%3 prim (alış-satış farkı). Çıkış: 20 ve 40 işlem günü sonra, ya da +%100'de.
Süzgeçler: boğa (SPY>200g), düşük fiyat (<20$), ucuz opsiyon (IV/HV kendi 1 yıllık medyanının altında), bilanço vadede.
Karşılaştırma: aynı hisselerde rastgele gün (kırılım şartı yok, yalnız 200g üstü) → kırılımın katkısı.
NOT: geniş evren bugünkü hisselerden → hayatta kalan yanlılığı; sonuçlar olduğundan iyi görünebilir."""
import os,sys,math,json,numpy as np,pandas as pd,yfinance as yf
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
N=lambda x:0.5*(1+math.erf(x/math.sqrt(2)))
def bs(S,K,T,s):
    if T<=1e-6: return max(S-K,0.0)
    s=max(s,0.05); d1=(math.log(S/K)+0.5*s*s*T)/(s*math.sqrt(T)); return S*N(d1)-K*N(d1-s*math.sqrt(T))
def veri(ts,bas,cache):
    if os.path.exists(cache): return pd.read_pickle(cache)
    P=yf.download(sorted(set(ts)|{'SPY'}),start=bas,auto_adjust=True,progress=False,threads=True)[['Close','Volume']]; P.to_pickle(cache); return P
def calis(ad,ts,bas,ivkay=None):
    P=veri(ts,bas,f'/tmp/occ/k_{ad}.pkl'); C=P['Close']; V=P['Volume']; C.index=V.index=pd.to_datetime(C.index).tz_localize(None)
    spy=C['SPY']; boga=spy>spy.rolling(200).mean()
    E=pd.read_csv(os.path.join(HERE,'veri','earnings.csv.gz'),parse_dates=['date'])
    rng=np.random.default_rng(1); out=[]
    for t in ts:
        if t not in C or C[t].notna().sum()<300: continue
        c=C[t].dropna(); v=V[t].reindex(c.index)
        hv=np.log(c).diff().rolling(20).std()*math.sqrt(252)
        if ivkay is not None:
            iv=ivkay[ivkay.t==t].set_index('date').iv.sort_index()
            if len(iv)<50: continue
            iv=iv.reindex(c.index,method='ffill',tolerance=pd.Timedelta(days=8))
        else: iv=hv*1.15
        oran=(iv/hv); oran_med=oran.rolling(252,min_periods=100).median()
        kir=(c>c.shift(1).rolling(50).max())&(v>=1.5*v.rolling(20).mean())&(c>c.rolling(200).mean())
        ust=(c>c.rolling(200).mean())
        eb=E[E.t==t].date.sort_values().values
        idx=c.index
        for i in range(200,len(idx)-41):
            k=bool(kir.iloc[i]); r=(not k) and bool(ust.iloc[i]) and rng.random()<0.03
            if not (k or r): continue
            s0=iv.iloc[i]
            if not (s0==s0) or s0<=0: continue
            S0=float(c.iloc[i]); d0=idx[i]
            for otm in (1.0,1.10):
                K=S0*otm; c0=bs(S0,K,91/365,s0)*1.03
                if c0<=0.01*S0*0.05: continue
                res={}
                for h in (20,40):
                    best=None
                    for j in range(1,h+1):
                        sj=iv.iloc[i+j]; sj=s0 if not (sj==sj) else sj
                        val=bs(float(c.iloc[i+j]),K,(91-j*365/252)/365,sj)*0.97
                        if val/c0-1>=1.0: best=val/c0-1; break
                    res[h]=best if best is not None else val/c0-1
                bil=bool(len(eb) and ((eb>np.datetime64(d0))&(eb<=np.datetime64(d0+pd.Timedelta(days=60)))).any())
                out.append(dict(evren=ad,t=t,tarih=d0,kirilim=k,otm=otm,S=S0,boga=bool(boga.asof(d0)),
                    ucuz=bool(oran.iloc[i]<oran_med.iloc[i]) if oran_med.iloc[i]==oran_med.iloc[i] else None,bil=bil,r20=res[20],r40=res[40],hisse20=float(c.iloc[i+20]/S0-1)))
    return pd.DataFrame(out)
def ozet(d,col):
    if len(d)<30: return dict(n=len(d))
    x=d[col]; yari=d.tarih<d.tarih.min()+(d.tarih.max()-d.tarih.min())/2
    return dict(n=len(d),ort=round(x.mean()*100,1),medyan=round(x.median()*100,1),karda=round((x>0).mean()*100),
                ilk_yari=round(d[yari][col].mean()*100,1),son_yari=round(d[~yari][col].mean()*100,1))
if __name__=='__main__':
    from dolt_cek import EVREN
    iv=pd.read_csv(os.path.join(HERE,'veri','iv.csv.gz'),parse_dates=['date'])
    A=calis('A',list(EVREN),'2018-01-01',iv)
    top=list(pd.read_pickle('/tmp/occ/fiyat_occ.pkl')['Close'].columns)
    B=calis('B',top,'2004-01-01')
    D=pd.concat([A,B]); D.to_pickle('/tmp/occ/sina13.pkl'); S={}
    for ev in ('A','B'):
        for otm in (1.0,1.10):
            d=D[(D.evren==ev)&(D.otm==otm)]
            for col in ('r20','r40'):
                kosul={'rastgele':~d.kirilim,'kirilim':d.kirilim,'kirilim+boga':d.kirilim&d.boga,'kirilim+ucuz':d.kirilim&(d.ucuz==True),
                       'kirilim+dusuk_fiyat':d.kirilim&(d.S<20),'kirilim+dusuk_fiyat+ucuz':d.kirilim&(d.S<20)&(d.ucuz==True),
                       'kirilim+bilanco':d.kirilim&d.bil,'kirilim+boga+ucuz+bilanco':d.kirilim&d.boga&(d.ucuz==True)&d.bil,
                       'kirilim+boga+dusuk_fiyat+ucuz':d.kirilim&d.boga&(d.S<20)&(d.ucuz==True),'rastgele+boga+ucuz':~d.kirilim&d.boga&(d.ucuz==True)}
                for k,m in kosul.items():
                    S[f'{ev}|{"ATM" if otm==1 else "OTM10"}|{col}|{k}']=ozet(d[m],col)
    for k,v in S.items(): print(k,v)
    json.dump(S,open(os.path.join(HERE,'veri','sonuc13_kirilim.json'),'w'),ensure_ascii=False,indent=1)
