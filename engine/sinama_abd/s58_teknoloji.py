"""Motor-ABD sınaması 58 (issue #32, ChatGPT 8225179613 / 8225406833 bağımsız tekrarı): teknoloji öncelikli 11 sektör ve orta ölçek vekilinde
hacimli kırılım süzgeçleri S1 daralma ve S2 tutunma. Ön kayıt ONKAYIT_s58.md (sonuçlardan önce yazıldı). Yalnız araştırma, canlı kural değişmez.
Maliyet etkisi (brüt − net) ve kaçan yükseliş (süzgecin attığı işlemler, maliyetsiz seçim farkı) ayrı raporlanır. Para hesabı Decimal (ROUND_HALF_EVEN).
Çıktı: sonuc_s58_teknoloji.json, s58_olaylar.csv.gz (olay tablosu)."""
import os, sys, json, time, concurrent.futures as cf, multiprocessing as mp, warnings; warnings.filterwarnings('ignore')
from decimal import Decimal as Dm, getcontext, ROUND_HALF_EVEN
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
getcontext().prec = 28; getcontext().rounding = ROUND_HALF_EVEN

DONEM = {'ESKI_1996_2009': ('1996-01-01', '2009-12-31'), 'YENI_2010_2026': ('2010-01-01', '2026-12-31')}
BILGI = {'CHATGPT_2013_2018': ('2013-02-08', '2018-02-07')}
UFUK = (10, 40)
SEKTOR11 = ('Teknoloji', 'İletişim', 'Sağlık', 'Finans', 'Gayrimenkul', 'Enerji', 'Kamu hizmeti', 'Malzeme', 'Temel tüketim', 'İsteğe bağlı tüketim', 'Sanayi')


def sektor11(sic):
    """SEC SIC → 11 sektör (ön kayıtta sabitlendi; GICS'in yaklaşık karşılığı, birebir değil)."""
    if sic is None or sic != sic: return 'Bilinmiyor'
    s = int(sic)
    if 3570 <= s <= 3579 or 3660 <= s <= 3679 or 3820 <= s <= 3829 or 7370 <= s <= 7379: return 'Teknoloji'
    if 4800 <= s <= 4899 or 2710 <= s <= 2741 or 7810 <= s <= 7849: return 'İletişim'
    if 2830 <= s <= 2836 or 3840 <= s <= 3851 or 8000 <= s <= 8099 or s in (8731, 5122): return 'Sağlık'
    if 6500 <= s <= 6553 or s == 6798: return 'Gayrimenkul'
    if 6000 <= s <= 6799: return 'Finans'
    if 1200 <= s <= 1399 or 2900 <= s <= 2999 or 4610 <= s <= 4619: return 'Enerji'
    if 4900 <= s <= 4999: return 'Kamu hizmeti'
    if 2840 <= s <= 2844 or 2000 <= s <= 2199 or 5400 <= s <= 5499 or 5140 <= s <= 5149: return 'Temel tüketim'
    if (1000 <= s <= 1099 or 1400 <= s <= 1499 or 2400 <= s <= 2499 or 2600 <= s <= 2699 or 2800 <= s <= 2829 or 2850 <= s <= 2899
            or 3000 <= s <= 3099 or 3200 <= s <= 3399): return 'Malzeme'
    if (2200 <= s <= 2399 or 2500 <= s <= 2599 or 3630 <= s <= 3639 or 3710 <= s <= 3716 or 3750 <= s <= 3751 or 3940 <= s <= 3949
            or 1520 <= s <= 1531 or 5200 <= s <= 5999 or 7000 <= s <= 7099 or 7900 <= s <= 7999 or 8200 <= s <= 8299): return 'İsteğe bağlı tüketim'
    if 1500 <= s <= 1799 or 3400 <= s <= 3899 or 4000 <= s <= 4799 or 7300 <= s <= 7399 or 8700 <= s <= 8799 or 5000 <= s <= 5199: return 'Sanayi'
    return 'Diğer'


