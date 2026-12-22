"""Motor-ABD sınaması 45, 1. koşu (Genel Müdür 22 Ara, "Sınama düzenini bağımsız denetle" kolunun 4 bulgusu sonrası): sınama havuzunu CANLI kuralla eşle.
Yalnız rapor; kurala hiçbir şey bağlanmaz, yayın yok.

Canlıda olup sınama tabanında olmayan iki süzgeç (kod: main engine/run_an.py ve engine/app_build.py):
  1) run_an.py: tarama listesindeki (wl_list.SCAN) hisse, ana izleme listesinde (WL) ve KEYPF'te değilse analiz günü kapanış ≥ 5 $ ve son 20 günün
     ortalama işlem tutarı (kapanış × hacim) ≥ 20 milyon $ olmalı (ayrıca ≥ 200 mum; havuz zaten 260. mumdan başlıyor). WL ve KEYPF muaf.
  2) app_build.py: formasyon kurulumu (canlı:formasyon) yalnız 2 haftalık listeye girer; 2 aylık liste yalnız kurulum_sec (hacimli kırılım / tepe kırılımı) alır.
Fiyat şartı GERÇEK fiyatla: sabit fiyat kopyası (gunluk_1989.pkl) bölünme ve temettüye göre düzeltilmiş; eski tarihlerde bölünmüş hisse 5 $ altında görünür
(NVDA 2010'da düzeltilmiş ~0,4 $, gerçek ~18 $). Yahoo'dan auto_adjust=False + actions=True indirilir: 'Close' yalnız bölünmeye göre düzeltilmiş,
'Stock Splits' bölünme oranları. Gerçek fiyat(d) = Close(d) × (d'den SONRAKİ bölünme oranlarının çarpımı). İşlem tutarı = Close × Volume (ikisi de aynı
bölünme katsayısıyla düzeltildiği için katsayı sadeleşir = o günkü gerçek dolar tutarı). Kontrol örnekleri sonuca yazılır.
Üç tarama başlangıç günü (faz 0/1/2: SPY işlem günlerinin 0., 1., 2. gününden 3 günde bir; canli_havuz, _f1, _f2) ayrı ayrı.
Portföy ve pencereler Sınama 43 ile aynı (portfoy_mtm, açılış girişi, %0,2 maliyet, boşta bono; ANA 2010-2026, YAKIN 2017-2026, ESKİ 1996-2009, TÜM 1996-2026).
Ayrıştırma: eski taban → + likidite/fiyat süzgeci → (2 aylık) + formasyon yok → canlı (ikisi birden).
Nokta 4 (hacim sırası rastgeleden iyi mi): canlı tabanda sıra anahtarı rastgele, 20 tekrar; aylık getiri farkı Newey-West t (gecikme 3), ANA penceresi.
Çıktılar: sonuc_canli_esle.json, esle_bayrak.csv.gz (havuz satırı başına gerçek fiyat ve işlem tutarı; 2. koşu bunu kullanır), bolunme.csv.gz."""
import os, sys, time, json, concurrent.futures as cf, multiprocessing as mp, warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(HERE); sys.path.insert(0, ENG); sys.path.insert(0, HERE)
import portfoy_mtm as PM
import rsi_uyum_sinama as RU
from tarihsel_sinama import veri
from wl_list import WL, SCAN, KEYPF

BAS = pd.Timestamp('1996-01-02')
FAZ = {0: 'canli_havuz.csv.gz', 1: 'canli_havuz_f1.csv.gz', 2: 'canli_havuz_f2.csv.gz'}
MUAF = set(WL) | set(KEYPF)
TARAMA = set(SCAN) - MUAF
MIN_FIYAT, MIN_TUTAR = 5.0, 2e7
PEN = {'ANA_2010_2026': ('2010-01-01', '2026-12-31'), 'YAKIN_2017_2026': ('2017-01-01', '2026-12-31'), 'ESKI_1996_2009': ('1996-01-01', '2009-12-31'),
       'TUM_1996_2026': ('1996-01-01', '2026-12-31')}
