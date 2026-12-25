"""Motor-ABD sınaması 45, 2. koşu: Sınama 40-44 adaylarını CANLIYLA EŞLENMİŞ tabanla ve üç tarama başlangıç gününde yeniden koş. Yalnız rapor, yayın yok.

Taban (canli_esle.py ile aynı süzgeçler): run_an.py fiyat ≥ 5 $ (gerçek, bölünmeye göre geri kurulmuş fiyat) ve 20 g ort. işlem tutarı ≥ 20 milyon $ tarama
hisselerinde (WL ve KEYPF muaf; U2'de S&P hissesi WL/KEYPF'te değilse tarama sayılır); 2 aylık listede formasyon kurulumu yok (app_build.py yalnız 2 haftalığa ekler).
Süzgeç ek havuzlarına (A1 VIX>30, A2 geri alma) da uygulanır. Üç başlangıç günü (faz 0/1/2) ayrı; U0 = canli_havuz / _f1 / _f2, U2 = o günkü S&P üyeleri (sp500_yarim.kurulumlar, faz günleriyle).
Adaylar, plasebo (10), pencereler (ANA 2010-2026, YAKIN 2017-2026, ESKİ 1996-2009), NW t ve önerilen ölçüt Sınama 43/44 kodundan değiştirilmeden (yakin_donem.kos/olc,
yakin2.olay2/tutar). Çıkarılan: L1-L4 (likidite eşikleri; taban artık 20 milyon $ süzgeçli, 10/25 milyon $ aday anlamını yitirdi). 44'ün tabanındaki 10 milyon $ alt sınırı
yerine canlı 20 milyon $ + 5 $ süzgeci kullanılır. Aynı ölçüt canlıya da uygulanır: canli_esle.py'deki rastgele sıra karşılaştırması (rapor).
Bir adayın "geçti" sayılması için önerim: üç başlangıç gününün üçünde de ölçütü geçmek (raporda her gün ayrı yazılır).
Çıktı: sonuc_esle_aday_<evren>.json."""
import os, sys, time, json, concurrent.futures as cf, multiprocessing as mp, warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(HERE); sys.path.insert(0, ENG); sys.path.insert(0, HERE)
import portfoy_mtm as PM
import rsi_uyum_sinama as RU
import yakin_donem as YD
_AD43 = YD.aday_tanim; _SEC = YD.secim
import yakin2 as Y2                      # yan etki: YD.aday_tanim'ı değiştirir; aşağıda birleşik tanımla değiştirilir
import sp500_yarim as SY
import kacan2_sinama as K2
import canli_esle as CE
from sp500_vix import uye_maskesi
from tarihsel_sinama import veri


def aday_tanim():
    o = {k: v for k, v in _AD43().items() if not k.startswith('L')}
    o.update(Y2.aday_tanim()); return o


def secim(L_, Y, key='hk', N=None):
    if L_ == '2a': Y = Y[Y.kaynak != 'canlı:formasyon']            # canlı: 2 aylık listede formasyon yok
    return _SEC(L_, Y, key=key, N=N)


YD.aday_tanim = aday_tanim; YD.secim = secim
FAZLAR = (0, 1, 2)


def lik_maske(X, R):
    """X: t, gun sütunlu tablo → canlı fiyat/tutar süzgecinden geçiyor mu (bayrak tanımı canli_esle.bayrak)."""
    B = CE.bayrak(X[['t', 'gun']].assign(kaynak='').reset_index(drop=True), R, CE.MUAF)
    return B.lik_ok.to_numpy(), B


