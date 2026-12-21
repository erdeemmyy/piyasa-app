from kural import *
from panel import seri,temel,D,AY
import bisect,multiprocessing as mp
F=pickle.load(open(C+'facts_x.pkl','rb'));S=pickle.load(open(C+'sub.pkl','rb'));FL=pickle.load(open(C+'float.pkl','rb'))
AYS=[a for a in AY if pd.Timestamp('2010-06-01')<=a<=pd.Timestamp('2023-11-30')]
def akibet(c):
    s=S.get(c) or {};fl=s.get('fl') or []
    son=s.get('son')
    ifl=[b for a,b,i in fl if a=='8-K' and '1.03' in (i or '')]
    bir=[b for a,b,i in fl if a in('DEFM14A','PREM14A','SC TO-T','SC 14D9')]
    yon=[b for a,b,i in fl if a=='8-K' and '5.01' in (i or '')]
    cik=[b for a,b,i in fl if a in('25','25-NSE','15-12B','15-12G','15-15D')]
    return ifl,bir,yon,cik,son
def is_(c):
    f=(F.get(c) or {}).get('f')
    if not f: return []
    sic=pd.to_numeric((S.get(c) or {}).get('sic'),errors='coerce')
    if sic==6770 or 6000<=(sic or 0)<=6799: return []
    ifl,bir,yon,cik,son=akibet(c)
    if not son: return []
    bit=min([x for x in cik if x>='2010'] or [son]); 
    # listeden cikis: son Form 25/15 (birden cok ise en son)
    bit=max(cik) if cik else son
    ser=seri(f);fl=sorted({D(x[6]) for x in f});onb={};O=[]
    fd=sorted([(D(x[6]),x[5]) for x in f if x[0]=='FLOAT'])
    for m in AYS:
        g=m.toordinal()
        if g<=fl[0] or g>=D(bit): continue
        n=bisect.bisect_right(fl,g)
        if n not in onb: onb[n]=temel(ser,g)
        e=onb[n]
        if not e or g-e['donem']>(200 if not e.get('yil',1) else 560) or not np.isfinite(e.get('g',np.nan)): continue
        w=[v for a,v in fd if a<=g and v]
        if not w or w[-1]<1e8: continue
        sey=e['sh']/e['sh1']-1 if e.get('sh1') else np.nan
        k=D(bit)-g<=1096
        tip='-' if not k else ('iflas' if any(0<=D(x)-g<=1200 for x in ifl) else 'satin alma' if any(0<=D(x)-g<=1200 for x in bir+yon) else 'diger')
        O.append(dict(c=c,ay=m,evs=(w[-1]-np.nan_to_num(e['netn']))/e['rev'] if e['rev']>0 else np.nan,gq=e.get('gq',np.nan),seyr=sey,dus=w[-1]/max(w)-1,tip=tip,usd=e['usd'],kar=e['fm']))
    return O
if __name__=='__main__':
    with mp.Pool(4) as p: V=pd.DataFrame([o for L in p.imap_unordered(is_,list(F),16) for o in L])
    V.to_pickle(C+'cikan_panel.pkl')
    U=pd.read_pickle(C+'U.pkl');U=U[(U.ay<='2023-11-30')&U.s36.notna()&(U.usd==1)]
    ev=(U.pd-U.netn.fillna(0))/U.rev;esik=ev.groupby(U.ay).median()
    V=V[V.usd==1];V['ucuz']=V.evs<=V.ay.map(esik)
    pr=lambda X,u:u&(X.gq>=.15)&~(X.seyr>.1)
    G={'tum':(U.ay.notna(),V.ay.notna()),'ucuz+buyume+az sulanma':(pr(U,U.re>=.5),pr(V,V.ucuz)),'  +dusmus (canli: 5y zirve -50; cikan: halka acik deger -40)':(U.D7,pr(V,V.ucuz)&(V.dus<=-.4))}
    print('cikan sirket',V.c.nunique(),'hisse-ay',len(V),'canli',len(U))
    for k,(a,b) in G.items():
        u,v=U[a],V[b];N=len(u)+len(v);t=v.tip.value_counts();kay=v[v.tip!='-']
        kat=u.s36.clip(upper=50)
        # 36 ayda kaybolmayan ama bugun listede olmayanlarin fiyati bilinmiyor: payda disi
        n2=len(u)+len(kay);r=lambda s,i,d:(kat.sum()+s*t.get('satin alma',0)+i*t.get('iflas',0)+d*t.get('diger',0))/n2
        print(k,'\n  canli',len(u),'cikan-ay',len(v),'36 ayda kaybolan %.1f%%'%(len(kay)/N*100),'| satin alma %.1f iflas %.1f diger %.1f'%tuple(t.get(x,0)/N*100 for x in('satin alma','iflas','diger')),'| 5x canli %.2f%% duzeltilmis %.2f%%'%(u.K5.mean()*100,u.K5.sum()/N*100),'3x %.1f -> %.1f'%(u.K3.mean()*100,u.K3.sum()/N*100),'| ort kat canli %.2f, (1,2/0/0,5) %.2f, (1,0/0/0) %.2f'%(kat.mean(),r(1.2,0,.5),r(1,0,0)))
