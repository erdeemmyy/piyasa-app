"""Sınama 15 ek (ChatGPT #7 yorumu 7878868990): model fiyatı gerçek kotasyona ne kadar yakın?
Elimizdeki tek gerçek geçmiş kotasyon: veri/bilanco_zincir.csv.gz (DoltHub, bilanço öncesi gün d0, en yakın vade, ATM call+put bid/ask).
Aynı gün/hisse/vade/kullanım fiyatı için sina15_67 modelini (spot = alım-satım paritesi, o günün ~1 aylık ATM IV'si, faiz 0) gerçek fiyatla karşılaştırır.
SINIR: yalnız ATM, yalnız bilanço arifesi (IV yüksek), yalnız en yakın vade; OTM ve ≤25 $ dilimi için gerçek veri yok.
Çalıştırma: python engine/opsiyon/sina15_gercek.py  (önce sina15_67.py fiyat önbelleğini kurmuş olmalı)"""
import os,json,numpy as np,pandas as pd
from scipy.special import ndtr
HERE=os.path.dirname(os.path.abspath(__file__)); VD=os.path.join(HERE,'veri')
z=pd.read_csv(os.path.join(VD,'bilanco_zincir.csv.gz'),parse_dates=['d0','exp']); z=z[z.ok==1].copy()
iv=pd.read_csv(os.path.join(VD,'iv.csv.gz'),parse_dates=['date']); T=sorted(iv.t.unique())
P=pd.read_pickle('/tmp/occ/fiyat_s15_94.pkl'); C=P['Close']; C.index=pd.to_datetime(C.index).tz_localize(None)
ivw=iv.pivot_table(index='date',columns='t',values='iv'); IV=ivw.reindex(ivw.index.union(C.index)).ffill(limit=10).reindex(C.index)
def bs(S,K,Tt,s,call):
    v=s*np.sqrt(max(Tt,1e-9)); d1=(np.log(S/K)+0.5*v*v)/v; d2=d1-v
    return S*ndtr(d1)-K*ndtr(d2) if call else K*ndtr(-d2)-S*ndtr(-d1)
R=[]
for r in z.itertuples():
    if r.t not in C.columns or r.d0 not in C.index: continue
    s=IV.at[r.d0,r.t]
    S=r.K+((r.c0a+r.c0b)-(r.p0a+r.p0b))/2   # alım-satım paritesinden spot (Yahoo kapanışı temettüye göre düzeltilmiş, eski tarihlerde düşük)
    if not(np.isfinite(S) and np.isfinite(s)): continue
    Tt=(r.exp-r.d0).days/365
    for yon,b,a in (('call',r.c0b,r.c0a),('put',r.p0b,r.p0a)):
        if not(b>0 and a>=b): continue
        m=bs(S,r.K,Tt,s,yon=='call');
        if m<0.05: continue
        R.append(dict(t=r.t,d0=r.d0,gun=(r.exp-r.d0).days,yon=yon,orta=(a+b)/2,ask=a,bid=b,model=m,model_ask=m*1.02,kontrat=a*100))
R=pd.DataFrame(R); R['oran_orta']=R.orta/R.model; R['oran_ask']=R.ask/R.model_ask; R['makas']=(R.ask-R.bid)/R.orta
def oz(q): return dict(n=len(q),gercek_ask_model_ask_medyan=round(float(q.oran_ask.median()),3),ort=round(float(q.oran_ask.mean()),3),
    p25=round(float(q.oran_ask.quantile(.25)),3),p75=round(float(q.oran_ask.quantile(.75)),3),gercek_makas_medyan_pct=round(float(q.makas.median()*100),1)) if len(q) else None
out=dict(tum=oz(R),call=oz(R[R.yon=='call']),put=oz(R[R.yon=='put']),
    dilim={f'{lo}-{hi}':oz(R[(R.kontrat>lo)&(R.kontrat<=hi)]) for lo,hi in ((0,25),(25,50),(50,100),(100,200),(200,300),(300,500),(500,1e9))},
    vade={f'{lo}-{hi}':oz(R[(R.gun>=lo)&(R.gun<=hi)]) for lo,hi in ((0,6),(7,14),(15,30),(31,90))},
    yil={str(y):oz(R[R.d0.dt.year==y]) for y in sorted(R.d0.dt.year.unique())})
json.dump(out,open(os.path.join(VD,'sonuc15_gercek.json'),'w'),ensure_ascii=False,indent=1)
print(json.dumps({k:out[k] for k in ('tum','call','put')},ensure_ascii=False)); print(json.dumps(out['dilim'],ensure_ascii=False)); print(json.dumps(out['vade'],ensure_ascii=False))
