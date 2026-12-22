"""Motor-ABD sınaması 45c (Genel Müdür 22 Ara: erdem'in "piyasa öncesi/sonrası neredeyse hareket etmiyor, hacimsiz" gözleminin nedeni): CANLI takip kayıtları.
Girdi: girdi/takip_22ara.json (main engine/takip.json, 22 Ara kopyası: 11-21 Ara sinyalleri) + girdi/paper_22ara.json (sanal hesap).
Her hisse için: son 20 seans ortalama işlem tutarı ve son kapanış (Yahoo günlük, auto_adjust=False), seans dışı hacim (Yahoo 1 saatlik, prepost, 60 gün; likidite.seans_disi),
hangi listeden geldiği (wl_list: WL ana izleme = run_an 20 milyon $ süzgecinden muaf, KEYPF muaf, SCAN tarama, ETF).
"Seans dışı zayıf" = günlük seans dışı işlem tutarı < 100 bin $ ya da seans dışı hacim payı < %0,3 (eşikler sonuçtan önce; Yahoo seans dışı verisi eksik olabilir).
Yalnız rapor. Çıktı: sonuc_takip_hacim.json, takip_hacim.csv.gz"""
import os, sys, json, time, warnings; warnings.filterwarnings('ignore')
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, HERE)
import rsi_uyum_sinama as RU
from likidite import seans_disi
from wl_list import WL, SCAN, KEYPF
from etf_map import ETF_UNIV


def gunluk(T):
    import yfinance as yf
    out = {}
    for i in range(0, len(T), 40):
        part = T[i:i + 40]; x = None
        for k in range(3):
            try: x = yf.download(part, period='3mo', interval='1d', auto_adjust=False, group_by='ticker', progress=False, threads=True); break
            except Exception as ex: print('indirme hatası', type(ex).__name__, flush=True); time.sleep(5)
        if x is None: continue
        for t in part:
            try:
                d = x[t][['Close', 'Volume']].dropna()
                if len(d) >= 20: out[t] = dict(fiyat=float(d.Close.iloc[-1]), tutar20=float((d.Close * d.Volume).iloc[-20:].mean()), son_gun=str(d.index[-1].date()))
            except Exception: pass
    return out


if __name__ == '__main__':
    t0 = time.time()
    K = json.load(open(os.path.join(HERE, 'girdi', 'takip_22ara.json')))['kayit']
    P = json.load(open(os.path.join(HERE, 'girdi', 'paper_22ara.json'))); pap = set()
    for h in P['hesap'].values(): pap |= {p['t'] for p in h['pozisyon'] + h['kapanan']}
    tk = {}
    for k in K: tk.setdefault(k['t'], []).append(k)
    T = sorted(set(tk) | pap); G = gunluk(T); SD = seans_disi(T)
    rows = []
    for t in T:
        g = G.get(t, {}); s = SD.get(t) or {}
        kay = tk.get(t, [])
        rows.append(dict(t=t, liste='izleme (WL, muaf)' if t in WL else 'KEYPF (muaf)' if t in KEYPF else 'tarama (SCAN)' if t in SCAN else 'ETF' if t in ETF_UNIV else 'diğer',
                         kayit=len(kay), pencere='/'.join(sorted({k.get('w', '') for k in kay})), durum='/'.join(sorted({k.get('durum', '') for k in kay})), sanal=t in pap,
                         fiyat=g.get('fiyat'), tutar20=g.get('tutar20'), seans_disi_pay=s.get('seans_disi_pay'), seans_disi_tutar_gun=s.get('seans_disi_tutar_gun')))
    X = pd.DataFrame(rows); X['seans_disi_zayif'] = (X.seans_disi_tutar_gun < 1e5) | (X.seans_disi_pay < 0.003)
    X['run_an_gecer'] = (X.liste != 'tarama (SCAN)') | ((X.fiyat >= 5) & (X.tutar20 >= 2e7))
    X.to_csv(os.path.join(HERE, 'takip_hacim.csv.gz'), index=False)
    Z = X[X.seans_disi_zayif]
    out = dict(tarih=str(pd.Timestamp.today().date()), aciklama=__doc__.split('\n')[0], hisse=len(X), takip_kayit=len(K),
               seans_disi_verisi=int(X.seans_disi_pay.notna().sum()), seans_disi_zayif=int(len(Z)),
               zayif_liste=Z.liste.value_counts().to_dict(), tum_liste=X.liste.value_counts().to_dict(),
               tutar20_ortanca_milyon=dict(zayif=round(float(Z.tutar20.median()) / 1e6, 1) if len(Z) else None, digerleri=round(float(X[~X.seans_disi_zayif].tutar20.median()) / 1e6, 1)),
               seans_disi_pay_ortanca=float(X.seans_disi_pay.median()), korelasyon_log_tutar=round(float(X[['tutar20', 'seans_disi_tutar_gun']].dropna().apply(lambda c: c.clip(lower=1)).transform('log').corr().iloc[0, 1]), 2),
               zayiflar=Z.sort_values('seans_disi_tutar_gun')[['t', 'liste', 'pencere', 'durum', 'fiyat', 'tutar20', 'seans_disi_pay', 'seans_disi_tutar_gun', 'run_an_gecer']].round(4).to_dict('records'),
               veri_yok=sorted(X[X.seans_disi_pay.isna()].t))
    print(json.dumps({k: v for k, v in out.items() if k != 'zayiflar'}, ensure_ascii=False, default=str), flush=True)
    for r in out['zayiflar']: print(r, flush=True)
    RU.yaz_json(out, os.path.join(HERE, 'sonuc_takip_hacim.json')); print('süre sn', round(time.time() - t0), flush=True)
