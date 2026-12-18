"""Opsiyon (call) alımını haklı kılabilecek koşulların toplu sınaması (erdem 18 Ara: "Bu fikirleri senin bulman lazım").
Evren: DoltHub gerçek ATM IV olan 94 büyük hisse, 2019-26. Her hisse için her 5. işlem günü bir olay.
Opsiyon: 3 aylık %10 OTM ve ATM call, BS (giriş IV gerçek, çıkış günündeki IV gerçek), maliyet ±%3 prim, 40 iş günü ya da +%100'de sat.
Koşullar (Claude'un adayları K*, erdem'in fikirleri E*):
 E1 kırılım (son 5 günde 50g zirve + hacim ≥1,5×), E2 boğa (SPY>200g), E3 ucuz (IV/HV < kendi 1y medyanı), E4 bilanço vadede (60 gün içinde)
 K1 IV sırası düşük (IV kendi 1 yıllık aralığının alt %20'sinde)
 K2 bilanço sonrası olumlu tepki: son 5 işlem gününde bilanço ve tepki ≥ +%3 (IV bilançoyla düşmüşken; PEAD)
 K3 momentum: 12-1 ay getirisi hisseler arasında üst %20
 K4 yükselen trendde geri çekilme: kapanış > 200g, RSI14 < 40
 K5 sıkışma: HV20/HV100 < 0,7 ve kapanış > 50g
 K6 piyasa dipten dönüş: SPY 1 yıllık zirveden ≥%10 aşağıda ve 20g ortalamanın üstüne çıkmış
 K7 ucuz + momentum, K8 IV sırası düşük + boğa, K9 bilanço sonrası olumlu + IV sırası düşük
Ölçüt: koşullu ortalama − tüm olayların ortalaması (aynı dönem), ilk/son yarı ve yıllar."""
import os,sys,math,json,numpy as np,pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from dolt_cek import EVREN
N=lambda x:0.5*(1+math.erf(x/math.sqrt(2)))
def bs(S,K,T,s):
    if T<=1e-6: return max(S-K,0.0)
    s=max(s,0.05); d1=(math.log(S/K)+0.5*s*s*T)/(s*math.sqrt(T)); return S*N(d1)-K*N(d1-s*math.sqrt(T))
