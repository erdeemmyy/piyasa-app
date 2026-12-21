from kural import *
X=yukle();U=evren(X);U=U[(U.ay>='2010-06-01')];r=siralar(U)
ev=(U.pd-U.netn.fillna(0)).where(U.usd==1)
rk=lambda s,asc=True:s.groupby(U.ay).rank(pct=True,ascending=asc)
U['r_evs']=rk(ev/U.rev,False);U['r_evgp']=rk((ev/(U.rev*U.bm)).where(U.bm>0),False);U['r_eop']=rk(U.op/ev.where(ev>0));gq=rk(U.gq)
B=(U.r_evs+gq)/2
S={'fs2':B,'yalniz ucuz':U.r_evs,'yalniz buyume':gq,'buyume+EV/brutkar':(U.r_evgp+gq)/2,'buyume+faalkar/EV':(U.r_eop+gq)/2}
for ad,f,y in(('trend','egim40',1),('12-1','r12_1',1),('5y zirve yakin','z5y',1),('5y dip','z5y',-1),('ivme4','ivme4',1),('marj iyilesme','d_fmq',1),('brut marj','d_bmq',1),('kar marji','fm',1),('sulanma az','seyr',-1),('arge','rd_s',1),('oynak','oyn',1),('oynak degil','oyn',-1),('kucuk','lpd',-1),('hacim artisi','hac_art',1),('net nakit','nn_pd',1),('g3','g3',1),('fcf verim','fcfv',1),('roic','roic',1),('sektor ivme','sek_ivme',1),('kendi gecmisine ucuz','fs_kendi',-1),('varlik buyume az','ast_g',-1),('kendi uclu: marj+ivme4+trend',None,0)):
    S['fs2+'+ad]=B*2+((r[f] if y>0 else 1-r[f]) if f else (r.d_fmq+r.ivme4+r.egim40)/3*1.5)
P=[('2010','2013-12-31'),('2014','2016-12-31'),('2017','2020-12-31'),('2021','2023-11-30')]
T=U[U.s36.notna()&(U.ay<='2023-11-30')];O=[]
Tb=[T[(T.ay>=a)&(T.ay<=b)] for a,b in P]
for k,s in S.items():
    q=ustN(T,s[T.index],20);d={'k':k}
    for i,((a,b),v) in enumerate(zip(P,Tb),1):
        w=q[(q.ay>=a)&(q.ay<=b)];d[f'o{i}']=w.s36.clip(upper=50).mean()/v.s36.clip(upper=50).mean();d[f'm{i}']=w.s36.median()/v.s36.median();d[f'5x{i}']=w.K5.mean()*100;d[f'3x{i}']=w.K3.mean()/v.K3.mean();d[f'Y{i}']=w.Y.mean()/v.Y.mean()
    O.append(d)
D=pd.DataFrame(O).set_index('k');D['enaz_o']=D[['o1','o2','o3','o4']].min(axis=1);D['ort_o']=D[['o1','o2','o3','o4']].mean(axis=1)
print('taban 5x %',[round(v.K5.mean()*100,2) for v in Tb]);print(D.round(2).sort_values('ort_o').to_string());D.to_csv('tur2.csv')
# kazananlarda ozellik kapsami
W=T.copy();W['evs']=(ev/U.rev)[T.index];W['r_evs']=U.r_evs[T.index];W['gqr']=gq[T.index]
F={'Çeyrek satış büyümesi ≥%25':W.gq>=.25,'Satış büyümesi hızlanıyor':W.ivme>0,'Satış bir yıl öncesinden küçülüyor':W.gq<0,'Zarar ediyor':W.op<0,'Brüt marj ≥%40':W.bm>=.4,'Faaliyet marjı 5+ puan iyileşmiş':W.d_fmq>.05,'EV/Satış en ucuz üçte bir':W.r_evs>=2/3,'5 yıl zirvesinin %50+ altında':W.z5y<=-.5,'52 hafta zirvesine %15 yakın':W.z52>=-.15,'40 haftalık ortalamanın üstünde':W.ort40>0,'Son 12 ayda +%50':W.r12>=.5,'Oynaklık en yüksek beşte bir':r.oyn[T.index]>=.8,'Piyasa değeri <1 milyar $':W.pd<1e9,'1-10 milyar $':W.pd.between(1e9,1e10),'>10 milyar $':W.pd>1e10,'Net nakit':W.netn>0,'Ar-Ge/satış ≥%10':W.rd_s>=.1,'Hisse sayısı %10+ artmış':W.seyr>.1,'Ucuz yarı + büyüme ≥%25':(W.r_evs>=.5)&(W.gq>=.25),'fs2 benzeri ≥%80':(W.r_evs+W.gqr)/2>=.8,'Hacim 1,3 kat':W.hac_art>=1.3,'Yazılım':W.yazilim}
G=pd.DataFrame({k:{'evren%':f.mean()*100,'5x kapsama%':f[W.K5==1].mean()*100,'isabet5x%':W.K5[f].mean()*100,'lift5':W.K5[f].mean()/W.K5.mean(),'lift3':W.K3[f].mean()/W.K3.mean(),'liftYari':W.Y[f].mean()/W.Y.mean(),'med':W.s36[f].median()} for k,f in F.items()}).T
print('taban',W.K5.mean(),W.K3.mean(),W.Y.mean(),W.s36.median(),W[W.K5==1].t.nunique());print(G.round(2).to_string());G.to_csv('ozellik_tablo.csv')
q=ustN(T,B[T.index],20);z=q[q.K5==1].groupby('t').agg(ilk=('ay','min'),ay=('ay','size'),kat=('s36','max')).sort_values('ilk');print(z.to_string())
