"""Motor-ABD sınaması 59 (issue #33, erdem 30 Ara "33'ü kontrol et haber et"): ChatGPT'nin daralan taban kuralı (dal deney/chatgpt-saglam-olusum,
53f26b9a, abd_liste.saglam_olusum) mevcut canlı kuralla AYNI düzende yan yana. Yalnız ölçüm, yayın yok.
Düzen (esle_aday tabanı ile aynı): evren U0 (canli_havuz hisseleri) ve U2 (o günkü S&P 500), üç tarama başlangıç günü (faz 0/1/2), canlı fiyat ≥5 $ ve
20 g işlem tutarı ≥20 milyon $ süzgeci (esle_aday.lik_maske), canlı oynaklık/beta kapısı (ts_aday_sinama.evren), 2 haftalık = her tarama günü sırada ilk 3,
%1 risk, 10 g; 2 aylık = 3 günde bir 1. hisse, hedefler 1,5 kat, 60 g, 1. hedefte satış yok, %2 risk (SPY<200&>50 %1), SPY<200&<50 AL yok; ertesi açılış
girişi; %0,2 maliyet; boştaki nakde bono faizi (portfoy_mtm.portfoy). 500 $ tek pozisyon hesabı (1,50 $ + 10 bp, s58_teknoloji.hesap500).
Seçenekler: mevcut (canlı havuz, hacim sırası) · yeni (#33: daralan taban, daralma sırası, hacim şartı yok) · yeni+hacim (#33 + kırılım günü hacmi
≥1,3× VMA) · mevcut+daralma (mevcut hacimli kurulumlardan yalnız son 5 gün aralığı önceki 15'ten dar olanlar) · yeni·hacim sırası (#33 kuralı,
daralma yerine hacim katı sırası; kendi adayım). Kural 23 üç şart: 2× maliyette (%0,4) ANA yıllık > 0 ve mevcuttan iyi, 45 günlük dönemlerin ≥%70'i
artı, aynı seçeneğin iki listesi arasında aylık getiri korelasyonu < 0,7. Çıktı: sonuc_s59_daralan_taban.json."""
import os, sys, json, time, concurrent.futures as cf, multiprocessing as mp, warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
PEN = {'ANA_2010_2026': ('2010-01-01', '2026-12-31'), 'YAKIN_2017_2026': ('2017-01-01', '2026-12-31'), 'ESKI_1996_2009': ('1996-01-01', '2009-12-31')}
LKEY = {'2h': '10_1.0_1_1', '2a': '60_1.5_0_1'}; CKS = {'10_1.0_1_1': (10, 1.0, True, True), '60_1.5_0_1': (60, 1.5, False, True)}
# Canlı seçimle (EA.secim) seçilen mevcut-havuz seçenekleri. Düzeltme 31 Ara (ChatGPT #33 yorum 8240430503): önceden ad.startswith('mevcut')
# yalnız 'mevcut'u yakalıyordu; A ve B yanlışlıkla PM.sec_hafta/sec_ay ile seçiliyordu.
MEVCUT_HAVUZ = ('mevcut', 'A mevcut·daralma sırası', 'B mevcut+daralma şartı')
SECENEK = ('mevcut', 'yeni', 'A mevcut·daralma sırası', 'B mevcut+daralma şartı', 'yeni+hacim', 'C yeni gevşek (<1,2)', 'K yeni·hacim sırası')
GEVSEK = 1.2   # C: son 5 gün aralığı önceki 15'in 1,2 katından küçük (ön kayıt, sonuç görülmeden)
G = {}


