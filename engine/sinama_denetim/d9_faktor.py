"""Pozitif kontrol: literatürdeki etkiler standart aylık kesit yöntemiyle (portföy tesisatı yok). Ay sonu sinyali, sonraki ayın getirisi (ertesi gün kapanışından), en iyi %20 − en kötü %20
ve en iyi %20 − evren; t Newey-West 3. Bilanço sonrası sürüklenme (yalnız u0; SEC 8-K 2.02): tepki = açıklamadan sonraki 2 gün SPY'dan fark, sonraki 60 gün."""
import hizli as h, ortak as o, pandas as pd, numpy as np, sys, json
def nw(x,l=3): return o.PM.nwt(x,l)
out=[]
for u in sys.argv[1:]:
    E=h.Ev(u); g=E.g; T=E.T; C=pd.DataFrame({t:E.D[t].Close.reindex(g) for t in T}); V=pd.DataFrame({t:(E.D[t].Close*E.D[t].Volume).reindex(g) for t in T}).rolling(20).mean(); Hh=pd.DataFrame({t:E.D[t].High.reindex(g) for t in T}).rolling(252).max()
    ok=(V>=(5e6 if u=='u2' else 2e7))&C.shift(252).notna()
    if u=='u2':
        DU=pd.read_csv(o.HER+'sp500_fiyat_durum.csv.gz',parse_dates=['bas','bit']); M=pd.DataFrame(False,index=g,columns=T)
        for r in DU[DU.fiyatli&DU.t.isin(T)].itertuples(): M.loc[(g>=r.bas)&((g<r.bit) if r.bit==r.bit else True),r.t]=True
        ok&=M
    G=pd.Series(g,index=g).groupby(g.to_period('M')).max().to_numpy(); G=G[(G>=np.datetime64('1996-01-01'))]; R=C.pct_change(fill_method=None); vol=R.rolling(126).std()
    S={'Momentum 12-1 ay':C.shift(21)/C.shift(252)-1,'52 hafta zirvesine yakınlık':C/Hh,'Momentum 6 ay':C/C.shift(126)-1,'Kısa dönem dönüş (−1 ay)':-(C/C.shift(21)-1),'Düşük oynaklık':-vol}
    F=(C.shift(-1).reindex(G).shift(-1)/C.shift(-1).reindex(G)-1)
    for ad,s in S.items():
        s=s.where(ok).reindex(G); p=s.rank(axis=1,pct=True); a=F.where(p>.8).mean(axis=1); b=F.where(p<=.2).mean(axis=1); m=F.where(p.notna()).mean(axis=1); n=p.notna().sum(axis=1); ic=p.corrwith(F.rank(axis=1),axis=1)
        for w,x,z in (('2010-26','2010','2026'),('2017-26','2017','2026'),('1996-09','1996','2009')):
            k=slice(x,z); q=(a-b)[k].dropna(); e=(a-m)[k].dropna(); i=ic[k].dropna()
            if len(q)>30: out.append(dict(evren=u,pencere=w,etki=ad,ay=len(q),hisse=int(n[k].median()),ust_alt_aylik=round(100*q.mean(),2),t=nw(q),ust_evren_aylik=round(100*e.mean(),2),t2=nw(e),ic=round(i.mean(),3),t_ic=nw(i)))
    if u=='u0':
        B=json.load(open(o.HER+'bilanco_8k.json')); sp=E.spy.Close; r=[]
        for t,L in B.items():
            if t not in E.ti: continue
            c=E.D[t].Close
            for x in L:
                j=c.index.searchsorted(pd.Timestamp(x))
                if j<1 or j+63>=len(c): continue
                s=sp.reindex(c.index); r.append((c.index[j],c.iloc[j+1]/c.iloc[j-1]-s.iloc[j+1]/s.iloc[j-1],c.iloc[j+62]/c.iloc[j+2]-s.iloc[j+62]/s.iloc[j+2]))
        P=pd.DataFrame(r,columns=['g','tepki','son']); P['q']=P.g.dt.to_period('Q'); P['p']=P.groupby('q').tepki.rank(pct=True)
        for w,x in (('2010-26','2010'),('2017-26','2017')):
            y=P[P.g>=x]; d=(y[y.p>.8].groupby('q').son.mean()-y[y.p<=.2].groupby('q').son.mean()).dropna(); out.append(dict(evren=u,pencere=w,etki='Bilanço sonrası sürüklenme (60 g toplam)',ay=len(d),hisse=len(y),ust_alt_aylik=round(100*d.mean(),2),t=nw(d,1)))
R=pd.DataFrame(out); R.to_csv('d9.csv',index=False); print(R.sort_values(['pencere','etki','evren']).to_string())
