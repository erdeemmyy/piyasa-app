"""BIST 100 (USD) dip / tepe olasılıkları: kullanıcının bist/ kodu DEĞİŞTİRİLMEDEN çalıştırılır (bist_kod/: dip_tepe_piyasa.hazirla + bugun.dip_tepe_piyasa mantığı).
Çıktı: bist_dt.json  →  piyasa2.py bunu BIST özetine ekler.
- Veri: Yahoo (170+ hisse, endeksler, USDTRY, VIX, SPY, EEM, altın, Brent). TCMB faizi ve TÜFE: FRED (çekilemezse pakette gelen son dosya).
- ABD rejimi özelliği: bist_kod/data/abd_durum.csv (geçmiş, değişim günleri) + her çalışmada yon.json'daki güncel durum bist_abd_durum.json'a eklenir.
- Eşik: pakette gelen görülmemiş (walk-forward) skorların %95'lik dilimi; yüzdelik de aynı skorlara göre.
- Eğitim her çalışmada kesinleşmiş etiketlerle yeniden yapılır (kullanıcının günlük tarayıcısındaki gibi)."""
import os, sys, json, time
HERE=os.path.dirname(os.path.abspath(__file__)); KOD=os.path.join(HERE,'bist_kod')
os.environ.setdefault('OMP_NUM_THREADS','1'); os.environ['PF_PIYASA_DIR']=os.path.join(HERE,'piyasa_yonu'); os.environ.setdefault('BIST_DATA',os.path.join(KOD,'data'))
sys.path.insert(0,KOD)
import numpy as np, pandas as pd
# s60 / arti: her uyarı bir kez sayılır (60 gün sessizlikten sonraki ilk sinyal), 2012-2026 USD; sinyal günü ortalaması (+6,9) tek olaya dayandığından kaldırıldı (kol/algoritma bist_uyari60.py).
# Ekran metni docs/app.js bistUyariNot'ta; iki yer birlikte güncellenir.
ISTAT=dict(tepe=dict(ad='Tepe bölgesi',auc=0.82,yak='11/25',s60=-2.5,arti=29,olay=17),odip20=dict(ad='20 gün içinde dip',auc=0.72,yak='11/25',s60=1.8,arti=43,olay=14),tum60=0.7,tum_arti=50,donem='2012–2026, 14 dip / 17 tepe uyarısı')
def fred():
    import urllib.request
    for sid in ('IRSTCI01TRM156N','CPALTT01TRM659N'):
        try:
            b=urllib.request.urlopen(urllib.request.Request(f'https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}',headers={'User-Agent':'Mozilla/5.0 (WatchlistResearch; research-bot)'}),timeout=40).read().decode()
            if b.count('\n')>300 and sid in b.split('\n')[0]: open(os.path.join(KOD,'data',f'fred_{sid}.csv'),'w').write(b)
        except Exception as e: print('  FRED alınamadı (paketteki dosya kullanılır):',sid,type(e).__name__)
def abd_durum(idx):
    d=pd.read_csv(os.path.join(KOD,'data','abd_durum.csv'),index_col=0,parse_dates=True)['durum']
    fn=os.path.join(HERE,'bist_abd_durum.json')
    try: ek=json.load(open(fn))
    except Exception: ek={}
    try:
        y=json.load(open(os.path.join(HERE,'yon.json'))); v=next(x for x in y['varliklar'] if x.get('sembol')=='SPY'); du=str(v.get('durum') or '').upper()
        du='FIRSAT' if 'FIRSAT' in du else 'AYI' if 'AYI' in du else 'NORMAL'; ek[str(y.get('tarih') or pd.Timestamp.today().date())[:10]]=du; json.dump(ek,open(fn,'w'))
    except Exception: pass
    if ek: d=pd.concat([d,pd.Series(ek).rename(index=pd.Timestamp)]); d=d[~d.index.duplicated(keep='last')].sort_index()
    return d.reindex(idx,method='ffill')
def main():
    t0=time.time(); os.chdir(KOD); fred()
    from bist import veri, ortak
    ortak.abd_durum=abd_durum
    ham=os.path.join(veri.DATA,'hisse_ham.pkl')
    if os.path.exists(ham): os.remove(ham)
    veri.indir_hepsi()
    import dip_tepe_piyasa as DP
    from bist.dt_ortak import model, temiz
    D,F=DP.hazirla(); out=dict(tarih=str(D.tarih.iloc[-1].date()),istat=ISTAT)
    for hedef in ('tepe','odip20'):
        tr=D[D[hedef].notna()]; Fk=[f for f in F if tr[f].notna().sum()>=250]
        m=model('gbm',30).fit(temiz(tr[Fk]),tr[hedef].astype(int)); p=float(m.predict_proba(temiz(D[Fk].iloc[[-1]]))[:,1][0])
        o=pd.read_csv(os.path.join(KOD,'sonuclar',f'oos_{hedef}.csv')).p.values; es=float(np.quantile(o,0.95))
        out[hedef]=dict(p=round(p,3),esik=round(es,3),yuzdelik=round(float((o<p).mean()),3),sinyal=bool(p>=es))
    json.dump(out,open(os.path.join(HERE,'bist_dt.json'),'w'),ensure_ascii=False)
    print('BIST dip/tepe:',out['tarih'],{k:out[k] for k in ('tepe','odip20')},round(time.time()-t0),'sn')
if __name__=='__main__': main()