def ilk_deger(path, stop, hedef):
    """1 = hedefe önce, 0 = stopa önce ya da hiçbiri; aynı mumda ikisi: stop (muhafazakâr), belirsiz bayrağıyla."""
    for o, h, l in path:
        if o <= stop: return 0, False
        if o >= hedef: return 1, False
        if l <= stop: return 0, h >= hedef
        if h >= hedef: return 1, False
    return 0, False


def olaylar(args):
    """Bir hisse: her kırılım satırı için süzgeç bayrakları, ufuk ve gecikmeye göre isabet ve canlı çıkış kuralıyla işlem."""
    import portfoy_mtm as PM, trade_engine as TE
    t, d, R_ = args; out = []
    try:
        dd = TE.ind(d)
        if len(dd) < 60: return out
        O, H, L, C = dd.Open.values, dd.High.values, dd.Low.values, dd.Close.values; ix = dd.index
        rng = (dd.High - dd.Low) / dd.Close; top = dd.High.shift().rolling(20).max().values; rv = rng.values
        for k in R_:
            i = ix.searchsorted(pd.Timestamp(k['gun']))
            if i >= len(ix) or ix[i] != pd.Timestamp(k['gun']) or i < 20 or i + 2 >= len(ix): continue
            dar = bool(np.nanmean(rv[i - 5:i]) < np.nanmean(rv[i - 20:i - 5]))
            tut = bool(C[i + 1] > top[i]); gec_ok = bool(L[i + 1] > k['stop'] and H[i + 1] < k['t1'])
            for h in UFUK:
                for gec in (0, 1):
                    if gec and not gec_ok: continue
                    j0 = i + 1 + gec
                    if not (k['stop'] < O[j0] < k['t1']): continue
                    p = list(zip(O[j0:j0 + h], H[j0:j0 + h], L[j0:j0 + h]))
                    a, ba = ilk_deger(p, k['stop'], k['t1']); b, bb = ilk_deger(p, k['stop'], k['t2'])
                    kk = dict(ref=k['ref'], stop=k['stop'], t1=k['t1'], t2=k['t2'], gun=ix[i + gec])
                    y = PM.yol(kk, dd, h, 1.0, True, True)
                    if y is None: continue
                    gt, gf, h1t, h1f, ct, cf_, can, acik = y
                    r = (0.5 * h1f + 0.5 * cf_) / gf - 1 if h1t is not None else cf_ / gf - 1
                    out.append(dict(t=t, gun=k['gun'], hk=k['hk'], h=h, gec=gec, dar=dar, tut=tut, h1=a, h2=b, belirsiz=bool(ba or bb),
                                    giris_t=gt, giris_f=float(gf), h1_t=h1t, h1_f=None if h1f is None else float(h1f), cikis_t=ct, cikis_f=float(cf_),
                                    cikis_an=can, acik=bool(acik), stop=float(k['stop']), r=float(r)))
    except Exception as ex:
        print('hata', t, type(ex).__name__, ex, flush=True)
    return out


def hesap500(T_, kapan, gunler, sabit, oran):
    """500 $ tek pozisyon: giriş gününde göreli hacimde ilk tek hisse, açık pozisyon varken yeni alım yok, kesirli adet; emir başına sabit + oran.
    Döner: (son değer, en büyük düşüş %, işlem sayısı). Decimal."""
    sb, orn = Dm(str(sabit)), Dm(str(oran)); cash = Dm(500); nav = {}; serbest = None; n = 0
    T_ = T_.sort_values(['giris_t', 'hk', 't'], ascending=[True, False, True]).drop_duplicates('giris_t')
    for k in T_.itertuples():
        if serbest is not None and k.giris_t <= serbest: continue
        if cash < Dm(10): break
        p = Dm(repr(k.giris_f)); q = (cash - sb) / (p * (1 + orn))
        if q <= 0: break
        kal = cash - q * p * (1 + orn) - sb; c_ = kapan[k.t]; n += 1
        for g in gunler[(gunler >= k.giris_t) & (gunler < k.cikis_t)]:
            v = c_.get(g)
            if v is not None and v == v: nav[g] = kal + q * Dm(repr(float(v)))
        if k.h1_f is not None and k.h1_f == k.h1_f:
            yq = q / 2; kal += yq * Dm(repr(k.h1_f)) * (1 - orn) - sb; q -= yq
        cash = kal + q * Dm(repr(k.cikis_f)) * (1 - orn) - sb; serbest = k.cikis_t; nav[k.cikis_t] = cash
    if not nav: return 500.0, 0.0, 0
    s = pd.Series({g: float(v) for g, v in nav.items()}).sort_index()
    s = pd.concat([pd.Series([500.0], index=[s.index[0] - pd.Timedelta(days=1)]), s])
    return round(float(cash), 2), round(float(100 * (s / s.cummax() - 1).min()), 1), n


