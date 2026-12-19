"""Pan-Poteshman (RFS 2006) halka açık karşılığı: OCC günlük hacmi, hesap türüne göre (C müşteri, F kurum, M piyasa yapıcı).
Açılış/kapanış ve alıcı/satıcı ayrımı YOK. Girdi: gün dosyaları (underlying, actype, porc, quantity) <dizin>/YYYYMMDD.csv.
Sinyal D günü kapanıştan sonra bilinir → giriş D+1 AÇILIŞ. Getiriler piyasa (kesit) ortalamasından arındırılmış.
Ölçüm: her gün put payına göre beşli; en düşük − en yüksek put payı. Ayrıca 'anormal' put payı (kendi 20 günlük ortalamasından fark)."""
import sys,glob,os,json,numpy as np,pandas as pd,yfinance as yf
D=sys.argv[1] if len(sys.argv)>1 else '/tmp/occ/gun'
fs=sorted(glob.glob(os.path.join(D,'*.csv')))
x=pd.concat([pd.read_csv(f).assign(tarih=pd.Timestamp(os.path.basename(f)[:8])) for f in fs if os.path.getsize(f)>0])
pv=x.pivot_table(index=['tarih','underlying'],columns=['actype','porc'],values='quantity',aggfunc='sum',fill_value=0)
pv.columns=[a+b for a,b in pv.columns]; pv=pv.reset_index()
AS=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','all_syms.json')))
HIS={a['t'] for a in AS if not a.get('etf')}          # yalnız hisse (ETF'lerde put çoğunlukla korunma)
top=pv[pv.underlying.isin(HIS)].assign(v=lambda d:d.filter(regex='^[CFM][CP]$').sum(1)).groupby('underlying').v.mean().nlargest(600).index
pv=pv[pv.underlying.isin(top)]
print('gün',pv.tarih.nunique(),'hisse',pv.underlying.nunique())
cache='/tmp/occ/fiyat2.pkl'
if os.path.exists(cache): P=pd.read_pickle(cache)
else:
    P=yf.download(sorted(pv.underlying.unique()),start=str((pv.tarih.min()-pd.Timedelta(days=40)).date()),auto_adjust=True,progress=False,threads=True)[['Open','Close']];P.to_pickle(cache)
O,C=P['Open'],P['Close'];O.index=pd.to_datetime(O.index).tz_localize(None);C.index=O.index
gunler=C.index
def ileri(u):   # D sinyal günü → D+1 açılıştan D+u kapanışa
    R={}
    for i in range(len(gunler)-u):
        R[gunler[i]]=C.iloc[i+u]/O.iloc[i+1]-1
    return pd.DataFrame(R).T
sonuc={}
for ad,(c,p) in {'musteri':('CC','CP'),'kurum':('FC','FP'),'piyasa_yap':('MC','MP')}.items():
    if c not in pv: continue
    z=pv[['tarih','underlying',c,p]].copy(); z=z[z[c]+z[p]>=100]; z['pp']=z[p]/(z[c]+z[p])
    z=z.sort_values('tarih'); z['ppa']=z.pp-z.groupby('underlying').pp.transform(lambda s:s.rolling(20,min_periods=10).mean().shift(1))
    for u in (1,5,20):
        R=ileri(u); R=R.sub(R.mean(1),axis=0)
        st=R.stack().rename('r').reset_index(); st.columns=['tarih','underlying','r']
        m=z.merge(st,on=['tarih','underlying'])
        for sin in ('pp','ppa'):
            f=[]
            for d,y in m.dropna(subset=[sin,'r']).groupby('tarih'):
                if len(y)<50: continue
                q=pd.qcut(y[sin].rank(method='first'),5,labels=False); f.append((d,y.r[q==0].mean()-y.r[q==4].mean()))
            if not f: continue
            f=pd.Series(dict(f)); y1=f[f.index<'2026-01-01']; y2=f[f.index>='2026-01-01']
            def ozet(s):
                if len(s)<20: return None
                t=s.mean()/s.std(ddof=1)*np.sqrt(len(s)/u); return dict(gun=len(s),fark_bp=round(s.mean()*1e4,1),t=round(t,2),arti=round((s>0).mean()*100))
            sonuc[f'{ad}_{sin}_{u}g']=dict(tum=ozet(f),y2025=ozet(y1),y2026=ozet(y2))
            print(ad,sin,u,sonuc[f'{ad}_{sin}_{u}g'],flush=True)
json.dump(sonuc,open(os.path.join(os.path.dirname(__file__),'veri','sonuc10_occ.json'),'w'),ensure_ascii=False,indent=1)
