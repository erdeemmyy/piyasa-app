"""Sınama 44b: gün içi girişin gerçek sırası (Yahoo 1 saatlik mum, son ~2 yıl). Sonuçtan önce yazıldı.
S sinyali (geri çekilen liderde önceki günün tepesinin aşılması): giriş = tepenin aşıldığı ilk saatlik mumda max(açılış, tepe). Stop = o ana kadarki gün dibi
(yalnız ÖNCEKİ saatlik mumlar; ilk saatte aşılırsa o saatin açılışı ile tepe altı 0,5 ADR'nin yükseği kullanılmaz, stop = giriş − 0,5 ADR). Stop girişin ≥ %0,3, ≤ 1 ADR altında.
Giriş saatinde dip ≤ stop: K(ötümser)=stop oldu, İ(yimser)=kapanış ≤ stop ise oldu. Sonraki saatlerde dip ≤ stop: stop oldu. Sonrası günlük kurallar (3R yarı, EMA9)."""
import sys; sys.argv=[sys.argv[0],'u0']
from geri_cekilme_sinama import *
import yfinance as yf
bas=pd.Timestamp('2025-01-02'); X=sinyal('S+'); X=X[G[X.gi]>=bas].reset_index(drop=True); TT=sorted(X.t.unique()); H1={}
for a in range(0,len(TT),40):
    z=yf.download(TT[a:a+40],start='2025-01-02',end='2026-12-19',interval='1h',auto_adjust=False,group_by='ticker',progress=False,threads=8)
    for t in TT[a:a+40]:
        try: h=z[t].dropna(subset=['Close']); h.index=h.index.tz_convert('America/New_York'); H1[t]=dict(list(h.groupby(h.index.date)))
        except Exception as e: pass
rows={'K':[],'İ':[]}; yok=0; amb=0; ilk=0
for k in X.itertuples():
    b=H1.get(k.t,{}).get(G[k.gi].date()); f=F[k.t]
    if b is None or len(b)<5: yok+=1; continue
    of=b.Open.iloc[0]/f['O'][k.gi]; tep=f['H'][k.j]*of; A=f['adr'][k.j]
    w=np.flatnonzero(b.High.to_numpy()>tep)
    if not len(w): yok+=1; continue
    i=int(w[0]); e=max(b.Open.iloc[i],tep); st=b.Low.iloc[:i].min() if i else e*(1-0.5*A)
    if i==0: ilk+=1
    if not 0.003<=(e-st)/e<=A: continue
    son=b.Low.iloc[i+1:].min() if i+1<len(b) else np.inf
    for m in rows:
        s0=(b.Low.iloc[i]<=st) if m=='K' else (b.Close.iloc[i]<=st); 
        rows[m].append((k.t,k.j,k.gi,'acilis',e/of,st/of,k.m63,bool(s0 or son<=st)))
    amb+=b.Low.iloc[i]<=st
print('sinyal',len(X),'saatlik veri yok',yok,'ilk saatte kırılan',ilk,'belirsiz giriş saati',int(amb))
for m,r in rows.items():
    Y=sec(tamamla(pd.DataFrame(r,columns=list(X.columns)))); cv,n,atl=port(Y,0.005,str(bas.date())); print(m,rist(Y,'2025-01-01','2026-12-31'),PM.ist(cv),n,atl)
for g in ('K','KA','S-','S+'):
    Y=sec(tamamla(sinyal(g))); print(g,'aynı dönem',rist(Y,'2025-01-01','2026-12-31'))
print('SPY',PM.ist(SPY.Close,str(bas.date()),'2026-12-31'))
