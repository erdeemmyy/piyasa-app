from kural import *
from panel import fiyat
X=yukle();U=evren(X);U=U[(U.ay>='2010-06-01')]
ev=(U.pd-U.netn.fillna(0)).where(U.usd==1);U['re']=(ev/U.rev).groupby(U.ay).rank(pct=True,ascending=False)
gq=U.groupby('ay').gq.rank(pct=True)
dus=U.z5y<=-.5;ucuz=U.re>=.5;don=U.ort40>0;iyi=U.d_fmq>0;hiz=U.ivme>0;buy=U.gq>=.15;naks=U.netn>0;sul=~(U.seyr>.10)
R={'D0 dusmus':dus,'D1 dusmus+ucuz':dus&ucuz,'D2 +trend donmus':dus&ucuz&don,'D3 +marj iyilesiyor':dus&ucuz&iyi,'D4 +trend+marj':dus&ucuz&don&iyi,'D5 +trend+buyume15':dus&ucuz&don&buy,'D6 +buyume15':dus&ucuz&buy,'D7 +buyume15+sulanma<10':dus&ucuz&buy&sul,'D8 +marj+hiz':dus&ucuz&iyi&hiz,'D9 +net nakit':dus&ucuz&naks,'N1 fs2>=.8':((U.re+gq)/2>=.8),'N2 fs2>=.8+dusmus':((U.re+gq)/2>=.8)&dus,'N3 ucuz%10':U.re>=.9,'N4 fs2>=.8 + trend':((U.re+gq)/2>=.8)&don}
P=[('2010','2013-12-31'),('2014','2016-12-31'),('2017','2020-12-31'),('2021','2023-11-30')]
T=U[U.s36.notna()&(U.ay<='2023-11-30')];U['ko']=np.ceil(U.groupby('ay').oyn.rank(pct=True).fillna(.5)*10)
T=T.assign(ko=U.ko[T.index],kat=T.s36.clip(upper=50)); es=T.groupby(['ay','ko'])[['kat','K5','K3','Y']].mean().add_suffix('_e')
T=T.join(es,on=['ay','ko'])
A=X[X.ay<='2026-10-31'];M=matris(A);don40=X.pivot_table(index='ay',columns='t',values='ort40')>0
evr=pd.Series({a:M.loc[a,[t for t in g.t if t in M]].mean() for a,g in U.groupby('ay') if a in M.index})
O=[]
for k,m in R.items():
    q=T[m[T.index]];d=dict(k=k,ay_adet=len(q)/q.ay.nunique(),sirket=q.t.nunique(),x5=q.K5.mean()*100,x3=q.K3.mean()*100,yari=q.Y.mean()*100,med=q.s36.median(),ort=q.kat.mean(),L5e=q.K5.mean()/q.K5_e.mean(),LYe=q.Y.mean()/q.Y_e.mean())
    for i,(a,b) in enumerate(P,1):
        w=q[(q.ay>=a)&(q.ay<=b)];v=T[(T.ay>=a)&(T.ay<=b)];d[f'o{i}']=w.kat.mean()/v.kat.mean();d[f'e{i}']=w.kat.mean()/w.kat_e.mean()
    sec={a:list(g.t) for a,g in U[m].groupby('ay') if a in M.index}
    r=portfoy(sec,M,36);o=ozet(r,evr);d.update(y=o['yil'],dd=o['dusus'],ev=o['kiyas'],t=o['t'])
    r=portfoy(sec,M,36,trend=don40);o=ozet(r,evr);d.update(yT=o['yil'],ddT=o['dusus'],tT=o['t'])
    O.append(d)
D=pd.DataFrame(O).set_index('k');print('taban',T[['K5','K3','Y']].mean().mul(100).round(2).to_dict(),T.kat.mean());print(D.round(2).to_string());D.to_csv('tur3.csv')
