"""Sınama 57: 2. hedefe (T2) dokunulan gün "devam" kararının zamanlaması (ChatGPT issue #28 yorum 8150009604; denetim kolu isteği, 28 Ara).
Yalnız ölçüm; kural değişikliği erdem'in kararı. Taban = canlıyla eşlenmiş kural (esle_aday, U0, 3 başlangıç günü), yalnız T2 anı değişir.

28 Ara sonrası portfoy_mtm.yol = B1 (erdem "Hatayı düzelt"); aşağıdaki "mevcut" düzeltme ÖNCESİ koddur ve sonuc_t2_karar_U0.json o kodla üretildi.
Mevcut (portfoy_mtm.yol, canlı takip._devam ile aynı): gün içinde yüksek ≥ T2 olunca AYNI GÜNÜN kapanışına bakılır; kapanış > EMA20 ise pozisyon
tutulur (stop = max(stop, H1), sonra kapanış − 2 ATR izleyen stop, bir tutma süresi daha), değilse T2 fiyatından GÜN İÇİNDE satılmış sayılır.
Sorun: satış T2'de gün içinde olur ama karar o anda bilinmeyen kapanışa dayanır → iyimser.
Seçenekler (ön kayıt, sonuç görülmeden):
  A1 T2'de her zaman sat (devam yok).
  A2 devam kararı önceden bilinen bilgiyle: dokunulan günden ÖNCEKİ kapanış > önceki EMA20 ise tut, değilse T2'de sat.
  B1 karar kapanışta: kapanış > EMA20 ise tut (mevcut gibi), değilse o günün KAPANIŞINDAN sat.
  B2 karar kapanışta: tutma aynı, değilse ERTESİ AÇILIŞTA sat.
Ölçüler: ANA 2010-26 / YAKIN 2017-26 / ESKİ 1996-2009 yıllık getiri ve en büyük düşüş (portföy, %0,2 maliyet), seçilen işlemlerin ortalama R'si
(R = (çıkış − giriş) / (giriş − stop); 2 haftada 1. hedefte yarı satış hesaba katılır). Çıktı: sonuc_t2_karar_U0.json."""
import os, sys, json, warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import portfoy_mtm as PM

_YOL0 = PM.yol
SECENEK = ('mevcut', 'A1', 'A2', 'B1', 'B2')


def yol_v(sec):
    """sec ∈ mevcut / A1 / A2 / B1 / B2 → portfoy_mtm.yol ile aynı imzalı fonksiyon (yalnız T2 anı farklı).
    'mevcut' = 28 Ara düzeltmesi ÖNCESİ portfoy_mtm.yol, burada dondurulmuş kopya (kapanış ≤ EMA20 → T2'den gün içi satış; ChatGPT yorum 8153277028).
    Düzeltilmiş portfoy_mtm.yol = B1."""
    if sec not in SECENEK: raise ValueError(sec)

    def yol(k, dd, n, tk, h1sat, acilis=False):
        g = k['ref']; st = k['stop']; t1 = g + tk * (k['t1'] - g); t2 = g + tk * (k['t2'] - g)
        i0 = dd.index.searchsorted(pd.Timestamp(k['gun']), side='right'); O, H, L, C = dd.Open.values, dd.High.values, dd.Low.values, dd.Close.values
        E20 = dd.EMA20.values; A = dd.ATR.values; ix = dd.index
        if i0 >= len(C): return None
        if acilis:
            e = O[i0]
            if not (e > st) or e >= t1: return None
            gt = ix[i0]
        else: e = g; gt = ix[i0 - 1]
        h1 = None; son = i0 + n; iz = False; uz = False; i = i0; ertesi = False

        def f(x, j, an, acik=False): return (gt, e, h1[0] if h1 else None, h1[1] if h1 else None, ix[min(j, len(C) - 1)], x, an, acik)
        while i < min(son, len(C)):
            o, hh, l, c = O[i], H[i], L[i], C[i]
            if ertesi: return f(o, i, 'acilis')                                  # B2: önceki gün kapanışta verilen satış kararı
            if o <= st and not (acilis and i == i0): return f(o, i, 'acilis')
            if l <= st: return f(st, i, 'gun')
            if not iz and hh >= t2:
                if h1 is None and h1sat: h1 = (ix[i], t1)
                if sec == 'A1': return f(t2, i, 'gun')
                if sec == 'A2':
                    if i >= 1 and C[i - 1] > E20[i - 1]: iz = True; st = max(st, t1); son = max(son, i + 1 + n)
                    else: return f(t2, i, 'gun')
                else:                                                            # mevcut / B1 / B2: karar kapanışta
                    if c > E20[i]: iz = True; st = max(st, t1); son = max(son, i + 1 + n)
                    elif sec == 'mevcut': return f(t2, i, 'gun')                 # eski kod: kapanışa bakıp gün içi T2 fiyatı
                    elif sec == 'B1': return f(c, i, 'kapanis')
                    else:
                        if i + 1 >= len(C): return f(c, i, 'kapanis', True)
                        ertesi = True; i += 1; continue
            elif h1 is None and h1sat and hh >= t1: h1 = (ix[i], t1)
            if iz: st = max(st, c - 2 * A[i])
            i += 1
            if i == son and i < len(C):
                cb = C[i - 1]
                if iz: return f(cb, i - 1, 'kapanis')
                if cb > g and not uz: uz = True; st = max(st, g); son = i + n; continue
                return f(cb, i - 1, 'kapanis')
        return f(C[-1], len(C) - 1, 'kapanis', True)
    return yol