CKS = {'10_1.0_1_1': (10, 1.0, True, True), '60_1.5_0_1': (60, 1.5, False, True)}
LKEY = {'2h': '10_1.0_1_1', '2a': '60_1.5_0_1'}
SUT = ['t', 'gun', 'kaynak', 'hk', 'dur', 'tp', 'rid']
KONTROL = [('NVDA', '2010-01-04'), ('AAPL', '2010-01-04'), ('AMZN', '2010-01-04'), ('GOOGL', '2010-01-04'), ('TSLA', '2012-01-03'), ('NVDA', '2024-06-03'), ('AAPL', '2020-08-28')]
NRAST = 20
G = {}


def gercek(T, bas='1992-01-01'):
    """t -> DataFrame(rp=gerçek kapanış, dv20=20 g ort. gerçek işlem tutarı); bölünme listesi."""
    import yfinance as yf
    R, B = {}, []
    for i in range(0, len(T), 40):
        grp = T[i:i + 40]; x = None
        for den in range(3):
            try:
                x = yf.download(grp, start=bas, interval='1d', auto_adjust=False, actions=True, group_by='ticker', progress=False, threads=True); break
            except Exception as e:
                print('indirme hatası', type(e).__name__, flush=True); time.sleep(5 * (den + 1))
        if x is None: continue
        for t in grp:
            try: d = x[t].dropna(subset=['Close'])
            except KeyError: continue
            if len(d) == 0: continue
            sp = d['Stock Splits'].fillna(0.0).replace(0.0, 1.0) if 'Stock Splits' in d else pd.Series(1.0, index=d.index)
            f = sp[::-1].cumprod()[::-1].shift(-1).fillna(1.0)          # d'den sonraki bölünmelerin çarpımı (bölünme günü fiyatı zaten yeni)
            R[t] = pd.DataFrame({'rp': d.Close * f, 'dv20': (d.Close * d.Volume).rolling(20).mean()})
            B += [dict(t=t, gun=str(g.date()), oran=float(v)) for g, v in sp[sp != 1.0].items()]
    return R, B


def bayrak(H, R, muaf):
    """Havuz satırlarına gerçek fiyat, işlem tutarı ve canlı süzgeç sonucu."""
    rp = np.full(len(H), np.nan); dv = np.full(len(H), np.nan)
    for t, ix in H.groupby('t').indices.items():
        if t not in R: continue
        r = R[t].reindex(H.gun.values[ix]); rp[ix] = r.rp.to_numpy(); dv[ix] = r.dv20.to_numpy()
    H = H.assign(rp=rp, dv20r=dv)
    tarama = ~H.t.isin(muaf)
    H['veri_yok'] = tarama & (np.isnan(rp) | np.isnan(dv))
    H['fiyat_ok'] = ~tarama | H.veri_yok | (H.rp >= MIN_FIYAT)
    H['tutar_ok'] = ~tarama | H.veri_yok | (H.dv20r >= MIN_TUTAR)
    H['lik_ok'] = H.fiyat_ok & H.tutar_ok
    H['form'] = H.kaynak.eq('canlı:formasyon')
    return H


def calis(a):
    faz, L_, var, rep = a; g = G[faz]; H = g['H']
    Y = H
    if var in ('likidite', 'canli'): Y = Y[Y.lik_ok]
    if L_ == '2a' and var in ('formasyonsuz', 'canli'): Y = Y[~Y.form]
    Y = Y[SUT]; key = 'hk'
    if rep >= 0: Y = Y.assign(k2=np.random.default_rng(1000 * rep + 11 + faz).random(len(Y))); key = 'k2'
    S = PM.sec_hafta(Y, N=3, key=key) if L_ == '2h' else PM.sec_ay(Y, key=key, N=1)
    T_ = S.merge(g['OK'][g['OK'].sec == LKEY[L_]].drop(columns=['sec']), on='rid'); T_['sira'] = T_.groupby('gun').cumcount()
    rf = (lambda k: 0.01) if L_ == '2h' else (lambda k: 0.02 if k['dur'] == 'normal' else 0.01)
    try:
        cv, df_, atl = PM.portfoy(T_, rf, g['kapan'], 0.002, True, G['irx'], G['gunler'])
        isl = [(p['t'], pd.Timestamp(p['giris_t']), p.get('kaynak')) for p in df_]
        return a, dict(cv=cv, islem=[(t, gt) for t, gt, _ in isl], form_pay=None, atl=int(atl))
    except Exception as ex:
        return a, dict(hata=f'{type(ex).__name__}: {ex}')