cache='/tmp/occ/k_A.pkl'
P=pd.read_pickle(cache); C=P['Close']; V=P['Volume']; C.index=V.index=pd.to_datetime(C.index).tz_localize(None)
spy=C['SPY']; boga=spy>spy.rolling(200).mean(); dipdon=(spy<0.9*spy.rolling(252).max())&(spy>spy.rolling(20).mean())
IV=pd.read_csv(os.path.join(HERE,'veri','iv.csv.gz'),parse_dates=['date'])
E=pd.read_csv(os.path.join(HERE,'veri','earnings.csv.gz'),parse_dates=['date'])
mom=(C.shift(21)/C.shift(252)-1); momr=mom.rank(axis=1,pct=True)
out=[]
for t in EVREN:
    if t not in C or C[t].notna().sum()<400: continue
    c=C[t].dropna(); v=V[t].reindex(c.index); idx=c.index
    iv=IV[IV.t==t].set_index('date').iv.sort_index()
    if len(iv)<100: continue
    iv=iv.reindex(idx,method='ffill',tolerance=pd.Timedelta(days=8))
    lr=np.log(c).diff(); hv=lr.rolling(20).std()*math.sqrt(252); hv100=lr.rolling(100).std()*math.sqrt(252)
    oran=iv/hv; omed=oran.rolling(252,min_periods=100).median()
    ivr=(iv-iv.rolling(252,min_periods=100).min())/(iv.rolling(252,min_periods=100).max()-iv.rolling(252,min_periods=100).min())
    d=c.diff(); rsi=100-100/(1+d.clip(lower=0).rolling(14).mean()/(-d.clip(upper=0)).rolling(14).mean())
    kir=((c>c.shift(1).rolling(50).max())&(v>=1.5*v.rolling(20).mean())).rolling(5).max()
    s200=c.rolling(200).mean(); s50=c.rolling(50).mean()
    eb=E[E.t==t].date.sort_values()
    # bilanço tepkisi: bilanço tarihinden sonraki ilk işlem günü kapanışı / bilanço öncesi kapanış
    tepki=pd.Series(np.nan,index=idx)
    for ed in eb:
        j=idx.searchsorted(ed)
        if 1<=j<len(idx)-1: tepki.iloc[j+1]=c.iloc[j+1]/c.iloc[j-1]-1
    son_tepki=tepki.rolling(5,min_periods=1).max()
    for i in range(260,len(idx)-41,5):
        s0=iv.iloc[i]
        if not (s0==s0) or s0<=0: continue
        d0=idx[i]; S0=float(c.iloc[i]); nb=eb[eb>d0]
        row=dict(t=t,tarih=d0,E1=bool(kir.iloc[i]==1),E2=bool(boga.asof(d0)),E3=bool(oran.iloc[i]<omed.iloc[i]),
            E4=bool(len(nb) and (nb.iloc[0]-d0).days<=60),K1=bool(ivr.iloc[i]<=0.2),K2=bool(son_tepki.iloc[i]>=0.03),
            K3=bool(momr[t].asof(d0)>=0.8) if t in momr else False,K4=bool(c.iloc[i]>s200.iloc[i] and rsi.iloc[i]<40),
            K5=bool(hv.iloc[i]/hv100.iloc[i]<0.7 and c.iloc[i]>s50.iloc[i]),K6=bool(dipdon.asof(d0)))
        for otm,ad in ((1.0,'atm'),(1.10,'otm')):
            K=S0*otm; c0=bs(S0,K,91/365,s0)*1.03; r=None
            for j in range(1,41):
                sj=iv.iloc[i+j]; sj=s0 if not (sj==sj) else sj
                val=bs(float(c.iloc[i+j]),K,(91-j*365/252)/365,sj)*0.97
                if val/c0-1>=1.0: r=val/c0-1; break
            row[ad]=r if r is not None else val/c0-1
        out.append(row)
D=pd.DataFrame(out); D['yil']=D.tarih.dt.year; D.to_pickle('/tmp/occ/sina14.pkl')
D['K7']=D.E3&D.K3; D['K8']=D.K1&D.E2; D['K9']=D.K2&D.K1
orta=D.tarih.min()+(D.tarih.max()-D.tarih.min())/2; S={}
for col in ('otm','atm'):
    tum=D[col].mean(); yb=D.groupby('yil')[col].mean()
    S[f'{col}|tum']=dict(n=len(D),ort=round(tum*100,1),karda=round((D[col]>0).mean()*100))
    for k in ['E1','E2','E3','E4','K1','K2','K3','K4','K5','K6','K7','K8','K9']:
        x=D[D[k]]
        if len(x)<40: S[f'{col}|{k}']=dict(n=len(x)); continue
        fy=(x.groupby('yil')[col].mean()-yb).dropna()
        S[f'{col}|{k}']=dict(n=len(x),ort=round(x[col].mean()*100,1),fark=round((x[col].mean()-tum)*100,1),medyan=round(x[col].median()*100,1),
            karda=round((x[col]>0).mean()*100),ilk_yari_fark=round((x[x.tarih<orta][col].mean()-D[D.tarih<orta][col].mean())*100,1),
            son_yari_fark=round((x[x.tarih>=orta][col].mean()-D[D.tarih>=orta][col].mean())*100,1),yil_arti=f'{int((fy>0).sum())}/{len(fy)}')
for k,v in S.items(): print(k,v)
json.dump(S,open(os.path.join(HERE,'veri','sonuc14_adaylar.json'),'w'),ensure_ascii=False,indent=1)