def hazirla(u, faz, H, D, T, spy, vix, gunler, dur, tpi, yv, sp126, R, UY, DU):
    """Bir evren + başlangıç günü için YD.U girdisi (yakin_donem.__main__ ile aynı adımlar, canlı süzgeçle)."""
    fz = set(gunler[faz::3]); H = H.copy()
    m, B = lik_maske(H, R); ev = dict(kurulum_once=int(len(H)), fiyat_eler=int((~B.fiyat_ok).sum()), tutar_eler=int((~B.tutar_ok).sum()), veri_yok=int(B.veri_yok.sum()))
    H = H[m].reset_index(drop=True); H['rid'] = np.arange(len(H)); H['yv'] = H.gun.map(yv).fillna(False).astype(bool)
    gs = H.groupby('t').gun.apply(set).to_dict()
    with cf.ProcessPoolExecutor() as ex:
        R_ = list(ex.map(YD.ozel, [(t, D[t], spy, gs.get(t, set())) for t in T], chunksize=2))
        P = pd.concat([p for p, _ in ex.map(K2.hisse, [(t, D[t], spy, vix, fz, pd.DataFrame()) for t in T], chunksize=2)], ignore_index=True)
        Ft = pd.concat([f for f in ex.map(Y2.tutar, [(t, D[t], gs[t]) for t in gs], chunksize=4) if len(f)], ignore_index=True)
    F = pd.concat([f for f, _ in R_ if len(f)], ignore_index=True); Zr = pd.concat([z for _, z in R_ if len(z)], ignore_index=True)
    H = H.merge(F, on=['t', 'gun'], how='left').merge(Ft, on=['t', 'gun'], how='left')
    P126 = pd.DataFrame({t: D[t].Close.pct_change(126) for t in T}).reindex(gunler)
    grp, GR, GM = YD.sektor(T, P126, UY if u == 'U2' else None)
    s1 = np.array([GR[grp[t]].get(g, np.nan) if grp.get(t) else np.nan for t, g in zip(H.t, H.gun)])
    H['s1_yari'] = s1 >= 0.5; H['s1_ucte'] = s1 >= 2 / 3; H['d52'] = H.z52 <= 0.5; H['dus20'] = H.son20 <= -0.10
    H['rs_ust'] = (H.r126 - H.gun.map(sp126)) > 0; H['atr_ust'] = H.atrp >= H.groupby('gun').atrp.transform('median')
    H['doran'] = H.tutar20 / H.tutar120; H['dartis'] = (H.doran >= 1.5).fillna(False)
    for c in ('rsi_poz', 'rsi_neg', 'vah', 'trend_karsi', 'rek20', 's1_yari', 's1_ucte', 'd52', 'dus20', 'rs_ust', 'atr_ust', 'dartis'): H[c] = H[c].fillna(False).astype(bool)
    P = P[P.gun >= SY.BAS].reset_index(drop=True); P['vix30'] = (P.vix > 30).fillna(False); P['hk'] = P.hkat.fillna(0.0); Zr = Zr.reset_index(drop=True)
    if u == 'U2': P = P[uye_maskesi(P, DU)].reset_index(drop=True); Zr = Zr[uye_maskesi(Zr, DU)].reset_index(drop=True)
    P = P[lik_maske(P, R)[0]].reset_index(drop=True); Zr = Zr[lik_maske(Zr, R)[0]].reset_index(drop=True)
    for E, kay, base in ((P, 'yeni:vix30', 10 ** 7), (Zr, 'yeni:rt', 2 * 10 ** 7)):
        E['rid'] = np.arange(len(E)) + base; E['dur'] = E.gun.map(dur); E['tp'] = E.gun.map(tpi); E['kaynak'] = kay
    Esec = {}
    for E, f in ((P, 'vix30'), (Zr, 'rt')):
        ids = [E[E[f]].rid.to_numpy()] + [YD.ek_plasebo(E, f, 1000 * r + 13).rid.to_numpy() for r in range(YD.NPL)]
        Esec[f] = E[E.rid.isin(np.concatenate(ids))].reset_index(drop=True)
    Pg = pd.concat([Esec['vix30'], Esec['rt']], ignore_index=True)
    with cf.ProcessPoolExecutor() as ex:
        oy = [r for L_ in ex.map(K2.kurulum, [(t, D[t], g_[['rid', 'gun', 'j']].to_dict('records')) for t, g_ in Pg.groupby('t')], chunksize=2) for r in L_]
        oc = [r for L_ in ex.map(PM.olay, [(t, D[t], g_.to_dict('records'), YD.CKS3) for t, g_ in H.groupby('t')], chunksize=2) for r in L_]
        o2 = [r for L_ in ex.map(Y2.olay2, [(t, D[t], g_.to_dict('records')) for t, g_ in H.groupby('t')], chunksize=2) for r in L_]
    OLc = pd.DataFrame(oc); OLc = OLc[OLc.neden.isna()].drop(columns=['neden']) if 'neden' in OLc else OLc
    OLc = pd.concat([OLc, pd.DataFrame(o2)], ignore_index=True).merge(H[['rid', 'stop']], on='rid')
    OLy = pd.DataFrame(oy).drop(columns=['entry', 't1', 't2'], errors='ignore')
    OK = pd.concat([OLc, OLy], ignore_index=True)
    for c in ('h1_t', 'h1_f'): OK[c] = OK[c].astype(object).where(OK[c].notna(), None)
    ev.update(kurulum=int(len(H)), formasyon_pay=round(float((H.kaynak == 'canlı:formasyon').mean()), 3), vix30=int(P.vix30.sum()), rt=int(Zr.rt.sum()),
              bayrak={c: int(H[c].sum()) for c in ('rsi_poz', 'rsi_neg', 'vah', 'trend_karsi', 'rek20', 's1_yari', 's1_ucte', 'd52', 'dus20', 'rs_ust', 'atr_ust', 'dartis')})
    return dict(H=H, E={'vix30': P, 'rt': Zr}, OK=OK, kapan={t: D[t].Close.to_dict() for t in T}), ev