G = {}   # fork öncesi doldurulur (kapanış sözlüğü işlere tek tek kopyalanmasın)


def pf1(args):
    """%1 riskli çok pozisyon (portfoy_mtm.portfoy): giriş günü başına göreli hacimde ilk 3."""
    import portfoy_mtm as PM
    anahtar, T_, maliyet = args; kapan, gunler = G['kapan'], G['gunler']
    if not len(T_): return anahtar, None
    T_ = T_.sort_values(['giris_t', 'hk'], ascending=[True, False]).groupby('giris_t').head(3).copy()
    T_['sira'] = T_.groupby('giris_t').cumcount(); T_['kaynak'] = 'canlı:Kırılım'; T_['giris_an'] = 'acilis'
    for c in ('h1_t', 'h1_f'): T_[c] = T_[c].astype(object).where(T_[c].notna(), None)
    try:
        cv, df_, atl = PM.portfoy(T_, lambda k: 0.01, kapan, maliyet, False, None, gunler)
        o = {}
        for d, (a, z) in {**DONEM, **BILGI}.items():
            w = cv[(cv.index >= a) & (cv.index <= z)]
            o[d] = PM.ist(cv, a, z) if len(w) > 20 else None
        return anahtar, o
    except Exception as ex:
        return anahtar, dict(hata=f'{type(ex).__name__}: {ex}')