# --- ChatGPT kodunun birebir kopyası (deney/chatgpt-saglam-olusum 53f26b9a, engine/abd_liste.py), yalnız doğrulama için ---
def saglam_olusum(dd):
    """Tamamlanmış günlük mumlar. Bugünkü hacim seçime ve sıraya girmez."""
    import math
    if len(dd)<21 or not dd.index.is_monotonic_increasing or not dd.index.is_unique:
        return []
    bars=dd.iloc[-21:]
    prices=bars[['Low','High','Close']]
    if not all(math.isfinite(x) and x>0 for x in prices.to_numpy().flat):
        return []
    if (bars.Low>bars.Close).any() or (bars.High<bars.Close).any():
        return []
    base=bars.iloc[:-1]
    if not all(math.isfinite(x) and x>0 for x in base.Volume):
        return []
    entry=float(bars.Close.iloc[-1])
    level=float(base.High.max())
    if entry<5 or entry<=level or (base.Volume*base.Close).mean()<20_000_000:
        return []
    spread=(base.High-base.Low)/base.Close
    old,new=spread.iloc[:-5].mean(),spread.iloc[-5:].mean()
    floor=float(base.Low.iloc[-5:].min())
    if not 0<new<old or floor<=base.Low.iloc[:-5].min():
        return []
    atr=float(bars.ATR.iloc[-1])
    if not math.isfinite(atr) or atr<=0:
        return []
    risk=max(atr,entry-floor+0.1*atr)
    if risk>3.5*atr or risk>=entry:
        return []
    quality=float(100*(1-new/old))
    return [dict(side='LONG',type='Formasyon kırılımı',entry=entry,stop=entry-risk,
                 t1=entry+risk,t2=entry+2*risk,rr=2.,score=50.,olusum_puan=quality,
                 why=f'Daralan taban · aralık %{quality:.1f} daraldı · yükselen dip bölgesi · 20 günlük direnç üstü kapanış',
                 pending=False,atr=atr,label='günlük',
                 formasyon=dict(ad='Daralan taban',durum='kırılım',
                                gun=bars.index[-1].strftime('%Y-%m-%d'),seviye=level))]


def yeni_kurulumlar(args):
    """Bir hisse, faz günleri: #33 kuralı (vektörel) + canlı oynaklık/beta kapısı. İlk 25 adayda birebir kopya fonksiyonla eşitlik denetlenir."""
    import trade_engine as TE
    t, d, spy, gunler_f = args; out = []; uyusmaz = 0
    try:
        dd = TE.ind(d[['Open', 'High', 'Low', 'Close', 'Volume']].dropna())
        if len(dd) < 300: return out, 0
        H, L, C, V, A = (dd[c].to_numpy(float) for c in ('High', 'Low', 'Close', 'Volume', 'ATR'))
        sp = (dd.High - dd.Low) / dd.Close
        lvl = dd.High.shift(1).rolling(20).max(); tut = (dd.Volume * dd.Close).shift(1).rolling(20).mean()
        eski = sp.shift(6).rolling(15).mean(); yeni_ = sp.shift(1).rolling(5).mean()
        taban = dd.Low.shift(1).rolling(5).min(); eski_dip = dd.Low.shift(6).rolling(15).min()
        x = pd.concat([dd.Close.pct_change(), spy.Close.pct_change()], axis=1).dropna(); x.columns = ['h', 'm']
        bt = (x.h.rolling(252, min_periods=120).cov(x.m) / x.m.rolling(252, min_periods=120).var()).reindex(dd.index)
        atrp = dd.ATR / dd.Close * 100
        m = ((dd.Close >= 5) & (dd.Close > lvl) & (tut >= 20_000_000) & (yeni_ > 0) & (yeni_ < GEVSEK * eski) & (taban > eski_dip) & (dd.ATR > 0)
             & dd.index.isin(list(gunler_f)) & (atrp >= 2) & ((bt >= 1) | (atrp >= 3.5)))
        kont = 0
        for j in np.flatnonzero(m.to_numpy()):
            if j < 21: continue
            e = C[j]; a = A[j]; risk = max(a, e - taban.iloc[j] + 0.1 * a)
            if risk > 3.5 * a or risk >= e: continue
            q = float(100 * (1 - yeni_.iloc[j] / eski.iloc[j]))
            siki = bool(yeni_.iloc[j] < eski.iloc[j])
            if siki and kont < 25:
                kont += 1; r = saglam_olusum(dd.iloc[j - 20:j + 1])
                if not r or abs(r[0]['stop'] - (e - risk)) > 1e-6 or abs(r[0]['olusum_puan'] - q) > 1e-6: uyusmaz += 1
            out.append(dict(t=t, gun=dd.index[j], kaynak='yeni:daralan', entry=e, stop=e - risk, t1=e + risk, t2=e + 2 * risk, ref=e,
                            hk=q, siki=siki, hkat=float(V[j] / dd.VMA.iloc[j]) if dd.VMA.iloc[j] > 0 else 0.0))
    except Exception as ex:
        print('hata', t, type(ex).__name__, ex, flush=True)
    return out, uyusmaz


