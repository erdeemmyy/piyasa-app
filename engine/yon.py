"""Piyasa yönü (Phantom Direction, sürüm 4): S&P 500 + 11 sektör için NORMAL / AYI / FIRSAT durumu ve geçmiş istatistikleri.
Algoritma piyasa_yonu/phantom_direction içindedir ve burada değiştirilmez; bu dosya yalnızca veriyi yeniler ve çıktıyı yon.json'a yazar.
Bir kaynak indirilemezse o kaynağın eski önbelleği (piyasa_yonu/data) kullanılır ve çıktıda 'eski_kaynaklar' içinde belirtilir."""
import os, sys, json, pathlib, datetime as dt, warnings, logging
warnings.filterwarnings('ignore'); logging.getLogger('yfinance').setLevel(logging.CRITICAL)
HERE=pathlib.Path(__file__).resolve().parent; ROOT=HERE/'piyasa_yonu'; DATA=ROOT/'data'; CACHE=HERE/'yon.json'
sys.path.insert(0,str(ROOT))
# FOMC karar günleri (toplantının 2. günü). Kaynak: federalreserve.gov, 12 Kas 2026 duyurusu.
FOMC=['2026-12-09','2027-01-27','2027-03-17','2027-04-28','2027-06-09','2027-07-28','2027-09-15','2027-11-17','2028-01-26']
FOMC_SEP={'2026-12-09','2027-03-17','2027-06-09','2027-09-15'}

def refresh():
    from phantom_direction import data
    bad=[]
    for name,fn,f in (('Yahoo',data.download_yahoo,'yahoo.csv'),('FRED',data.download_fred,'fred.csv'),('Opsiyon',data.download_options,'options.csv'),
                      ('Fear & Greed',data.download_fear_greed,'fear_greed.csv'),('SF Fed haber',data.download_sffed_news,'news_sffed.csv')):
        try:
            x=fn()
            if len(x)<200: raise ValueError('boş veri')
            x.to_csv(DATA/f)
        except Exception as e:
            bad.append(name); print('  indirilemedi, önbellek kullanılıyor:',name,type(e).__name__)
    return bad

def build(today=None,download=True):
    import pandas as pd
    from phantom_direction.engine import Engine
    from phantom_direction import data
    bad=refresh() if download else []
    eng=Engine(str(DATA)); eng.load()
    out=eng.predict_all()
    # grafik için her varlığın son ~1 yıllık geçmişi: [fiyat, durum harfi (N/A/F), bayrak (0 yok, 1 erken fırsat, 2 teyitli fırsat, 3 şok)], 2 günde bir
    for v in out['varliklar']:
        h=eng.history(v['sembol'],260)['gunler']; G=[]
        for i in range(len(h)-1,-1,-2):
            pair=h[max(i-1,0):i+1]; fl=max((3 if g['sok'] else 2 if g['teyitli_firsat'] else 1 if g['erken_firsat'] else 0) for g in pair)
            G.append([h[i]['fiyat'],h[i]['durum'][0],fl])
        v['g']=G[::-1]; v['g0']=h[0]['tarih'] if h else None
    # dinamik teknik puan (yon_teknik.py): algoritmanın durumunu değiştirmez, yanında ayrı bir parametre olarak verilir
    TK,MODEL={},None
    try:
        import yon_teknik
        TK,MODEL=yon_teknik.hepsi([v['sembol'] for v in out['varliklar']])
    except Exception as e: print('  teknik puan hesaplanamadı:',type(e).__name__,e)
    for v in out['varliklar']: v['tk']=TK.get(v['sembol'])
    out['tk_model']=MODEL
    # dip göstergeleri (dip.py): piyasa genişliği + put/call; algoritmanın durumunu değiştirmez
    try:
        import dip
        out['dip']=dip.build(today,daily=os.environ.get('WL_DAILY'),indir=download)
    except Exception as e: print('  dip göstergeleri hesaplanamadı:',type(e).__name__,e); out['dip']=None
    try:
        fg=data.load(str(DATA))['fg'].dropna()
        out['fg']=dict(v=round(float(fg.iloc[-1]),1),tarih=str(fg.index[-1].date()),w=round(float(fg.iloc[-6]),1),m=round(float(fg.iloc[-22]),1))
    except Exception: out['fg']=None
    t=pd.Timestamp(today or dt.date.today()).normalize()
    out['fomc']=[dict(d=d,days=int((pd.Timestamp(d)-t).days),sep=d in FOMC_SEP) for d in FOMC if pd.Timestamp(d)>=t][:4]
    out['eski_kaynaklar']=bad; out['built']=dt.datetime.utcnow().strftime('%Y-%m-%dT%H:%MZ')
    json.dump(out,open(CACHE,'w'),ensure_ascii=False)
    return out

def export():
    try: return json.load(open(CACHE))
    except Exception: return None

if __name__=='__main__':
    o=build(sys.argv[1] if len(sys.argv)>1 and not sys.argv[1].startswith('-') else None,download='--cache' not in sys.argv)
    s=o['varliklar'][0]; print('piyasa yönü:',s['veri_tarihi'],s['durum'],s['sinyal']['kod'],'· sektör',len(o['varliklar'])-1)
