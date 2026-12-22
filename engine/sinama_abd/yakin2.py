"""Motor-ABD sınaması 44 (erdem 22 Ara): (1) "hacimlenen şirketler üstünden yap" → dolar hacmi yükselen hisseleri öne alma; (2) "20 gün fazla, duruma göre
değişebilir" → duruma bağlı çıkış. Yalnız rapor; kurala bağlamadan önce erdem'e sorulur.
Taban = canlı kurallar + 22 Ara likidite alt sınırı (kurulum günü 20 g ort. işlem tutarı ≥ 10 milyon $; abd_liste.MIN_TUTAR). Pencereler, evrenler, plasebo,
anlamlılık ve önerilen ölçüt Sınama 43 ile aynı (yakin_donem.py): ANA 2010-2026, YAKIN 2017-2026, ESKİ 1996-2009 kontrol; U0 bizim havuz, U2 o günkü S&P üyeleri.

Adaylar (tanımlar sonuçtan önce):
 Dolar hacmi (2 hafta ve 2 ay):
  D1 dolar hacmi artıyor (20 g ort. tutar / 120 g ort. tutar ≥ 1,5) → öne
  D2 sıra anahtarı = 20 g / 120 g ort. tutar oranı (kırılım hacim katı yerine)
  D3 sıra anahtarı = kırılım günü dolar tutarı (kapanış × hacim; "en çok para dönen")
 Duruma bağlı çıkış, 2 haftalık (canlı: 10 g, H1'de yarı satış, 2. hedefte EMA20 üstündeyse izleyen; süre sonunda kârdaysa stop girişe + 10 g bir kez):
  C1 yatayda erken çık: 5. gün kapanışında 1. hedefe gidilmemiş ve kâr yoksa (kapanış ≤ giriş) çık
  C2 hedefe gidiyorsa uzat: 1. hedef görüldüyse süre 20 güne çıkar
  C3 trendde uzat: süre sonunda kapanış girişin ve EMA20'nin üstündeyse 10 g uzat (stop ≥ giriş), koşul sürdükçe tekrar, en çok 40 g
  C4 C1 + C2
  C5 [kendi] momentum kaybında çık: 3. günden sonra kapanış EMA10'un altına inerse kapanışta çık, en çok 20 g
 Duruma bağlı çıkış, 2 aylık (canlı: 60 g, hedef ×1,5, yarı satış yok):
  C6 yatayda erken çık: 20. gün kapanışında kâr yoksa çık
  C7 trendde uzat: süre sonunda kapanış girişin ve EMA20'nin üstündeyse 20 g uzat, en çok 120 g
  C8 [kendi] C6 + C7
Süresiz izleyen stop (Sınama 18 Ara 4. tur: kötü) tekrar edilmedi. Çıkış adaylarında plasebo yok (yapı değişikliği), t ve dönemler raporlanır.
Çıktı: sonuc_yakin2.json."""
import os, sys, time, concurrent.futures as cf, multiprocessing as mp, warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(HERE); sys.path.insert(0, ENG); sys.path.insert(0, HERE)
import portfoy_mtm as PM
import rsi_uyum_sinama as RU
import sp500_yarim as SY
import kacan2_sinama as K2
import trade_engine as TE
import yakin_donem as YD
from sp500_vix import uye_maskesi
from tarihsel_sinama import veri

MOD = {  # ad: (n, tk, h1sat, ayar)
    'C1': (10, 1.0, True, dict(erken=(5, 0.0))), 'C2': (10, 1.0, True, dict(h1uzat=20)), 'C3': (10, 1.0, True, dict(trend=(10, 40))),
    'C4': (10, 1.0, True, dict(erken=(5, 0.0), h1uzat=20)), 'C5': (10, 1.0, True, dict(ema10=3, tavan=20)),
    'C6': (60, 1.5, False, dict(erken=(20, 0.0))), 'C7': (60, 1.5, False, dict(trend=(20, 120))), 'C8': (60, 1.5, False, dict(erken=(20, 0.0), trend=(20, 120))),
}