def daralma_bayragi(args):
    """mevcut havuz satırları için: son 5 günün ort. (yüksek−düşük)/kapanış < önceki 15'in (sinyal günü hariç, Sınama 58 S1 ile aynı)."""
    t, d, gunler_ = args
    sp = ((d.High - d.Low) / d.Close)
    yn, es = sp.shift(1).rolling(5).mean(), sp.shift(6).rolling(15).mean(); q = 100 * (1 - yn / es)
    return t, {g: (bool(yn.get(g, np.nan) < es.get(g, np.nan)), float(q.get(g, np.nan))) for g in gunler_}


def pf(args):
    import portfoy_mtm as PM
    anahtar, T_, L_, mal = args
    try:
        cv, df_, atl = PM.portfoy(T_, G['rf'][L_], G['kapan'], mal, True, G['irx'], G['gunler'])
        return anahtar, dict(cv=cv, n=len(df_), yil=pd.Series([pd.Timestamp(p['giris_t']).year for p in df_]).value_counts().sort_index().to_dict(),
                             ilk=[(p['t'], str(pd.Timestamp(p['giris_t']).date())) for p in df_])
    except Exception as ex:
        return anahtar, dict(hata=f'{type(ex).__name__}: {ex}')


def risk_2h(k): return 0.01
def risk_2a(k): return 0.02 if k['dur'] == 'normal' else 0.01