def ozet(r, form_rid=None):
    if 'hata' in r: return r
    o = {}
    for k, (a, z) in PEN.items():
        c, d = PM.ist(r['cv'], a, z); o[k] = dict(cagr=c, dd=d, islem=sum(a <= str(x[1].date()) <= z for x in r['islem']))
    return o


def fark_t(r, b, a, z):
    m = pd.concat([PM.aylik(r['cv'][(r['cv'].index >= a) & (r['cv'].index <= z)]), PM.aylik(b['cv'][(b['cv'].index >= a) & (b['cv'].index <= z)])], axis=1, sort=True).dropna()
    return PM.nwt(m.iloc[:, 0] - m.iloc[:, 1])


if __name__ == '__main__':
    t0 = time.time(); D0 = veri(); spy = D0['SPY']; gunler = spy.index; G['gunler'] = gunler
    hv = pd.read_csv(os.path.join(HERE, 'hedge_veri.csv.gz'), parse_dates=['Date']).set_index('Date')
    G['irx'] = hv['^IRX'].dropna().reindex(gunler).ffill().shift(1).to_dict()
    out = dict(tarih=str(pd.Timestamp.today().date()), aciklama=__doc__.split('\n')[0], pencere=PEN, suzgec=dict(min_fiyat=MIN_FIYAT, min_tutar=MIN_TUTAR,
               muaf='wl_list.WL + KEYPF', tarama_hisse=len(TARAMA)), kontrol={}, havuz={}, sonuc={}, rastgele={})
    T = sorted(t for t in D0 if t != 'SPY')
    R, B = gercek(T); print('gerçek fiyat', len(R), '/', len(T), 'bölünme', len(B), 'sn', round(time.time() - t0), flush=True)
    pd.DataFrame(B).to_csv(os.path.join(HERE, 'bolunme.csv.gz'), index=False)
    for t, g_ in KONTROL:
        if t in R and t in D0:
            gg = pd.Timestamp(g_); rp = R[t].rp.asof(gg); ad = float(D0[t].Close.asof(gg))
            out['kontrol'][f'{t} {g_}'] = dict(gercek=round(float(rp), 2), duzeltilmis_kopya=round(ad, 4), bolunmeler=[b for b in B if b['t'] == t])
    print('kontrol', json.dumps(out['kontrol'], ensure_ascii=False), flush=True)
    out['kontrol']['indirilemeyen'] = sorted(set(T) - set(R))
    BY = []
    for faz, fn in FAZ.items():
        H = pd.read_csv(os.path.join(HERE, fn), parse_dates=['gun']); H = H[H.t.isin(D0.keys()) & (H.gun >= BAS)].reset_index(drop=True); H['rid'] = np.arange(len(H))
        H['hk'] = H.hk.fillna(0.0); H = bayrak(H, R, MUAF)
        with cf.ProcessPoolExecutor() as ex:
            oc = [r for L_ in ex.map(PM.olay, [(t, D0[t], g_.to_dict('records'), CKS) for t, g_ in H.groupby('t')], chunksize=2) for r in L_]
        OK = pd.DataFrame(oc); OK = OK[OK.neden.isna()].drop(columns=['neden']) if 'neden' in OK else OK
        OK = OK.merge(H[['rid', 'stop']], on='rid')
        for c in ('h1_t', 'h1_f'): OK[c] = OK[c].astype(object).where(OK[c].notna(), None)
        G[faz] = dict(H=H, OK=OK, kapan={t: D0[t].Close.to_dict() for t in T})
        tr = ~H.t.isin(MUAF)
        hv_ = {}
        for k, (a, z) in PEN.items():
            m = (H.gun >= a) & (H.gun <= z)
            hv_[k] = dict(kurulum=int(m.sum()), tarama_kurulum=int((m & tr).sum()), fiyat_eler=int((m & ~H.fiyat_ok).sum()), tutar_eler=int((m & ~H.tutar_ok).sum()),
                          likidite_eler=int((m & ~H.lik_ok).sum()), veri_yok=int((m & H.veri_yok).sum()), formasyon=int((m & H.form).sum()),
                          formasyon_pay=round(float(H[m].form.mean()), 3))
        out['havuz'][f'faz{faz}'] = hv_; print('faz', faz, json.dumps(hv_['ANA_2010_2026'], ensure_ascii=False), 'sn', round(time.time() - t0), flush=True)
        BY.append(H[['t', 'gun', 'kaynak', 'rp', 'dv20r', 'fiyat_ok', 'tutar_ok', 'veri_yok']].assign(faz=faz))
    pd.concat(BY, ignore_index=True).to_csv(os.path.join(HERE, 'esle_bayrak.csv.gz'), index=False)
    is_ = [(f, '2h', v, -1) for f in FAZ for v in ('eski', 'likidite')] + [(f, '2a', v, -1) for f in FAZ for v in ('eski', 'likidite', 'formasyonsuz', 'canli')]
    is_ += [(f, L_, 'canli', r) for f in FAZ for L_ in ('2h', '2a') for r in range(NRAST)]
    print('portföy koşusu', len(is_), flush=True)
    with cf.ProcessPoolExecutor(mp_context=mp.get_context('fork')) as ex: RR = dict(ex.map(calis, is_, chunksize=1))
    for f in FAZ:
        for L_ in ('2h', '2a'):
            cvar = 'likidite' if L_ == '2h' else 'canli'
            for v in (('eski', 'likidite') if L_ == '2h' else ('eski', 'likidite', 'formasyonsuz', 'canli')):
                r = RR[(f, L_, v, -1)]; o = ozet(r)
                if 'hata' not in r and v != 'eski': o['ANA_2010_2026']['t_eskiye_gore'] = fark_t(r, RR[(f, L_, 'eski', -1)], *PEN['ANA_2010_2026'])
                out['sonuc'][f'faz{f} · {L_} · {"canli" if v == cvar else v}' + (' (=likidite)' if L_ == '2h' and v == 'likidite' else '')] = o
                print('faz', f, L_, v, {k: (x['cagr'], x['dd'], x['islem']) for k, x in o.items()} if 'hata' not in o else o, flush=True)
            b = RR[(f, L_, cvar, -1)]; rs = [RR[(f, L_, 'canli', r)] for r in range(NRAST)]; rs = [x for x in rs if 'cv' in x]
            if 'cv' in b and rs:
                a, z = PEN['ANA_2010_2026']; cb = PM.ist(b['cv'], a, z)[0]; cr = [PM.ist(x['cv'], a, z)[0] for x in rs]
                tt = [fark_t(b, x, a, z) for x in rs]
                out['rastgele'][f'faz{f} · {L_}'] = dict(canli=cb, rastgele_medyan=float(np.median(cr)), rastgele_min=min(cr), rastgele_max=max(cr),
                                                       canliden_iyi=int(sum(c >= cb for c in cr)), t_medyan=float(np.median([x for x in tt if x is not None])), n=len(rs))
                print('rastgele', f, L_, json.dumps(out['rastgele'][f'faz{f} · {L_}'], ensure_ascii=False), flush=True)
    RU.yaz_json(out, os.path.join(HERE, 'sonuc_canli_esle.json')); print('süre sn', round(time.time() - t0), flush=True)
