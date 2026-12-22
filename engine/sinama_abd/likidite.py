"""Motor-ABD sınaması 43b (erdem 22 Ara: "bazı hisseler piyasa öncesi/sonrası neredeyse hareket etmiyor", "hacimsiz yani"): likidite incelemesi. Yalnız rapor.
1) Evrendeki (sabit fiyat kopyası, 574 hisse) her hissenin son 20 seans ortalama işlem tutarı (kapanış × hacim) ve dağılımı.
2) Seans dışı hacim: Yahoo 1 saatlik mumlar, son 60 gün, prepost=True; ABD/New York saatiyle 09:30-16:00 dışındaki mumlar "seans dışı".
   Her hisse için seans dışı hacmin toplam hacme oranı ve günlük ortalama seans dışı işlem tutarı. Yahoo'nun seans dışı verisi eksik olabilir (bilgi amaçlı).
3) 2026'da canlı havuzda (canli_havuz.csv.gz, 23 Eyl 2026'ya kadar) kurulum veren hisseler ve sanal hesapta (paper.json, 22 Ara main kopyası) AL alan hisseler ayrıca.
Listede dolar cinsinden likidite alt sınırı YOK (abd_liste.py yalnız göreli hacim: kırılım hacmi > 1,3 × 20 g ort.; evren ATR% ve beta ile seçiliyor).
Çıktı: sonuc_likidite.json, likidite_hisse.csv.gz"""
import os, sys, json, time, warnings; warnings.filterwarnings('ignore')
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, HERE)
import rsi_uyum_sinama as RU
from tarihsel_sinama import veri


def seans_disi(T):
    import yfinance as yf
    out = {}
    for i in range(0, len(T), 40):
        part = T[i:i + 40]; yt = [t.replace('.', '-') for t in part]; x = None
        for k in range(3):
            try:
                x = yf.download(yt, period='60d', interval='1h', prepost=True, auto_adjust=False, group_by='ticker', progress=False, threads=True); break
            except Exception as ex:
                print('indirme hatası', type(ex).__name__, flush=True); time.sleep(5)
        if x is None: continue
        for t, y in zip(part, yt):
            try:
                d = (x[y] if len(yt) > 1 else x)[['Close', 'Volume']].dropna()
                if not len(d): continue
                ix = d.index.tz_convert('America/New_York') if d.index.tz is not None else d.index.tz_localize('UTC').tz_convert('America/New_York')
                dk = ix.hour * 60 + ix.minute; ic = (dk >= 570) & (dk < 960)
                tut = d.Close * d.Volume; gun = pd.Index(ix.date)
                dis = tut[~ic].groupby(gun[~ic]).sum(); top = tut.groupby(gun).sum()
                out[t] = dict(seans_disi_pay=round(float(d.Volume[~ic].sum() / d.Volume.sum()), 4) if d.Volume.sum() > 0 else None,
                              seans_disi_tutar_gun=float(dis.reindex(top.index).fillna(0).mean()), gun=int(len(top)))
            except Exception as ex:
                print('seans dışı', t, type(ex).__name__, flush=True)
        print('seans dışı', i, len(out), flush=True)
    return out


if __name__ == '__main__':
    t0 = time.time(); D = veri(); T = sorted(t for t in D if t != 'SPY')
    rows = []
    for t in T:
        d = D[t].dropna(subset=['Close']); tv = (d.Close * d.Volume)
        rows.append(dict(t=t, son_gun=str(d.index[-1].date()), tutar20=float(tv.iloc[-20:].mean()), tutar20_ort_hacim=float(d.Volume.iloc[-20:].mean()), fiyat=float(d.Close.iloc[-1])))
    X = pd.DataFrame(rows)
    CH = pd.read_csv(os.path.join(HERE, 'canli_havuz.csv.gz'), parse_dates=['gun']); k26 = set(CH[CH.gun >= '2026-01-01'].t)
    P = json.load(open(os.path.join(HERE, 'girdi', 'paper_22ara.json'))); pap = set()
    for h in P['hesap'].values(): pap |= {p['t'] for p in h['pozisyon'] + h['kapanan']}
    X['kurulum_2026'] = X.t.isin(k26); X['sanal_hesap'] = X.t.isin(pap)
    SD = seans_disi(sorted(set(T) | pap))
    X['seans_disi_pay'] = X.t.map(lambda t: (SD.get(t) or {}).get('seans_disi_pay')); X['seans_disi_tutar_gun'] = X.t.map(lambda t: (SD.get(t) or {}).get('seans_disi_tutar_gun'))
    X.to_csv(os.path.join(HERE, 'likidite_hisse.csv.gz'), index=False)
    def dag(s): s = s.dropna(); return {f'%{int(q * 100)}': round(float(s.quantile(q)) / 1e6, 2) for q in (.05, .1, .25, .5)} if len(s) else None
    out = dict(tarih=str(pd.Timestamp.today().date()), aciklama=__doc__.split('\n')[0], hisse=len(X), son_gun=X.son_gun.max(),
               tutar20_milyon_dolar=dict(tum=dag(X.tutar20), kurulum_2026=dag(X[X.kurulum_2026].tutar20)),
               esik_alti={f'< {m} milyon $': dict(tum=int((X.tutar20 < m * 1e6).sum()), kurulum_2026=int(((X.tutar20 < m * 1e6) & X.kurulum_2026).sum())) for m in (5, 10, 25)},
               seans_disi=dict(veri_olan=int(X.seans_disi_pay.notna().sum()), pay_ortanca=float(X.seans_disi_pay.median()) if X.seans_disi_pay.notna().any() else None,
                               gunluk_tutar_ortanca_bin_dolar=round(float(X.seans_disi_tutar_gun.median()) / 1e3, 1) if X.seans_disi_tutar_gun.notna().any() else None,
                               gunluk_100bin_dolar_alti=int((X.seans_disi_tutar_gun < 1e5).sum()), gunluk_100bin_dolar_alti_kurulum_2026=int(((X.seans_disi_tutar_gun < 1e5) & X.kurulum_2026).sum())),
               en_dusuk_20_kurulum_2026=X[X.kurulum_2026].nsmallest(20, 'tutar20')[['t', 'tutar20', 'fiyat', 'seans_disi_pay', 'seans_disi_tutar_gun']].round(4).to_dict('records'),
               sanal_hesap=X[X.sanal_hesap][['t', 'tutar20', 'seans_disi_pay', 'seans_disi_tutar_gun']].round(4).to_dict('records'),
               sanal_hesap_evren_disi=sorted(pap - set(T)))
    print(json.dumps({k: v for k, v in out.items() if k not in ('en_dusuk_20_kurulum_2026',)}, ensure_ascii=False, default=str)[:3000], flush=True)
    for r in out['en_dusuk_20_kurulum_2026']: print(r, flush=True)
    RU.yaz_json(out, os.path.join(HERE, 'sonuc_likidite.json')); print('süre sn', round(time.time() - t0), flush=True)
