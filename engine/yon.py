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

def dip_tepe_indir(dk=14):
    """Dip/tepe modelinin girdisi: endeks + 365 hissenin 1990'dan bugüne verisi (piyasa_yonu/dip_tepe/indir.py). Büyük dosyalar depoya yazılmaz."""
    import subprocess
    try:
        r=subprocess.run([sys.executable,str(ROOT/'dip_tepe'/'indir.py')],capture_output=True,text=True,timeout=60*dk,env=dict(os.environ,OMP_NUM_THREADS='1'))
        if r.returncode!=0: print('  dip/tepe verisi indirilemedi:',(r.stderr or '').strip().split('\n')[-1][:160]); return False
        return True
    except Exception as e: print('  dip/tepe verisi indirilemedi:',type(e).__name__); return False

def dip_tepe_hisse(eng,piyasa=None):
    """Modelin kendi evrenindeki (365 hisse) güncel skorlar. Kullanılanlar: DipTepe.tara, Onceden.onceden_tara, Engine._hisse_firsat (değiştirilmeden)."""
    import pandas as pd
    if os.environ.get('YON_DT')=='0': return None
    dt_=getattr(eng,'_dt',None); on=getattr(eng,'_on',None)
    if dt_ is None: return None
    os.chdir(ROOT); T=dt_.tara(); T=T[T.tarih==T.tarih.max()]; H={}
    for r in T.itertuples(): H[r.ticker]=dict(dip=[round(float(r.p_dip),3),bool(r.dip_sinyal),int(r.dip_yuzdelik)],tepe=[round(float(r.p_tepe),3),bool(r.tepe_sinyal),int(r.tepe_yuzdelik)])
    HED=('dip20','dip60','tepe20','tepe60'); ons={}
    if on is not None:
        try:
            O=on.onceden_tara(); O=O[O.tarih==O.tarih.max()]
            for r in O.itertuples():
                if r.ticker in H: H[r.ticker]['on']={h:[round(float(getattr(r,h+'_skor')),3),bool(getattr(r,h+'_sinyal'))] for h in HED}
            ons={h:int(O[h+'_sinyal'].sum()) for h in HED}
        except Exception as e: print('  önceden taraması yapılamadı:',type(e).__name__)
    na=0
    for fn in ('data/hisse_ohlcv_1990.pkl','data/hisse2_ohlcv.pkl'):      # hisse FIRSAT kuralı A
        try:
            pan=pd.read_pickle(fn)
            for t in pan.columns.get_level_values(0).unique():
                if t not in H: continue
                try:
                    p=pan[t]['Close'].dropna(); f=eng._hisse_firsat(p); H[t]['fa']=[bool(f['aktif']),f['kosullar']['hisse_52h_zirveden'],bool(f['enflasyon_uyarisi'])]; na+=int(bool(f['aktif']))
                except Exception: pass
        except Exception: pass
    KAP={}                                                                   # pozisyon kuralı için kapanış serileri
    for fn in ('data/hisse_ohlcv_1990.pkl','data/hisse2_ohlcv.pkl'):
        try:
            pan=pd.read_pickle(fn)
            for t in pan.columns.get_level_values(0).unique():
                if t in H: KAP[t]=pan[t]['Close'].dropna()
        except Exception: pass
    # uygulamadaki diğer hisseler (model evreni dışındakiler): aynı model, hissenin 1990'dan bugüne verisiyle
    ek=0
    try:
        import pickle, time as _t, yfinance as yf
        RR=pickle.load(open(HERE/'wl_res.pkl','rb')); EK=[t for t,r in RR.items() if r.get('src') in ('izleme','tarama') and t not in H][:int(os.environ.get('YON_EK_N','450'))]; son=_t.time()+60*float(os.environ.get('YON_EK_DK','7'))
        for i in range(0,len(EK),45):
            if _t.time()>son: break
            df=yf.download(EK[i:i+45],start='1990-01-01',progress=False,auto_adjust=True,threads=True,group_by='ticker'); df.index=pd.to_datetime(df.index).tz_localize(None)
            for t in EK[i:i+45]:
                try:
                    d=df[t][['Open','High','Low','Close','Volume']].dropna(subset=['Close'])
                    if len(d)<300: continue
                    r=dt_.hisse(t,d); x=dict(dip=[round(r['dip']['olasilik_skoru'],3),bool(r['dip']['sinyal']),int(r['dip']['gecmis_yuzdelik'])],tepe=[round(r['tepe']['olasilik_skoru'],3),bool(r['tepe']['sinyal']),int(r['tepe']['gecmis_yuzdelik'])],ek=1)
                    if on is not None and len(d)>=800:
                        try:
                            o=on.onceden_hisse(t,d); x['on']={h:[round(o[h]['skor'],3),bool(o[h]['sinyal'])] for h in HED}
                        except Exception: pass
                    try:
                        f=eng._hisse_firsat(d.Close); x['fa']=[bool(f['aktif']),f['kosullar']['hisse_52h_zirveden'],bool(f['enflasyon_uyarisi'])]
                    except Exception: pass
                    H[t]=x; KAP[t]=d.Close; ek+=1
                except Exception: pass
    except Exception as e: print('  evren dışı hisseler hesaplanamadı:',type(e).__name__,str(e)[:120])
    os.chdir(HERE)
    # kademeli pozisyon kuralı (dt_poz): durum dosyası günden güne taşınır
    PZ=None; PZ0=None; BT=None
    try:
        import dt_poz, numpy as np
        try: ST=json.load(open(HERE/'dt_durum.json'))
        except Exception: ST={}
        gun=int(np.busday_count('2000-01-03',str(T.tarih.max())[:10]))
        def poz(key,c,tepe,dip,par):
            d=ST.setdefault(key,{})
            if d.get('gun')==gun: return [d.get('w',1.0),d.get('kod','tam'),bool(d.get('azalt60',False)),bool(d.get('artti',False))]+([d['etiket']] if 'etiket' in d else [])
            # ekran bayrakları (algoritma kolu, denetim #10): [2] önceki 60 işlem gününde w<1 oldu mu, [3] w bugün arttı mı; [4] etiket = gerçek ağırlıktan ekran etiketi (issue #19/4); ağırlığı değiştirmez
            if 'son_azalt' not in d and key=='^GSPC' and BT and BT.get('son_azalt_tarih'): d['son_azalt']=int(np.busday_count('2000-01-03',BT['son_azalt_tarih']))
            r=dt_poz.adim(d,gun,float(c.iloc[-1]),float(c.iloc[-50:].mean()),float(c.iloc[-20:].mean()),bool(tepe),bool(dip),par['a'],par['b'],par['c'],par['K'])
            d['gun']=gun; d['kod']=r['kod']; d['azalt60']=r['azalt60']; d['artti']=r['artti']; d['etiket']=r['etiket']; return [r['w'],r['kod'],r['azalt60'],r['artti'],r['etiket']]
        for t,x in H.items():
            if t in KAP and len(KAP[t])>=60: x['poz']=poz(t,KAP[t],x['tepe'][1],x['dip'][1],dt_poz.PAR['hisse'])
        if piyasa and piyasa.get('dip') and getattr(dt_,'_g',None) is not None:
            o=piyasa.get('onceden') or {}; gc=dt_._g.Close.dropna()
            # Büyüme-trend (algoritma kolu, 13 Ara 2026): piyasa tepe/dip uyarısı artık S&P SMA200 + işsizlik kuralından gelir.
            # Eski model sinyaliyle hesaplanan pozisyon karşılaştırma için 'piyasa_poz_onceki' olarak kalır. Hata olursa eskiye düşer.
            try:
                import buyume_trend as BTR
                BT=BTR.hesapla(gc)
                PZ=poz('^GSPC',gc,BT['tepe'],BT['dip'],dt_poz.PAR['piyasa'])
                PZ0=poz('^GSPC_onceki',gc,(o.get('tepe20') or {}).get('sinyal'),piyasa['dip']['sinyal'] or (o.get('dip20') or {}).get('sinyal'),dt_poz.PAR['piyasa'])
                json.dump(BT,open(HERE/'buyume_trend.json','w'),ensure_ascii=False,indent=1)
            except Exception as e:
                print('  büyüme-trend hesaplanamadı, eski piyasa sinyali kullanılıyor:',type(e).__name__,str(e)[:120]); BT=None
                PZ=poz('^GSPC',gc,(o.get('tepe20') or {}).get('sinyal'),piyasa['dip']['sinyal'] or (o.get('dip20') or {}).get('sinyal'),dt_poz.PAR['piyasa'])
        json.dump(ST,open(HERE/'dt_durum.json','w'))
    except Exception as e: print('  pozisyon kuralı hesaplanamadı:',type(e).__name__,str(e)[:120]); dt_poz=None
    m=dt_.meta; om=getattr(on,'om',{}) if on is not None else {}
    PAR_=SIN_=None
    if dt_poz:
        PAR_={k:dict(v) for k,v in dt_poz.PAR.items()}; SIN_={k:dict(v) for k,v in dt_poz.SINAMA.items()}
        if BT:
            PAR_['piyasa'].update(tepe='S&P 500 200 günlük ortalamanın altında ve işsizlik 12 aylık ortalamasının üstünde (büyüme-trend)',
                                  dip='fiyat 200 günlük ortalamanın üstüne döndü ya da işsizlik ortalamanın altında')
            q=BT['sinama']; SIN_['piyasa']=dict(donem=q['donem']+', büyüme-trend kuralı',kural=q['kural'],altut=q['altut'],
                yari1=dict(donem=q['yari1']['donem'],kural=q['yari1']['kural'],altut=2.6),yari2=dict(donem=q['yari2']['donem'],kural=q['yari2']['kural'],altut=10.9),
                notu=q['notu']+' Önceki kural (dip/tepe modeli): %7,6 / -%49 / Sharpe 0,50.')
    return dict(tarih=str(T.tarih.max()),n=len(H),n_ek=ek,piyasa_poz=PZ,piyasa_poz_onceki=PZ0,piyasa_bt=BT,par=PAR_,sinama=SIN_,hisse=H,ozet=dict(dip=int(T.dip_sinyal.sum()),tepe=int(T.tepe_sinyal.sum()),kural_a=na,**ons),
                esik=dict(dip=round(m['hisse_dip']['esik'],3),tepe=round(m['hisse_tepe']['esik'],3),**{h:round(om['hisse_'+h]['esik'],3) for h in HED if 'hisse_'+h in om}))