def main():
    import portfoy_mtm as PM, esle_aday as EA, canli_esle as CE, sp500_yarim as SY
    from sp500_vix import uye_maskesi
    from tarihsel_sinama import veri
    t0 = time.time(); D0 = veri(); spy = D0['SPY']; gunler = spy.index
    DU = pd.read_csv(os.path.join(HERE, 'sp500_fiyat_durum.csv.gz'), parse_dates=['bas', 'bit'])
    X2 = pd.concat([pd.read_csv(os.path.join(HERE, f'kurulum_u2_f{f}.csv.gz'), parse_dates=['gun']) for f in (0, 1, 2)], ignore_index=True)
    X2 = X2[X2.kaynak == 'canlı:Kırılım'].drop_duplicates(['t', 'gun']).assign(evren='S&P 500')
    X0 = pd.concat([pd.read_csv(os.path.join(HERE, CE.FAZ[f]), parse_dates=['gun']) for f in (0, 1, 2)], ignore_index=True)
    X0 = X0[(X0.kaynak == 'canlı:Kırılım') & (X0.gun >= SY.BAS) & X0.t.isin(D0.keys())].drop_duplicates(['t', 'gun']).reset_index(drop=True)
    X0 = X0[~uye_maskesi(X0, DU)].assign(evren='Orta ölçek vekili')
    T2 = sorted(X2.t.unique()); D2 = SY.indir([t for t in T2 if t not in D0]); D = {**D2, **{t: D0[t] for t in D0}}
    X = pd.concat([X2, X0], ignore_index=True); X = X[X.t.isin(D.keys())].reset_index(drop=True); X['hk'] = X.hk.fillna(0.0)
    R, _ = CE.gercek(sorted(X.t.unique())); m, B = EA.lik_maske(X, R)
    sayim = dict(kirilim_once={e: int((X.evren == e).sum()) for e in X.evren.unique()}, likidite_eler=int((~m).sum()))
    X = X[m].reset_index(drop=True)
    sic = pd.read_csv(os.path.join(HERE, 'sic_genis.csv.gz')).set_index('t').sic.to_dict()
    eks = sorted(set(X.t) - set(sic))
    if eks: sic.update(PM.sic_al(eks))
    X['sektor'] = X.t.map(lambda t: sektor11(sic.get(t)))
    sayim.update(kirilim={e: int((X.evren == e).sum()) for e in X.evren.unique()}, sektor=X[X.evren == 'S&P 500'].sektor.value_counts().to_dict(),
                 sic_yok=int((X.sektor == 'Bilinmiyor').sum()))
    print('sayım', json.dumps(sayim, ensure_ascii=False), 'sn', round(time.time() - t0), flush=True)
    with cf.ProcessPoolExecutor() as ex:
        E = pd.DataFrame([r for L_ in ex.map(olaylar, [(t, D[t], g.to_dict('records')) for t, g in X.groupby('t')], chunksize=2) for r in L_])
    E = E.merge(X[['t', 'gun', 'evren', 'sektor']], on=['t', 'gun'])
    E.drop(columns=['h1_t', 'cikis_t', 'giris_t']).to_csv(os.path.join(HERE, 's58_olaylar.csv.gz'), index=False)
    print('olay', len(E), 'sn', round(time.time() - t0), flush=True)
    kapan = {t: D[t].Close.to_dict() for t in E.t.unique()}; G.update(kapan=kapan, gunler=gunler)

    bolum = {'Teknoloji': (E.evren == 'S&P 500') & (E.sektor == 'Teknoloji')}
    for s in SEKTOR11[1:]: bolum[s] = (E.evren == 'S&P 500') & (E.sektor == s)
    bolum['Tüm S&P 500'] = E.evren == 'S&P 500'; bolum['Orta ölçek vekili'] = E.evren == 'Orta ölçek vekili'
    bilgi_bolum = {'Orta ölçek vekili · Teknoloji': (E.evren == 'Orta ölçek vekili') & (E.sektor == 'Teknoloji')}
    SUZ = {'S1 daralma': ('dar', 0), 'S2 tutunma': ('tut', 1)}

    def kumeler(bm):
        for sz, (f, gec) in SUZ.items():
            for h in UFUK:
                b = E[bm & (E.h == h) & (E.gec == gec)]
                yield sz, h, b, b[b[f]]
    isler = []
    for ad, bm in {**bolum, **bilgi_bolum}.items():
        for sz, h, b, s in kumeler(bm):
            for et, T_ in (('taban', b), ('suzgec', s)):
                for mal in (0.0, 0.002, 0.004): isler.append(((ad, sz, h, et, mal), T_, mal))
    with cf.ProcessPoolExecutor(mp_context=mp.get_context('fork')) as ex: PF = dict(ex.map(pf1, isler, chunksize=1))
    print('pf bitti sn', round(time.time() - t0), flush=True)

    def ozet(T_, a, z):
        x = T_[(T_.gun >= a) & (T_.gun <= z)]
        o = dict(n=int(len(x)), h1_kazanan=int(x.h1.sum()), h1_isabet=round(100 * x.h1.mean(), 1) if len(x) else None,
                 h2_isabet=round(100 * x.h2.mean(), 1) if len(x) else None, belirsiz=int(x.belirsiz.sum()),
                 brut_ort_getiri=round(100 * x.r.mean(), 2) if len(x) else None)
        if len(x):
            y = x.assign(giris_t=pd.to_datetime(x.giris_t), cikis_t=pd.to_datetime(x.cikis_t))
            for ad_, (sb, orn) in (('brut', (0, 0)), ('yalniz_10bp', (0, 0.001)), ('net', (1.5, 0.001))):
                o[f'h500_{ad_}'] = dict(zip(('son', 'dd', 'islem'), hesap500(y, kapan, gunler, sb, orn)))
        return o
    out = dict(tarih=str(pd.Timestamp.today().date()), aciklama=__doc__.split('\n')[0], onkayit='ONKAYIT_s58.md', sayim=sayim, sonuc={}, ozet={},
               sayac=dict(birincil=4, toplam=2 * 2 * len(bolum)))
    for ad, bm in {**bolum, **bilgi_bolum}.items():
        for sz, h, b, s in kumeler(bm):
            ana = f'{ad} · {sz} · {h} seans'; o = {}; gecti = []
            atilan = b[~b.index.isin(s.index)]
            for d, (a, z) in {**DONEM, **BILGI}.items():
                ob, os_ = ozet(b, a, z), ozet(s, a, z); oa = ozet(atilan, a, z)
                pfb = {m_: (PF.get((ad, sz, h, 'taban', m_)) or {}).get(d) for m_ in (0.0, 0.002, 0.004)}
                pfs = {m_: (PF.get((ad, sz, h, 'suzgec', m_)) or {}).get(d) for m_ in (0.0, 0.002, 0.004)}
                o[d] = dict(taban=ob, suzgec=os_, atilan=dict(n=oa['n'], brut_ort_getiri=oa['brut_ort_getiri'], h1_isabet=oa['h1_isabet']),
                            pf1_taban={str(k): v for k, v in pfb.items()}, pf1_suzgec={str(k): v for k, v in pfs.items()})
                if ob['n'] and os_['n'] and 'h500_net' in ob and 'h500_net' in os_:
                    o[d]['maliyet_etkisi_500'] = dict(taban=round(ob['h500_brut']['son'] - ob['h500_net']['son'], 2), suzgec=round(os_['h500_brut']['son'] - os_['h500_net']['son'], 2))
                    o[d]['secim_etkisi_brut_500'] = round(os_['h500_brut']['son'] - ob['h500_brut']['son'], 2)
                if d in DONEM:
                    try:
                        g = [os_['h1_isabet'] > ob['h1_isabet'], os_['h2_isabet'] >= ob['h2_isabet'], os_['h1_kazanan'] >= ob['h1_kazanan'] / 2,
                             os_['brut_ort_getiri'] > ob['brut_ort_getiri'], os_['h500_net']['son'] > ob['h500_net']['son'], os_['h500_net']['dd'] >= ob['h500_net']['dd'],
                             pfs[0.002][0] > pfb[0.002][0], pfs[0.004][0] > pfb[0.004][0]]
                        gecti.append(all(g)); o[d]['olcut'] = g
                    except Exception as ex:
                        gecti.append(False); o[d]['olcut'] = f'hesaplanamadı: {type(ex).__name__}'
            o['karar'] = 'geçti' if gecti and all(gecti) else 'geçmedi'
            out['sonuc'][ana] = o; out['ozet'][ana] = o['karar'] + (' (bilgi, sayaca girmez)' if ad in bilgi_bolum else '')
            ab = o['ESKI_1996_2009']; yb = o['YENI_2010_2026']
            print(ana, '|', o['karar'], '| ESKİ', ab['taban']['n'], ab['taban']['h1_isabet'], '→', ab['suzgec']['n'], ab['suzgec']['h1_isabet'],
                  '| YENİ', yb['taban']['n'], yb['taban']['h1_isabet'], '→', yb['suzgec']['n'], yb['suzgec']['h1_isabet'],
                  '| 500$ net', yb['taban'].get('h500_net'), '→', yb['suzgec'].get('h500_net'), flush=True)
        json.dump(out, open(os.path.join(HERE, 'sonuc_s58_teknoloji.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
    print('geçen', [k for k, v in out['ozet'].items() if v.startswith('geçti')], 'süre sn', round(time.time() - t0), flush=True)


if __name__ == '__main__':
    main()
