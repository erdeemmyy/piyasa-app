# "Bilançoda çok artabilecek hisse" call sınaması (erdem 14 Ara). Bilançodan bir gün önce ~1 aylık call al, ertesi gün sat.
# Seçim ölçütleri: geçmiş bilanço tepkileri (son 4 olayın ortalaması / pozitif sayısı), son 4 beat, teknik olumlu, geçmiş hareket / ima edilen hareket.
# Fiyat: Black-Scholes, DoltHub günlük ATM IV (bilanço öncesi şişkin IV dahil, ertesi gün IV düşüşü dahil). Maliyet primin %10'u. Girdi: /tmp/opsdata/close.pkl, eps.pkl
import os,sys,json,numpy as np,pandas as pd
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sina4 import call
V=os.path.join(os.path.dirname(os.path.abspath(__file__)),'veri');M=10
ETF={'SPY','QQQ','IWM','GLD','SLV','TLT','XLE','XLF','EEM'}
Cl=pd.read_pickle('/tmp/opsdata/close.pkl');Cl.index=pd.to_datetime(Cl.index).tz_localize(None);idx=Cl.index
iv=pd.read_csv(os.path.join(V,'iv.csv.gz'),parse_dates=['date']).pivot_table(index='date',columns='t',values='iv').reindex(index=idx,columns=Cl.columns).ffill(limit=3)
s50,s200=Cl.rolling(50).mean(),Cl.rolling(200).mean()
e=pd.read_pickle('/tmp/opsdata/eps.pkl').dropna(subset=['Reported EPS','EPS Estimate']).copy()
e['ts']=pd.to_datetime(e['Earnings Date'],utc=True).dt.tz_convert('America/New_York');e['after']=e.ts.dt.hour>=12;e['gun']=e.ts.dt.tz_localize(None).dt.normalize()
e['beat']=(e['Reported EPS']>e['EPS Estimate']).astype(int)
e=e[e.t.isin(Cl.columns)&~e.t.isin(ETF)].sort_values('gun')
# her olayın hisse tepkisi (önceki kapanış -> sonraki kapanış)
def tepki(r):
    j=idx.searchsorted(r.gun)+(1 if r.after else 0);i=j-1
    if i<1 or j>=len(idx):return np.nan,i,j
    return Cl[r.t].iloc[j]/Cl[r.t].iloc[i]-1,i,j
T=[tepki(r) for r in e.itertuples()];e['tep']=[x[0] for x in T];e['i']=[x[1] for x in T];e['j']=[x[2] for x in T]
g=e.groupby('t')
e['ort4']=g.tep.transform(lambda s:s.shift(1).rolling(4,min_periods=4).mean())
e['abs4']=g.tep.transform(lambda s:s.shift(1).abs().rolling(4,min_periods=4).mean())
e['poz4']=g.tep.transform(lambda s:(s.shift(1)>0).astype(float).rolling(4,min_periods=4).sum())
e['beat4']=g.beat.transform(lambda s:s.shift(1).rolling(4,min_periods=4).sum())
R=[];H=21
for r in e.itertuples():
    i,j,t=r.i,r.j,r.t
    if i<200 or j>=len(idx) or idx[i]<pd.Timestamp('2019-03-01') or np.isnan(r.ort4):continue
    S0,S1,v0,v1=Cl[t].iloc[i],Cl[t].iloc[j],iv[t].iloc[i],iv[t].iloc[j]
    if not(S0>0 and S1>0 and v0>0 and v1>0):continue
    o={}
    for ad,K in (('atm',S0),('otm5',S0*1.05)):
        p0=float(call(S0,K,H/252,v0));p1=float(call(S1,K,(H-1)/252,v1));o[ad]=(p1/p0-1)*100-M
    ima=v0*np.sqrt(1/252)*np.sqrt(np.pi/2)*2.5   # kaba: bilanço günü ima edilen hareket (normal günün ~2,5 katı)
    R.append(dict(d=idx[i],t=t,**o,hisse=(S1/S0-1)*100,ort4=r.ort4,abs4=r.abs4,poz4=r.poz4,beat4=r.beat4,tek=bool(S0>s50[t].iloc[i]>s200[t].iloc[i]),oran=r.abs4/ima))
R=pd.DataFrame(R);R.to_csv('/tmp/opsdata/bil9.csv',index=False)
def oz(s):return dict(n=int(len(s)),ort=round(s.mean(),1),ortanca=round(s.median(),1),karda=round((s>0).mean()*100)) if len(s)>=15 else None
F={'hepsi':R.index==R.index,'geçmiş tepki ort>+%2':R.ort4>0.02,'geçmiş tepki ort>+%4':R.ort4>0.04,'4 tepkinin ≥3 artı':R.poz4>=3,
   '≥3 artı + 4 beat':(R.poz4>=3)&(R.beat4==4),'≥3 artı + teknik':(R.poz4>=3)&R.tek,'≥3 artı + ort>%2 + teknik':(R.poz4>=3)&(R.ort4>0.02)&R.tek,
   'geçmiş hareket > ima (oran>1,2)':R.oran>1.2,'oran>1,2 + ≥3 artı':(R.oran>1.2)&(R.poz4>=3),'oran>1,5 + ort>%2':(R.oran>1.5)&(R.ort4>0.02)}
out={}
for k,m in F.items():
    x=R[m];out[k]={h:{c:oz(y[c]) for c in ('atm','otm5','hisse')} for h,y in (('2019-22',x[x.d<'2023']),('2023-26',x[x.d>='2023']))}
    a,b=out[k]['2019-22'],out[k]['2023-26']
    print(f"{k:32s}",'ATM',a['atm'] and (a['atm']['n'],a['atm']['ort'],a['atm']['karda']),b['atm'] and (b['atm']['n'],b['atm']['ort'],b['atm']['karda']),
          '| OTM5',a['otm5'] and a['otm5']['ort'],b['otm5'] and b['otm5']['ort'],'| hisse',a['hisse'] and a['hisse']['ort'],b['hisse'] and b['hisse']['ort'])
json.dump(out,open(os.path.join(V,'sonuc9.json'),'w'),ensure_ascii=False,indent=1,default=float)