def build(today=None,download=True):
    import pandas as pd
    from phantom_direction.engine import Engine
    from phantom_direction import data
    bad=refresh() if download else []
    if download and os.environ.get('YON_DT')!='0' and not dip_tepe_indir(): bad.append('Dip/tepe verisi')
    eng=Engine(str(DATA)); eng.load()
    out=eng.predict_all(); os.chdir(HERE)      # dip/tepe modülü çalışma klasörünü değiştirir; geri al
    # öğrenen dip/tepe modeli + önceden uyarı + hisse FIRSAT kuralı A: algoritmanın kendi işlevleri çağrılır, sonuçlar olduğu gibi aktarılır
    try: out['dt']=dip_tepe_hisse(eng,(out['varliklar'][0] or {}).get('dip_tepe'))
    except Exception as e: print('  hisse dip/tepe taraması yapılamadı:',type(e).__name__,str(e)[:150]); out['dt']=None
    os.chdir(HERE)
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
    # dinamik VIX (dinamik_vix.py, Algoritma #21): yalnız bilgi; durum, AL-SAT ve pozisyon ağırlığı bundan etkilenmez
    try:
        import dinamik_vix
        out['dvix']=dinamik_vix.hesapla(DATA/'yahoo.csv')
    except Exception as e: print('  dinamik VIX hesaplanamadı:',type(e).__name__,str(e)[:150]); out['dvix']=None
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