def yol2(k, dd, n, tk, h1sat, ay):
    """portfoy_mtm.yol (açılış girişi) + duruma bağlı süre. Dönüş biçimi yol ile aynı."""
    g = k['ref']; st = k['stop']; t1 = g + tk * (k['t1'] - g); t2 = g + tk * (k['t2'] - g)
    i0 = dd.index.searchsorted(pd.Timestamp(k['gun']), side='right'); O, H, L, C = dd.Open.values, dd.High.values, dd.Low.values, dd.Close.values
    E20 = dd.EMA20.values; E10 = dd.EMA10.values; A = dd.ATR.values; ix = dd.index
    if i0 >= len(C): return None
    e = O[i0]
    if not (e > st) or e >= t1: return None
    gt = ix[i0]; h1 = None; h1g = False; son = i0 + n; iz = False; uz = False; i = i0
    tavan = i0 + ay.get('tavan', 10 ** 6); trend = ay.get('trend'); erken = ay.get('erken'); hu = ay.get('h1uzat'); em = ay.get('ema10')
    if trend: tavan = min(tavan, i0 + trend[1])
    def f(x, j, an, acik=False): return (gt, e, h1[0] if h1 else None, h1[1] if h1 else None, ix[min(j, len(C) - 1)], x, an, acik)
    while i < min(son, len(C)):
        o, hh, l, c = O[i], H[i], L[i], C[i]
        if o <= st and i != i0: return f(o, i, 'acilis')
        if l <= st: return f(st, i, 'gun')
        if not iz and hh >= t2:
            if h1 is None and h1sat: h1 = (ix[i], t1)
            h1g = True
            if c > E20[i]: iz = True; st = max(st, t1); son = max(son, i + 1 + n)
            else: return f(t2, i, 'gun')
        elif hh >= t1:
            h1g = True
            if h1 is None and h1sat: h1 = (ix[i], t1)
        if h1g and hu: son = max(son, i0 + hu)
        if iz: st = max(st, c - 2 * A[i])
        if erken and not iz and i - i0 + 1 == erken[0] and not h1g and c <= e * (1 + erken[1]): return f(c, i, 'kapanis')
        if em and not iz and i - i0 + 1 > em and c < E10[i]: return f(c, i, 'kapanis')
        i += 1
        if i >= tavan and i < len(C): return f(C[i - 1], i - 1, 'kapanis')
        if i == son and i < len(C):
            cb = C[i - 1]
            if iz: return f(cb, i - 1, 'kapanis')
            if trend:
                if cb > e and cb > E20[i - 1] and i < tavan: st = max(st, e); son = min(i + trend[0], tavan); continue
                return f(cb, i - 1, 'kapanis')
            if cb > g and not uz: uz = True; st = max(st, g); son = i + n; continue
            return f(cb, i - 1, 'kapanis')
    return f(C[-1], len(C) - 1, 'kapanis', True)


def olay2(a):
    t, d, R = a; out = []
    try:
        dd = TE.ind(d); dd['EMA10'] = dd.Close.ewm(span=10, adjust=False).mean()
        for k in R:
            for ad, (n, tk, h, ay) in MOD.items():
                r = yol2(k, dd, n, tk, h, ay)
                if r: out.append(dict(rid=k['rid'], sec=ad, giris_t=r[0], giris_f=r[1], h1_t=r[2], h1_f=r[3], cikis_t=r[4], cikis_f=r[5], cikis_an=r[6], acik=r[7], giris_an='acilis'))
    except Exception as ex: print('olay2 hata', t, type(ex).__name__, ex, flush=True)
    return out


def tutar(a):
    t, d, gs = a
    try:
        tv = (d.Close * d.Volume); t20 = tv.rolling(20).mean(); t120 = tv.rolling(120).mean()
        g = sorted(gs); return pd.DataFrame(dict(t=t, gun=g, tutar20=t20.reindex(g).to_numpy(), tutar120=t120.reindex(g).to_numpy(), tutar_gun=tv.reindex(g).to_numpy()))
    except Exception as ex:
        print('tutar hata', t, type(ex).__name__, flush=True); return pd.DataFrame()


