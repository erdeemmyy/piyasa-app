"""Sınama 15 ek (ChatGPT #7 yorumu 7878868990): vade/OTM eşleştirmeli fark ve prim stresi özeti.
Girdi: veri/islemler15_67{,_s110,_s125}.csv.gz (sina15_67.py, S15_STRES=1 / 1.10 / 1.25; aynı sinyal ve kontrol tarihleri).
Eşleştirme: her (vade dilimi, OTM) hücresinde sinyal ort. − kontrol ort.; hücreler sinyal işlem sayısıyla ağırlıklı. GA: sinyal günü kümeli bootstrap (2.000).
Çalıştırma: python engine/opsiyon/sina15_ek.py"""
import os,json,numpy as np,pandas as pd
VD=os.path.join(os.path.dirname(os.path.abspath(__file__)),'veri')
SEC=['A1_call','A2_call','A3_call','B1_put','B2_put','B1+B2_put','B4_call','B4_put','B3_call','B1_call']
DIL=[(0,25),(25,50),(50,100),(100,200),(200,300),(300,500)]
def esles(q,rep=2000,seed=7):
    q=q.assign(h=q.vade+'|'+q.otm.astype(str)); s=q[q.grp=='sinyal']; c=q[q.grp=='kontrol']
    hs=sorted(set(s.h)&set(c.h))
    if not hs: return None
    w=s[s.h.isin(hs)].h.value_counts(normalize=True)
    # küme × hücre toplam/sayı tabloları
    def tab(z): return z.groupby(['n','h']).hold.agg(['sum','count']).unstack(fill_value=0)
    TS,TC=tab(s[s.h.isin(hs)]),tab(c[c.h.isin(hs)]); ix=TS.index.union(TC.index)
    TS,TC=TS.reindex(ix,fill_value=0),TC.reindex(ix,fill_value=0)
    def f(ii):
        a,b=TS.iloc[ii],TC.iloc[ii]; tot=0.0
        for h in hs:
            ns,nc=a[('count',h)].sum() if ('count',h) in a else 0,b[('count',h)].sum() if ('count',h) in b else 0
            if ns==0 or nc==0: return np.nan
            tot+=w[h]*(a[('sum',h)].sum()/ns-b[('sum',h)].sum()/nc)
        return tot/100
    d0=f(np.arange(len(ix))); r=np.random.default_rng(seed)
    bt=np.array([f(r.integers(0,len(ix),len(ix))) for _ in range(rep)]); bt=bt[np.isfinite(bt)]
    lo,hi=np.percentile(bt,[2.5,97.5]); return dict(fark=round(d0,2),ga_alt=round(lo,2),ga_ust=round(hi,2))
def dilim(q):
    s=q[q.grp=='sinyal']; o={}
    for lo,hi in DIL:
        z=s[(s.cost>lo*100)&(s.cost<=hi*100)]
        o[f'{lo}-{hi}']=dict(n=len(z),ort=round(z.hold.mean()/100,2),tam_kayip=round(float(((z.hold+z.cost)<=0).mean()*100),1)) if len(z) else None
    return o
OUT={}
for ek in ('','_s110','_s125'):
    p=os.path.join(VD,f'islemler15_67{ek}.csv.gz')
    if not os.path.exists(p): continue
    D=pd.read_csv(p,dtype={'n':str,'donem':str}); D['ad']=D.sinyal+'_'+D.yon
    for a in SEC:
        q=D[D.ad==a]; s=q[q.grp=='sinyal']; c=q[q.grp=='kontrol']
        don=sorted(q.donem.unique())
        OUT.setdefault(a,{})[ek or 'temel']=dict(n_islem=len(s),sinyal_ort=round(s.hold.mean()/100,2),kontrol_ort=round(c.hold.mean()/100,2),
            ham_fark=round((s.hold.mean()-c.hold.mean())/100,2),esles=esles(q),
            donem={d:esles(q[q.donem==d],500) for d in don},taban_fark=round(float((s.hold-s.taban).mean()/100),2),dilim=dilim(q))
        print(ek or 'temel',a,OUT[a][ek or 'temel']['esles'],{d:(v or {}).get('fark') for d,v in OUT[a][ek or 'temel']['donem'].items()},'taban',OUT[a][ek or 'temel']['taban_fark'],flush=True)
json.dump(OUT,open(os.path.join(VD,'sonuc15_ek.json'),'w'),ensure_ascii=False,indent=1)