def main():
    import portfoy_mtm as PM, esle_aday as EA, canli_esle as CE, sp500_yarim as SY, s58_teknoloji as S58
    from sp500_vix import uye_maskesi
    from tarihsel_sinama import veri
    t0 = time.time(); D0 = veri(); spy = D0['SPY']; gunler = spy.index
    hv = pd.read_csv(os.path.join(HERE, 'hedge_veri.csv.gz'), parse_dates=['Date']).set_index('Date')
    irx = hv['^IRX'].dropna().reindex(gunler).ffill().shift(1).to_dict()
    sp_ = spy.Close; dur = pd.Series(np.where(sp_ > sp_.rolling(200).mean(), 'normal', np.where(sp_ > sp_.rolling(50).mean(), 'acik', 'kapali')), index=gunler)
    tpi = pd.Series(np.arange(len(gunler)), index=gunler)
    DU = pd.read_csv(os.path.join(HERE, 'sp500_fiyat_durum.csv.gz'), parse_dates=['bas', 'bit'])
    T2 = sorted(DU[DU.fiyatli].t.unique()); D2 = SY.indir([t for t in T2 if t not in D0]); D = {**D2, **D0}
    T0 = [t for t in D0 if t != 'SPY']; T2 = [t for t in T2 if t in D]
    R, _ = CE.gercek(sorted(set(T0) | set(T2)))
    print('veri', len(T0), len(T2), 'sn', round(time.time() - t0), flush=True)
    G.update(kapan={t: D[t].Close.to_dict() for t in set(T0) | set(T2)}, irx=irx, gunler=gunler, rf={'2h': risk_2h, '2a': risk_2a})
    out = dict(tarih=str(pd.Timestamp.today().date()), aciklama=__doc__.split('\n')[0], kaynak_commit='53f26b9a', sonuc={}, ozet={}, sayim={})
    for u, T in (('U0', T0), ('U2', T2)):
        for faz in (0, 1, 2):
            gf = set(gunler[faz::3]); gf = {g for g in gf if g >= SY.BAS}
            if u == 'U0':
                M = pd.read_csv(os.path.join(HERE, CE.FAZ[faz]), parse_dates=['gun']); M = M[M.t.isin(D0.keys()) & (M.gun >= SY.BAS)]
            else:
                M = pd.read_csv(os.path.join(HERE, f'kurulum_u2_f{faz}.csv.gz'), parse_dates=['gun']); M = M[M.t.isin(D.keys())]
            M = M[['t', 'gun', 'kaynak', 'entry', 'stop', 't1', 't2', 'ref', 'hk']].copy(); M['hk'] = M.hk.fillna(0.0)
            with cf.ProcessPoolExecutor() as ex:
                YR = list(ex.map(yeni_kurulumlar, [(t, D[t], spy, gf) for t in T], chunksize=4))
                DB = dict(ex.map(daralma_bayragi, [(t, D[t], set(g.gun)) for t, g in M.groupby('t')], chunksize=4))
            N = pd.DataFrame([r for o, _ in YR for r in o]); uyusmaz = sum(x for _, x in YR)
            if u == 'U2': N = N[uye_maskesi(N, DU)]
            dq = [DB.get(t, {}).get(g, (False, np.nan)) for t, g in zip(M.t, M.gun)]
            M['dar'] = [a for a, _ in dq]; M['dq'] = [b for _, b in dq]
            Ns = N[N.siki]
            P = {'mevcut': M, 'yeni': Ns, 'A mevcut·daralma sırası': M.assign(hk=M.dq.fillna(-1e9)), 'B mevcut+daralma şartı': M[M.dar],
                 'yeni+hacim': Ns[Ns.hkat >= 1.3], 'C yeni gevşek (<1,2)': N, 'K yeni·hacim sırası': Ns.assign(hk=Ns.hkat)}
            say = {}
            for ad in SECENEK:
                X = P[ad].reset_index(drop=True); lm, _ = EA.lik_maske(X, R); X = X[lm].reset_index(drop=True)
                X['dur'] = X.gun.map(dur); X['tp'] = X.gun.map(tpi); X['rid'] = np.arange(len(X)); P[ad] = X
                say[ad] = dict(kurulum=int(len(X)), kaynak=X.kaynak.value_counts().to_dict())
            out['sayim'][f'{u} faz{faz}'] = dict(say, kopya_uyusmaz=int(uyusmaz))
            print(u, faz, json.dumps(out['sayim'][f'{u} faz{faz}'], ensure_ascii=False), 'sn', round(time.time() - t0), flush=True)
            OK = {}
            with cf.ProcessPoolExecutor() as ex:
                for ad in SECENEK:
                    X = P[ad]
                    oc = [r for L_ in ex.map(PM.olay, [(t, D[t], g.to_dict('records'), CKS) for t, g in X.groupby('t')], chunksize=4) for r in L_]
                    O = pd.DataFrame(oc); O = O[O.neden.isna()].drop(columns=['neden']) if 'neden' in O else O
                    O = O.merge(X[['rid', 'stop']], on='rid')
                    for c in ('h1_t', 'h1_f'): O[c] = O[c].astype(object).where(O[c].notna(), None)
                    OK[ad] = O
            isler = []; SEC = {}
            for ad in SECENEK:
                X = P[ad]; Xs = X[['t', 'gun', 'kaynak', 'hk', 'dur', 'tp', 'rid']]
                for L_ in ('2h', '2a'):
                    S = EA.secim(L_, Xs) if ad in MEVCUT_HAVUZ else (PM.sec_hafta(Xs) if L_ == '2h' else PM.sec_ay(Xs))
                    T_ = S.merge(OK[ad][OK[ad].sec == LKEY[L_]].drop(columns=['sec']), on='rid'); T_['sira'] = T_.groupby('gun').cumcount()
                    SEC[(ad, L_)] = T_
                    for mal in (0.002, 0.004): isler.append(((ad, L_, mal), T_, L_, mal))
            with cf.ProcessPoolExecutor(mp_context=mp.get_context('fork')) as ex: RR = dict(ex.map(pf, isler, chunksize=1))
            a, z = PEN['ANA_2010_2026']
            def ana(cv): c = cv[(cv.index >= a) & (cv.index <= z)]; return c / c.iloc[0]
            so = {}
            for ad in SECENEK:
                for L_ in ('2h', '2a'):
                    r = RR[(ad, L_, 0.002)]; r2 = RR[(ad, L_, 0.004)]; b = RR[('mevcut', L_, 0.002)]; b2 = RR[('mevcut', L_, 0.004)]
                    if 'cv' not in r: so[f'{L_} · {ad}'] = r; continue
                    o = {k: dict(zip(('cagr', 'dd'), PM.ist(r['cv'], p, q))) for k, (p, q) in PEN.items()}
                    o['islem'] = r['n']; o['yillik_islem'] = r['yil']
                    if ad != 'mevcut':
                        d_ = (PM.aylik(ana(r['cv'])) - PM.aylik(ana(b['cv']))).dropna(); o['ANA_fark_nw_t'] = PM.nwt(d_.to_numpy())
                        bi = set(b['ilk']); o['mevcutla_ortak_islem'] = int(sum(1 for x in r['ilk'] if x in bi))
                    c2 = PM.ist(r2['cv'], a, z)[0]; cb2 = PM.ist(b2['cv'], a, z)[0]
                    s1 = dict(cagr_2x=c2, mevcut_2x=cb2, gecti=bool(c2 > 0 and (c2 > cb2 if ad != 'mevcut' else True)))
                    c = ana(r['cv']); ret = c.iloc[::45].pct_change().dropna(); pay = float((ret > 0).mean())
                    s2 = dict(donem=int(len(ret)), artida=round(pay, 3), gecti=bool(pay >= 0.70))
                    ob = RR[(ad, '2a' if L_ == '2h' else '2h', 0.002)]
                    mm = pd.concat([PM.aylik(c), PM.aylik(ana(ob['cv']))], axis=1, sort=True).dropna(); kr = float(mm.iloc[:, 0].corr(mm.iloc[:, 1]))
                    s3 = dict(korelasyon=round(kr, 3), gecti=bool(kr < 0.7))
                    o['uc_sart'] = dict(s1_maliyet2x=s1, s2_45gun=s2, s3_kopya=s3, ucu_gecti=bool(s1['gecti'] and s2['gecti'] and s3['gecti']))
                    T_ = SEC[(ad, L_)].copy()
                    for c_ in ('giris_t', 'cikis_t'): T_[c_] = pd.to_datetime(T_[c_])
                    T_['h1_f'] = pd.to_numeric(T_.h1_f, errors='coerce')
                    h5 = {}
                    for k, (p, q) in PEN.items():
                        x = T_[(T_.giris_t >= p) & (T_.giris_t <= q)]
                        h5[k] = dict(zip(('son', 'dd', 'islem'), S58.hesap500(x, G['kapan'], gunler, 1.5, 0.001))) if len(x) else None
                    o['h500_net'] = h5
                    x = T_[(T_.giris_t >= PEN['ANA_2010_2026'][0])]
                    gr = np.where(x.h1_f.notna(), 0.5 * x.h1_f.astype(float) + 0.5 * x.cikis_f, x.cikis_f) / x.giris_f - 1 - 0.004
                    o['isabet_ANA_secilen'] = round(float((gr > 0).mean()), 3) if len(x) else None
                    so[f'{L_} · {ad}'] = o
                    print(u, faz, L_, ad, '| ANA', o['ANA_2010_2026'], 'YAKIN', o['YAKIN_2017_2026'], 'ESKI', o['ESKI_1996_2009'], '| t', o.get('ANA_fark_nw_t'),
                          '| 2x', c2, '45g', s2['artida'], 'kor', s3['korelasyon'], '| 500$ ANA', h5['ANA_2010_2026'], 'isabet', o['isabet_ANA_secilen'], flush=True)
            out['sonuc'][f'{u} faz{faz}'] = so
            json.dump(out, open(os.path.join(HERE, 'sonuc_s59_daralan_taban.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
    print('süre sn', round(time.time() - t0), flush=True)


if __name__ == '__main__':
    main()