def aday_tanim():
    o = {}
    for L_ in ('2h', '2a'):
        o[f'D1 dolar hacmi artıyor (20g/120g ≥ 1,5) · öne · {L_}'] = (L_, 'one', 'dartis')
        o[f'D2 sıra: dolar hacmi oranı 20g/120g · {L_}'] = (L_, 'anahtar', 'doran')
        o[f'D3 sıra: kırılım günü dolar tutarı · {L_}'] = (L_, 'anahtar', 'tutar_gun')
    o.update({'C1 yatayda erken çık (5. gün)': ('2h', 'cikis', 'C1'), 'C2 hedefe gidiyorsa 20 güne uzat': ('2h', 'cikis', 'C2'),
              'C3 trendde 10 g uzat (en çok 40)': ('2h', 'cikis', 'C3'), 'C4 C1 + C2': ('2h', 'cikis', 'C4'),
              'C5 EMA10 altında çık (en çok 20) [kendi]': ('2h', 'cikis', 'C5'),
              'C6 yatayda erken çık (20. gün)': ('2a', 'cikis', 'C6'), 'C7 trendde 20 g uzat (en çok 120)': ('2a', 'cikis', 'C7'),
              'C8 C6 + C7 [kendi]': ('2a', 'cikis', 'C8')})
    return o


YD.aday_tanim = aday_tanim