def main(u, fazlar=FAZLAR):
    t0 = time.time(); D0 = veri(); spy = D0['SPY']; gunler = spy.index; YD.G0['gunler'] = gunler
    hv = pd.read_csv(os.path.join(HERE, 'hedge_veri.csv.gz'), parse_dates=['Date']).set_index('Date'); vix = hv['^VIX'].dropna()
    YD.G0['irx'] = hv['^IRX'].dropna().reindex(gunler).ffill().shift(1).to_dict()
    sp_ = spy.Close; dur = pd.Series(np.where(sp_ > sp_.rolling(200).mean(), 'normal', np.where(sp_ > sp_.rolling(50).mean(), 'acik', 'kapali')), index=gunler)
    v20 = sp_.pct_change().rolling(20).std(); yv = (v20 > v20.rolling(252).mean()).shift(1).fillna(False); YD.G0['yv'] = yv.to_numpy()
    tpi = pd.Series(np.arange(len(gunler)), index=gunler); sp126 = sp_.pct_change(126)
    DU = pd.read_csv(os.path.join(HERE, 'sp500_fiyat_durum.csv.gz'), parse_dates=['bas', 'bit']); UY = None
    if u == 'U0':
        D = D0; T = [t for t in D0 if t != 'SPY']
    else:
        Tp = sorted(DU[DU.fiyatli].t.unique()); D = SY.indir(Tp); T = [t for t in Tp if t in D]
        UY = pd.DataFrame(False, index=gunler, columns=T)
        for r in DU[DU.fiyatli & DU.t.isin(T)].itertuples(): UY.loc[(gunler >= r.bas) & ((gunler < r.bit) if r.bit == r.bit else True), r.t] = True
    YD.G0['sic'] = PM.sic_al(T)
    R, _ = CE.gercek(T); print(u, 'hisse', len(T), 'gerçek fiyat', len(R), 'sn', round(time.time() - t0), flush=True)
    out = dict(tarih=str(pd.Timestamp.today().date()), aciklama=__doc__.split('\n')[0], evren_adi=u, pencere=YD.PEN, plasebo=YD.NPL,
               gercek_fiyat_yok=sorted(set(T) - set(R)), evren={}, sonuc={}, ozet={})
    AD = aday_tanim()
    ek = '' if tuple(fazlar) == FAZLAR else '_f' + ''.join(map(str, fazlar))
    for faz in fazlar:
        if u == 'U0':
            H = pd.read_csv(os.path.join(HERE, CE.FAZ[faz]), parse_dates=['gun']); H = H[H.t.isin(D0.keys()) & (H.gun >= SY.BAS)].reset_index(drop=True)
        else:
            with cf.ProcessPoolExecutor() as ex:
                H = pd.DataFrame([k for L_ in ex.map(SY.kurulumlar, [(t, D[t], spy, set(gunler[faz::3])) for t in T], chunksize=2) for k in L_])
            H['gun'] = pd.to_datetime(H.gun); H['dur'] = H.gun.map(dur); H['tp'] = H.gun.map(tpi); H = H[uye_maskesi(H, DU)].reset_index(drop=True)
            H[['t', 'gun', 'kaynak', 'entry', 'stop', 't1', 't2', 'ref', 'hk', 'dur', 'tp']].to_csv(os.path.join(HERE, f'kurulum_u2_f{faz}.csv.gz'), index=False)   # hisse seçimi araştırması için (süzgeçsiz)
        H['hk'] = H.hk.fillna(0.0)
        YD.U.clear(); YD.U[u], ev = hazirla(u, faz, H, D, T, spy, vix, gunler, dur, tpi, yv, sp126, R, UY, DU)
        out['evren'][f'faz{faz}'] = ev; print(u, 'faz', faz, json.dumps(ev, ensure_ascii=False), 'sn', round(time.time() - t0), flush=True)
        is_ = [(u, 'taban', -1)]
        for ad, (L_, tur, p) in AD.items():
            is_.append((u, ad, -1))
            if tur not in ('cikis', 'n2', 'n5'): is_ += [(u, ad, r) for r in range(YD.NPL)]
        with cf.ProcessPoolExecutor(mp_context=mp.get_context('fork')) as ex: RR = list(ex.map(YD.kos, is_, chunksize=1))
        by = {(a, ad, rep): o for a, ad, rep, o in RR}; b = by[(u, 'taban', -1)]; so = {}
        for L_ in ('2h', '2a'):
            so[f'{L_} · taban'] = {k: dict(zip(('cagr', 'dd'), PM.ist(b[L_]['cv'], a, z)), islem=sum(a <= str(x[1].date()) <= z for x in b[L_]['islem'])) for k, (a, z) in YD.PEN.items()} if 'cv' in b[L_] else b[L_]
            print(u, faz, L_, 'taban', so[f'{L_} · taban'], flush=True)
        for ad, (L_, tur, p) in AD.items():
            r = by[(u, ad, -1)][L_]; pl = [by[(u, ad, k)][L_] for k in range(YD.NPL) if (u, ad, k) in by]
            try: o = YD.olc(r, b[L_], pl) if 'cv' in b[L_] else dict(hata='taban hesaplanamadı')
            except Exception as ex: o = dict(hata=f'{type(ex).__name__}: {ex}')
            so[f'{L_} · {ad}'] = o
            out['ozet'].setdefault(f'{L_} · {ad}', {})[f'faz{faz}'] = o.get('karar', 'hata')
            if 'karar_uc_sartla' in o: out['ozet'][f'{L_} · {ad}'][f'faz{faz}_uc_sartla'] = o['karar_uc_sartla']   # temel ve birleşik karar ayrı sütun
            if 'ANA_2010_2026' in o:
                A_, Y_, E_ = o['ANA_2010_2026'], o['YAKIN_2017_2026'], o['ESKI_1996_2009']
                print(u, faz, L_, ad, '| ANA', A_['cagr'], A_['dd'], 'taban', A_['taban'], 't', A_['t'], 'iyi', A_['plasebo']['adaydan_iyi'],
                      '| YAKIN', Y_['cagr'], Y_['taban'][0], '| ESKI', E_['cagr'], E_['taban'][0], '|', o['karar'], flush=True)
            else: print(u, faz, L_, ad, o, flush=True)
        out['sonuc'][f'faz{faz}'] = so
        RU.yaz_json(out, os.path.join(HERE, f'sonuc_esle_aday_{u}{ek}.json'))      # her başlangıç gününden sonra yaz (zaman aşımına karşı)
    for k, v in out['ozet'].items():
        v['uc_gunde_gecti'] = all(v.get(f'faz{f}') == 'geçti' for f in FAZLAR) if tuple(fazlar) == FAZLAR else None
        if any(f'faz{f}_uc_sartla' in v for f in fazlar): v['uc_gunde_gecti_uc_sartla'] = all(v.get(f'faz{f}_uc_sartla') == 'geçti' for f in FAZLAR) if tuple(fazlar) == FAZLAR else None
    RU.yaz_json(out, os.path.join(HERE, f'sonuc_esle_aday_{u}{ek}.json')); print('süre sn', round(time.time() - t0), flush=True)