def _r(p):
    """Tek işlemin R'si: (çıkış − giriş) / (giriş − başlangıç stopu); 1. hedefte yarı satış varsa yarısı H1 fiyatından."""
    e = float(p['giris_f']); rk = e - float(p['stop'])
    if not rk > 0: return np.nan
    h = p.get('h1_f')
    if h is not None and h == h: return 0.5 * (float(h) - e) / rk + 0.5 * (float(p['cikis_f']) - e) / rk
    return (float(p['cikis_f']) - e) / rk


def taban(g, L_):
    """yakin_donem.kos('taban') ile aynı: canlı seçim + portföy; defterle birlikte döner."""
    S = YD.secim(L_, g['H'][YD.SUT + ['yv']]); ok = K2.LKEY[L_]
    T_ = S.merge(g['OK'][g['OK'].sec == ok].drop(columns=['sec']), on='rid'); T_['sira'] = T_.groupby('gun').cumcount()
    cv, df_, atl = PM.portfoy(T_, YD.risk_f(L_), g['kapan'], 0.002, True, YD.G0['irx'], YD.G0['gunler'])
    return cv, df_, T_


def main():
    import multiprocessing as mp, concurrent.futures as cf, time
    import esle_aday as EA, yakin_donem as YD_, kacan2_sinama as K2_, sp500_yarim as SY, canli_esle as CE
    from tarihsel_sinama import veri
    global YD, K2; YD = YD_; K2 = K2_
    t0 = time.time(); D0 = veri(); spy = D0['SPY']; gunler = spy.index; YD.G0['gunler'] = gunler
    hv = pd.read_csv(os.path.join(HERE, 'hedge_veri.csv.gz'), parse_dates=['Date']).set_index('Date'); vix = hv['^VIX'].dropna()
    YD.G0['irx'] = hv['^IRX'].dropna().reindex(gunler).ffill().shift(1).to_dict()
    sp_ = spy.Close; dur = pd.Series(np.where(sp_ > sp_.rolling(200).mean(), 'normal', np.where(sp_ > sp_.rolling(50).mean(), 'acik', 'kapali')), index=gunler)
    v20 = sp_.pct_change().rolling(20).std(); yv = (v20 > v20.rolling(252).mean()).shift(1).fillna(False); YD.G0['yv'] = yv.to_numpy()
    tpi = pd.Series(np.arange(len(gunler)), index=gunler); sp126 = sp_.pct_change(126)
    DU = pd.read_csv(os.path.join(HERE, 'sp500_fiyat_durum.csv.gz'), parse_dates=['bas', 'bit'])
    T = [t for t in D0 if t != 'SPY']; YD.G0['sic'] = PM.sic_al(T); R, _ = CE.gercek(T)
    out = dict(aciklama=__doc__.split('\n')[0], tarih=str(pd.Timestamp.today().date()), pencere=YD.PEN, sonuc={})
    for faz in EA.FAZLAR:
        H = pd.read_csv(os.path.join(HERE, CE.FAZ[faz]), parse_dates=['gun']); H = H[H.t.isin(D0.keys()) & (H.gun >= SY.BAS)].reset_index(drop=True); H['hk'] = H.hk.fillna(0.0)
        PM.yol = _YOL0
        g, ev = EA.hazirla('U0', faz, H, D0, T, spy, vix, gunler, dur, tpi, yv, sp126, R, None, DU)
        print('faz', faz, 'hazır', json.dumps(ev, ensure_ascii=False)[:200], 'sn', round(time.time() - t0), flush=True)
        CK = {k: v for k, v in YD.CKS3.items() if k in K2.LKEY.values()}
        OK0 = g['OK'][~g['OK'].sec.isin(CK.keys())]; Hs = g['H'][g['H'].rid.isin(set(g['OK'][g['OK'].sec.isin(CK.keys())].rid))]
        cv0 = {}; so = {}
        for sec in SECENEK:
            PM.yol = yol_v(sec)
            with cf.ProcessPoolExecutor(mp_context=mp.get_context('fork')) as ex:
                oc = [r for L_ in ex.map(PM.olay, [(t, D0[t], g_.to_dict('records'), CK) for t, g_ in Hs.groupby('t')], chunksize=2) for r in L_]
            O = pd.DataFrame(oc); O = O[O.neden.isna()].drop(columns=['neden']) if 'neden' in O else O
            O = O.merge(g['H'][['rid', 'stop']], on='rid')
            for c in ('h1_t', 'h1_f'): O[c] = O[c].astype(object).where(O[c].notna(), None)
            g2 = dict(g, OK=pd.concat([OK0, O], ignore_index=True))
            for L_ in ('2h', '2a'):
                cv, df_, T_ = taban(g2, L_)
                rr = [_r(p) for p in df_]
                o_r = lambda a, z: (lambda v: round(float(np.nanmean(v)), 3) if len(v) else None)([x for x, p in zip(rr, df_) if a <= str(pd.Timestamp(p['giris_t']).date()) <= z])
                o = {k: dict(zip(('cagr', 'dd'), PM.ist(cv, a, z)), islem=sum(a <= str(pd.Timestamp(p['giris_t']).date()) <= z for p in df_),
                             R=o_r(a, z))
                     for k, (a, z) in YD.PEN.items()}
                o['cikis_an'] = pd.Series([p['cikis_an'] for p in df_]).value_counts().to_dict()
                if sec == 'mevcut': cv0[L_] = cv
                else:
                    a, z = YD.PEN['ANA_2010_2026']; m1 = PM.aylik(cv[(cv.index >= a) & (cv.index <= z)]); m0 = PM.aylik(cv0[L_][(cv0[L_].index >= a) & (cv0[L_].index <= z)])
                    d = (m1 - m0).dropna(); o['ANA_fark_aylik_nw_t'] = PM.nwt(d.to_numpy())
                so[f'{L_} · {sec}'] = o
                print('faz', faz, L_, sec, {k: (v['cagr'], v['dd'], v['R'], v['islem']) for k, v in o.items() if k in YD.PEN}, o.get('ANA_fark_aylik_nw_t'), flush=True)
        PM.yol = _YOL0
        out['sonuc'][f'faz{faz}'] = so
        json.dump(out, open(os.path.join(HERE, 'sonuc_t2_karar_U0.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
    print('süre sn', round(time.time() - t0), flush=True)


YD = K2 = None
if __name__ == '__main__':
    main()