if __name__ == '__main__':
    t0 = time.time(); D0 = veri(); spy = D0['SPY']; gunler = spy.index; YD.G0['gunler'] = gunler; faz0 = set(gunler[0::3])
    hv = pd.read_csv(os.path.join(HERE, 'hedge_veri.csv.gz'), parse_dates=['Date']).set_index('Date')
    YD.G0['irx'] = hv['^IRX'].dropna().reindex(gunler).ffill().shift(1).to_dict()
    sp_ = spy.Close; dur = pd.Series(np.where(sp_ > sp_.rolling(200).mean(), 'normal', np.where(sp_ > sp_.rolling(50).mean(), 'acik', 'kapali')), index=gunler)
    v20 = sp_.pct_change().rolling(20).std(); yv = (v20 > v20.rolling(252).mean()).shift(1).fillna(False); YD.G0['yv'] = yv.to_numpy()
    tpi = pd.Series(np.arange(len(gunler)), index=gunler)
    DU = pd.read_csv(os.path.join(HERE, 'sp500_fiyat_durum.csv.gz'), parse_dates=['bas', 'bit'])
    Tp = sorted(DU[DU.fiyatli].t.unique()); D2 = SY.indir(Tp); Tp = [t for t in Tp if t in D2]; T0 = [t for t in D0 if t != 'SPY']
    print('Yahoo', len(Tp), 'sn', round(time.time() - t0), flush=True)
    out = dict(tarih=str(pd.Timestamp.today().date()), aciklama=__doc__.split('\n')[0], pencere=YD.PEN, plasebo=YD.NPL, evren={}, sonuc={})
    with cf.ProcessPoolExecutor() as ex:
        H2 = pd.DataFrame([k for L_ in ex.map(SY.kurulumlar, [(t, D2[t], spy, faz0) for t in Tp], chunksize=2) for k in L_])
    H2['gun'] = pd.to_datetime(H2.gun); H2['dur'] = H2.gun.map(dur); H2['tp'] = H2.gun.map(tpi); H2['hk'] = H2.hk.fillna(0.0)
    H2 = H2[uye_maskesi(H2, DU)].reset_index(drop=True)
    CH = pd.read_csv(os.path.join(HERE, 'canli_havuz.csv.gz'), parse_dates=['gun']); CH = CH[CH.t.isin(D0.keys()) & (CH.gun >= SY.BAS)].reset_index(drop=True)
    print('kurulum U0', len(CH), 'U2', len(H2), 'sn', round(time.time() - t0), flush=True)
    for u, H, D, T in (('U0', CH, D0, T0), ('U2', H2, D2, Tp)):
        H = H.copy(); gs = H.groupby('t').gun.apply(set).to_dict()
        with cf.ProcessPoolExecutor() as ex: F = pd.concat([f for f in ex.map(tutar, [(t, D[t], gs[t]) for t in gs], chunksize=4) if len(f)], ignore_index=True)
        H = H.merge(F, on=['t', 'gun'], how='left'); n0 = len(H)
        H = H[H.tutar20 >= 10e6].reset_index(drop=True)              # 22 Ara canlı kural: likidite alt sınırı
        H['rid'] = np.arange(len(H)); H['yv'] = H.gun.map(yv).fillna(False).astype(bool)
        H['doran'] = H.tutar20 / H.tutar120; H['dartis'] = (H.doran >= 1.5).fillna(False)
        with cf.ProcessPoolExecutor() as ex:
            oc = [r for L_ in ex.map(PM.olay, [(t, D[t], g_.to_dict('records'), K2.CKS) for t, g_ in H.groupby('t')], chunksize=2) for r in L_]
            o2 = [r for L_ in ex.map(olay2, [(t, D[t], g_.to_dict('records')) for t, g_ in H.groupby('t')], chunksize=2) for r in L_]
        OLc = pd.DataFrame(oc); OLc = OLc[OLc.neden.isna()].drop(columns=['neden']) if 'neden' in OLc else OLc
        OK = pd.concat([OLc, pd.DataFrame(o2)], ignore_index=True).merge(H[['rid', 'stop']], on='rid')
        for c in ('h1_t', 'h1_f'): OK[c] = OK[c].astype(object).where(OK[c].notna(), None)
        YD.U[u] = dict(H=H, E={}, OK=OK, kapan={t: D[t].Close.to_dict() for t in T})
        out['evren'][u] = dict(kurulum_once=n0, kurulum_likidite_sonrasi=int(len(H)), dartis=int(H.dartis.sum()))
        print(u, out['evren'][u], 'sn', round(time.time() - t0), flush=True)
    AD = aday_tanim(); is_ = []
    for u in YD.U:
        is_.append((u, 'taban', -1))
        for ad, (L_, tur, p) in AD.items():
            is_.append((u, ad, -1))
            if tur != 'cikis': is_ += [(u, ad, r) for r in range(YD.NPL)]
    print('portföy koşusu', len(is_), flush=True)
    with cf.ProcessPoolExecutor(mp_context=mp.get_context('fork')) as ex: R = list(ex.map(YD.kos, is_, chunksize=1))
    by = {(u, ad, rep): o for u, ad, rep, o in R}
    for u in YD.U:
        b = by[(u, 'taban', -1)]; out['sonuc'][u] = {}
        for L_ in ('2h', '2a'):
            out['sonuc'][u][f'{L_} · taban'] = {k: dict(zip(('cagr', 'dd'), PM.ist(b[L_]['cv'], a, z)), islem=sum(a <= str(x[1].date()) <= z for x in b[L_]['islem'])) for k, (a, z) in YD.PEN.items()} if 'cv' in b[L_] else b[L_]
            print(u, L_, 'taban', out['sonuc'][u][f'{L_} · taban'], flush=True)
        for ad, (L_, tur, p) in AD.items():
            r = by[(u, ad, -1)][L_]; pl = [by[(u, ad, k)][L_] for k in range(YD.NPL) if (u, ad, k) in by]
            o = YD.olc(r, b[L_], pl) if 'cv' in b[L_] else dict(hata='taban hesaplanamadı'); out['sonuc'][u][f'{L_} · {ad}'] = o
            if 'ANA_2010_2026' in o:
                A_, Y_, E_ = o['ANA_2010_2026'], o['YAKIN_2017_2026'], o['ESKI_1996_2009']
                print(u, L_, ad, '| ANA', A_['cagr'], A_['dd'], 'taban', A_['taban'], 't', A_['t'], 'pl', A_['plasebo']['min'], A_['plasebo']['max'], 'iyi', A_['plasebo']['adaydan_iyi'],
                      '| YAKIN', Y_['cagr'], Y_['taban'][0], 't', Y_['t'], '| ESKI', E_['cagr'], E_['taban'][0], '| işlem', A_['islem'], A_['degisen_islem'], '|', o['karar'], flush=True)
            else: print(u, L_, ad, o, flush=True)
    RU.yaz_json(out, os.path.join(HERE, 'sonuc_yakin2.json')); print('süre sn', round(time.time() - t0), flush=True)
