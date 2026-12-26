"""Opsiyon tarafı için OCC müşteri akışı (erdem 18 Ara: "opsiyonlar için geliştirme yap sadece").
Soru: müşteri talebi opsiyonu pahalandırır mı (Gârleanu-Pedersen-Poteshman 2009)? Call talebi yoğun hisselerde call almak kötü,
put talebi yoğun (call'a ilgisiz) hisselerde call almak iyi mi?
Veri: DoltHub günlük ATM IV (veri/iv.csv.gz, 94 büyük hisse) + OCC günlük müşteri hacmi (veri/occ). 2025-2026.
Ölçüm: IV tarihinden önceki 5 işlem gününün müşteri put payı (ve 20g ortalamadan farkı) → sonraki hafta (1) IV değişimi,
(2) 3 aylık ATM call'un h işlem günü getirisi (BS, giriş IV_t, çıkış IV_t+h ve S_t+h; maliyet yok), h=1/5/20/60; (3) hisse getirisi farkı (ayrıştırma)."""
import os,sys,math,json,numpy as np,pandas as pd,yfinance as yf
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from occ import yukle
N=lambda x:0.5*(1+math.erf(x/math.sqrt(2)))
def bs(S,K,T,s):
    if T<=0: return max(S-K,0)
    d1=(math.log(S/K)+0.5*s*s*T)/(s*math.sqrt(T)); return S*N(d1)-K*N(d1-s*math.sqrt(T))
iv=pd.read_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)),'veri','iv.csv.gz'),parse_dates=['date'])
iv=iv[iv.date>='2024-12-01'].sort_values(['t','date'])
x=yukle(); x=x.sort_values('tarih'); x['pp']=x.p/(x.c+x.p)
rows=[]
for t,g in iv.groupby('t'):
    o=x[x.t==t].set_index('tarih')
    if len(o)<100: continue
    o['pp20']=o.pp.rolling(60,min_periods=20).mean()
    for d in g.date:
        w=o[(o.index<=d)&(o.index>d-pd.Timedelta(days=8))]
        if len(w)<3: continue
        c,p=w.c.sum(),w.p.sum(); pp=p/(c+p); rows.append(dict(t=t,date=d,pp=pp,ppa=pp-o.pp20[o.index<=d].iloc[-1] if o.pp20[o.index<=d].notna().any() else np.nan))
F=pd.DataFrame(rows).merge(iv,on=['t','date'])
C=yf.download(sorted(F.t.unique()),start='2024-11-01',auto_adjust=True,progress=False)['Close']; C.index=pd.to_datetime(C.index).tz_localize(None)
def S_at(t,d): s=C[t][:d].dropna(); return float(s.iloc[-1]) if len(s) else np.nan
F=F.sort_values(['t','date']); out=[]
for t,g in F.groupby('t'):
    g=g.reset_index(drop=True)
    for i in range(len(g)):
        for h in (1,5,20,60):
            if i+h>=len(g): continue
            a,b=g.iloc[i],g.iloc[i+h]; S0,S1=S_at(t,a.date),S_at(t,b.date)
            if not (S0>0 and S1>0): continue
            T0=91/365; T1=T0-(b.date-a.date).days/365
            c0=bs(S0,S0,T0,a.iv); c1=bs(S1,S0,T1,b.iv)
            out.append(dict(t=t,date=a.date,h=h,pp=a.pp,ppa=a.ppa,div=b.iv-a.iv,cr=c1/c0-1,sr=S1/S0-1,vrp=a.iv-a.hv))
R=pd.DataFrame(out); S={}
for h in (1,5,20,60):
    for s in ('pp','ppa','vrp'):
        f=[]
        for d,y in R[(R.h==h)].dropna(subset=[s]).groupby('date'):
            if len(y)<30: continue
            q=pd.qcut(y[s].rank(method='first'),5,labels=False)
            f.append(dict(date=d,div=y['div'][q==0].mean()-y['div'][q==4].mean(),cr=y.cr[q==0].mean()-y.cr[q==4].mean(),sr=y.sr[q==0].mean()-y.sr[q==4].mean(),
                          cr_dusuk=y.cr[q==0].mean()-y.cr.mean()))
        f=pd.DataFrame(f).set_index('date')
        if len(f)<15: continue
        oz=lambda z:dict(ort=round(float(z.mean())*100,2),t=round(float(z.mean()/z.std(ddof=1)*np.sqrt(len(z)/h)),2),y2025=round(float(z[z.index<'2026'].mean())*100,2),y2026=round(float(z[z.index>='2026'].mean())*100,2))
        S[f'{s}_{h}h']=dict(hafta=len(f),iv_degisim_puan=oz(f['div']),call_getiri_fark=oz(f.cr),hisse_getiri_fark=oz(f.sr),dusuk_dilim_vs_ort=oz(f.cr_dusuk))
        print(s,h,S[f'{s}_{h}h'],flush=True)
json.dump(S,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'veri','sonuc12_occ_ops.json'),'w'),ensure_ascii=False,indent=1)
