"""Motor-ABD sınaması 60 (erdem 30 Ara, @Venu_7_ görselleri; ön kayıt ONKAYIT_s60.md): ADR süzgeci/boyutu ve "güçlü hissede dar bant" adayı,
mevcut canlı kuralla AYNI düzende (s59 ile aynı: U0/U2, 3 faz, canlı fiyat/tutar süzgeci, oynaklık/beta kapısı, 2h ilk 3 %1 10 g, 2a 3 günde bir ilk 1
x1,5 60 g %2/%1, ertesi açılış, %0,2, bono, 500 $ hesap, kural 23 üç şartı). Ek: dar bant kırılmadan önce 10 işlem günü içinde yukarı/aşağı kırılma oranı
(rastgele güçlü hisse günleriyle kıyas) ve 23 hissenin bugünkü durumu. Yalnız ölçüm. Çıktı: sonuc_s60_adr_darbant.json."""
import os, sys, json, time, urllib.request, concurrent.futures as cf, multiprocessing as mp, warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import s59_daralan_taban as S59
import saglam_tarama as SG
from saglam_tarama import adr, e_bayrak, bant_hesap, kapi   # canlı tarama ile aynı tanım
PEN, LKEY, CKS = S59.PEN, S59.LKEY, S59.CKS
# ön kayıt eşikleri (sonuç görülmeden; dar bant/E eşikleri engine/saglam_tarama.py'de)
ADR_ALT, ADR_UST, ADR_YARIM = SG.ADR_ALT, SG.ADR_UST, 10.0
RS_N, RS_UST = SG.RS_N, SG.RS_UST
UFUK = 10
SECENEK = ('mevcut', 'a ADR %3-7', 'b ADR>%10 yarım risk', 'K ADR<%3 ele', 'D dar bant kırılımı', 'D+hacim', 'D önce al', 'E tarama tanımı kırılım', 'E tarama tanımı önce al')
HISSE = 'CSCO LSCC FFIV AKAM QNT IBM CEG APP RBLX U MGNI YOU TXG BB LFTO SAIL PANW CRWD RBRK S P NTAP SHOP'.split()
SIBER = ('PANW', 'CRWD', 'RBRK', 'S')
EVRENDE_DEGIL = ('QNT', 'MGNI', 'YOU', 'TXG', 'BB', 'LFTO', 'P')   # origin/main wl_list WL+SCAN (606 hisse), 30 Ara denetlendi
G = {}










def olaylar(args):
    """Bir hisse: D kırılım ve D önce-al satırları (faz günleri), ADR sözlüğü, önce-kırılım istatistiği (tüm günler)."""
    import trade_engine as TE
    t, d, spy, rs, gf = args; out = []; ist = []
    try:
        dd = TE.ind(d[['Open', 'High', 'Low', 'Close', 'Volume']].dropna())
        if len(dd) < 300: return out, ist, {}
        A = adr(dd); ust, alt, dar = bant_hesap(dd); k = kapi(dd, spy); r = rs.reindex(dd.index); guclu = (r >= RS_UST) & k
        C, H, L, At = (dd[c].to_numpy(float) for c in ('Close', 'High', 'Low', 'ATR')); hk = (dd.Volume / dd.VMA).to_numpy(float)
        U, Al, Dr, Gu = ust.to_numpy(), alt.to_numpy(), dar.fillna(False).to_numpy(), guclu.fillna(False).to_numpy()
        fz = dd.index.isin(list(gf)); n = len(dd); E = e_bayrak(dd, A)
        for j in range(260, n):
            # kırılım: dünkü bant dar ve güçlü, bugün kapanış bant üstünde (ilk kırılım)
            if fz[j] and Dr[j - 1] and Gu[j - 1] and k.iloc[j] and C[j] > U[j - 1] and C[j - 1] <= U[j - 1]:
                e = C[j]; a = At[j]; risk = min(max(a, e - Al[j - 1] + 0.1 * a), 3.5 * a)
                if risk < e: out.append(dict(t=t, gun=dd.index[j], kaynak='D:kirilim', entry=e, stop=e - risk, t1=e + risk, t2=e + 2 * risk, ref=e,
                                             hk=float(r.iloc[j]), hkat=float(hk[j]), adr=float(A.iloc[j]), e=bool(E[j - 1])))
            # önce al: bugün dar bant ilk kez oluştu (dün yoktu), kırılmadı; ertesi açılışta giriş
            yeni_bant = Dr[j] and Gu[j] and not (Dr[j - 1] and Gu[j - 1])
            if fz[j] and yeni_bant:
                e = C[j]; a = At[j]; risk = min(max(a, e - Al[j] + 0.1 * a), 3.5 * a)
                if risk < e: out.append(dict(t=t, gun=dd.index[j], kaynak='D:once', entry=e, stop=e - risk, t1=e + risk, t2=e + 2 * risk, ref=e,
                                             hk=float(r.iloc[j]), hkat=float(hk[j]), adr=float(A.iloc[j]), e=bool(E[j])))
            # istatistik: tüm günlerde, güçlü hisse; bant dar olan (ilk gün) vs rastgele güçlü gün (kendi 5 günlük bandı)
            if Gu[j] and j + UFUK < n and (yeni_bant or not Dr[j]):
                yon = 'yok'
                for i in range(j + 1, j + 1 + UFUK):
                    if C[i] > U[j]: yon = 'yukari'; break
                    if C[i] < Al[j]: yon = 'asagi'; break
                ist.append((int(Dr[j]) + int(Dr[j] and E[j]), dd.index[j].year, yon, float(C[j + UFUK] / C[j] - 1)))
        return out, ist, A.to_dict()
    except Exception as ex:
        print('hata', t, type(ex).__name__, ex, flush=True); return out, ist, {}


def risk_b2h(k): return 0.005 if k.get('adr', 0) > ADR_YARIM else 0.01
def risk_b2a(k): return (0.02 if k['dur'] == 'normal' else 0.01) * (0.5 if k.get('adr', 0) > ADR_YARIM else 1)


def pf(args):
    import portfoy_mtm as PM
    anahtar, T_, rfk, mal = args
    try:
        cv, df_, atl = PM.portfoy(T_, G['rf'][rfk], G['kapan'], mal, True, G['irx'], G['gunler'])
        return anahtar, dict(cv=cv, n=len(df_), ilk=[(p['t'], str(pd.Timestamp(p['giris_t']).date())) for p in df_])
    except Exception as ex:
        return anahtar, dict(hata=f'{type(ex).__name__}: {ex}')


def hisse_kontrol(spy_son):
    """23 hissenin bugünkü durumu: taze Yahoo verisi, canlı özet (github.io) ve kurallar."""
    import yfinance as yf, trade_engine as TE
    res = {}
    try:
        S = json.load(urllib.request.urlopen('https://erdeemmyy.github.io/piyasa-app/data/summary.json', timeout=60))
    except Exception as ex:
        S = {}; print('canlı özet okunamadı', type(ex).__name__, flush=True)
    def bul(o, t, yol=''):
        r = []
        if isinstance(o, dict):
            if o.get('t') == t: r.append((yol, {k: o.get(k) for k in ('type', 'izleme', 'odak', 'durum', 'sinyal', 'giris_t', 'entry', 'stop', 'izleme_neden', 'kaynak', 'label') if k in o}))
            for k, v in o.items(): r += bul(v, t, yol + '/' + str(k))
        elif isinstance(o, list):
            for v in o: r += bul(v, t, yol)
        return r
    x = yf.download(HISSE + ['SPY'], period='2y', interval='1d', auto_adjust=True, group_by='ticker', progress=False, threads=True)
    spy = x['SPY'][['Open', 'High', 'Low', 'Close', 'Volume']].dropna()
    for t in HISSE:
        o = dict(evrende=t not in EVRENDE_DEGIL)
        try:
            d = x[t.replace('.', '-')][['Open', 'High', 'Low', 'Close', 'Volume']].dropna()
            dd = TE.ind(d.copy()); A = adr(dd); ust, alt, dar = bant_hesap(dd); k = kapi(dd, spy)
            atrp = float(dd.ATR.iloc[-1] / dd.Close.iloc[-1] * 100)
            o.update(son_gun=str(dd.index[-1].date()), kapanis=round(float(dd.Close.iloc[-1]), 2), adr=round(float(A.iloc[-1]), 2), atr_yuzde=round(atrp, 2),
                     kapi=bool(k.iloc[-1]), r126_spy=round(float(dd.Close.pct_change(RS_N).iloc[-1] - spy.Close.pct_change(RS_N).iloc[-1]), 3))
            # #33 bugünkü: hangi şart takılıyor
            b = dd.iloc[-21:]; base = b.iloc[:-1]; e = float(b.Close.iloc[-1]); lv = float(base.High.max())
            sp_ = (base.High - base.Low) / base.Close; old, new = sp_.iloc[:-5].mean(), sp_.iloc[-5:].mean()
            takil = [ad for ad, ok in (('fiyat≥5', e >= 5), ('20g zirve üstü kapanış', e > lv), ('20 M$ tutar', (base.Volume * base.Close).mean() >= 2e7),
                                       ('daralma (5g<15g)', 0 < new < old), ('yükselen dip', base.Low.iloc[-5:].min() > base.Low.iloc[:-5].min()),
                                       ('oynaklık/beta kapısı', bool(k.iloc[-1]))) if not ok]
            o['k33_bugun'] = dict(al=not takil and bool(S59.saglam_olusum(dd.iloc[-21:])), takilan=takil)
            vk = (dd.Close > dd.High.shift(1).rolling(20).max()) & (dd.Close > dd.EMA20 if 'EMA20' in dd else True) & (dd.Volume > 1.3 * dd.VMA)
            o['hacimli_kirilim_bugun'] = bool(vk.iloc[-1])
            o['E_bugun'] = dict(ema20_ust=bool(dd.EMA20.iloc[-1] > dd.EMA50.iloc[-1]), ema20_yukselir=bool(dd.EMA20.iloc[-1] > dd.EMA20.iloc[-6]),
                                bant_hacim_azalir=bool(dd.Volume.iloc[-5:].mean() < dd.Volume.iloc[-25:-5].mean()), adr_3_7=bool(3 <= A.iloc[-1] <= 7))
            o['dar_bant_bugun'] = dict(dar=bool(dar.iloc[-1]), ust=round(float(ust.iloc[-1]), 2), alt=round(float(alt.iloc[-1]), 2),
                                      genislik_atr=round(float((ust.iloc[-1] - alt.iloc[-1]) / dd.ATR.iloc[-1]), 2), zirveye=round(float(ust.iloc[-1] / dd.High.rolling(252, min_periods=200).max().iloc[-1]), 3))
            son = dd.index[-130:]
            o['son130_gun'] = dict(hacimli_kirilim=[str(g.date()) for g in son if vk.get(g, False) and k.get(g, False)],
                                   k33=[str(dd.index[j].date()) for j in range(len(dd) - 130, len(dd)) if k.iloc[j] and S59.saglam_olusum(dd.iloc[j - 20:j + 1])],
                                   dar_bant_kirilim=[str(dd.index[j].date()) for j in range(len(dd) - 130, len(dd)) if dar.iloc[j - 1] and dd.Close.iloc[j] > ust.iloc[j - 1] >= dd.Close.iloc[j - 1]])
            if t in SIBER:
                c = dd.Close; o['siber'] = dict(dip_130=str(c.iloc[-130:].idxmin().date()), dip=round(float(c.iloc[-130:].min()), 2),
                                                dipten_bugune=round(float(c.iloc[-1] / c.iloc[-130:].min() - 1), 3))
        except Exception as ex:
            o['hata'] = f'{type(ex).__name__}: {ex}'
        o['canli'] = bul(S, t)[:8] if S else 'okunamadı'
        res[t] = o; print('hisse', t, json.dumps(o, ensure_ascii=False, default=str)[:600], flush=True)
    return res


def tarama():
    """Bugünün kapanışıyla canlı modül (saglam_tarama.tara) taze veriyle; evren = main wl_list (606) + bugünkü S&P 500 + 23 örnek. Sınanmadı."""
    import yfinance as yf, trade_engine as TE
    DU = pd.read_csv(os.path.join(HERE, 'sp500_fiyat_durum.csv.gz')); T = sorted(set(open(os.path.join(HERE, 'evren_main_30ara.txt')).read().split()) | set(DU[DU.bit.isna()].t) | set(HISSE))
    D = {}
    for i in range(0, len(T), 50):
        part = T[i:i + 50] + ['SPY']
        try: x = yf.download([t.replace('.', '-') for t in part], period='2y', interval='1d', auto_adjust=True, group_by='ticker', progress=False, threads=True)
        except Exception as ex: print('tarama indirme', type(ex).__name__, flush=True); continue
        for t in part:
            try:
                d = x[t.replace('.', '-')][['Open', 'High', 'Low', 'Close', 'Volume']].dropna()
                if len(d) > 300: D[t] = d
            except Exception: pass
    hs = [t for t in T if t in D and t != 'SPY']
    R_ = SG.tara(D, hs, pd.Timestamp('2100-01-01'), TE.ind)
    for v in ('haftalik', 'aylik'):
        for r in R_.get(v, []):
            try:
                cal = yf.Ticker(r['t'].replace('.', '-')).calendar; ed = cal.get('Earnings Date') if isinstance(cal, dict) else None
                r['bilanco'] = str(ed[0]) if ed else None
            except Exception as ex: r['bilanco'] = f'okunamadı {type(ex).__name__}'
            print('TARAMA', v, json.dumps(r, ensure_ascii=False), flush=True)
    R_['evren'] = len(hs); R_['venu_bulunan'] = sorted({r['t'] for v in ('haftalik', 'aylik') for r in R_.get(v, []) if r['t'] in HISSE})
    print('TARAMA özet', R_['gun'], 'evren', len(hs), 'Venu bulunan', R_['venu_bulunan'], flush=True)
    return R_


def main():
    import portfoy_mtm as PM, esle_aday as EA, canli_esle as CE, sp500_yarim as SY, s58_teknoloji as S58
    from sp500_vix import uye_maskesi
    from tarihsel_sinama import veri
    t0 = time.time(); out = dict(tarih=str(pd.Timestamp.today().date()), aciklama=__doc__.split('\n')[0], sonuc={}, sayim={}, once_kirilim={})
    out['hisse'] = hisse_kontrol(None)
    try: out['tarama'] = tarama()
    except Exception as ex: out['tarama'] = dict(hata=f'{type(ex).__name__}: {ex}'); print('tarama hatası', ex, flush=True)
    json.dump(out, open(os.path.join(HERE, 'sonuc_s60_adr_darbant.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
    D0 = veri(); spy = D0['SPY']; gunler = spy.index
    hv = pd.read_csv(os.path.join(HERE, 'hedge_veri.csv.gz'), parse_dates=['Date']).set_index('Date')
    irx = hv['^IRX'].dropna().reindex(gunler).ffill().shift(1).to_dict()
    sp_ = spy.Close; dur = pd.Series(np.where(sp_ > sp_.rolling(200).mean(), 'normal', np.where(sp_ > sp_.rolling(50).mean(), 'acik', 'kapali')), index=gunler)
    tpi = pd.Series(np.arange(len(gunler)), index=gunler)
    DU = pd.read_csv(os.path.join(HERE, 'sp500_fiyat_durum.csv.gz'), parse_dates=['bas', 'bit'])
    T2 = sorted(DU[DU.fiyatli].t.unique()); D2 = SY.indir([t for t in T2 if t not in D0]); D = {**D2, **D0}
    T0 = [t for t in D0 if t != 'SPY']; T2 = [t for t in T2 if t in D]
    R, _ = CE.gercek(sorted(set(T0) | set(T2)))
    G.update(kapan={t: D[t].Close.to_dict() for t in set(T0) | set(T2)}, irx=irx, gunler=gunler,
             rf={'2h': S59.risk_2h, '2a': S59.risk_2a, 'b2h': risk_b2h, 'b2a': risk_b2a})
    for u, T in (('U0', T0), ('U2', T2)):
        r126 = pd.DataFrame({t: D[t].Close.pct_change(RS_N) for t in T}).reindex(gunler).sub(sp_.pct_change(RS_N), axis=0)
        if u == 'U2':   # yalnız o günkü üyeler arasında sırala
            uy = pd.DataFrame(False, index=gunler, columns=T)
            for r_ in DU[DU.t.isin(T)].itertuples():
                uy.loc[(gunler >= r_.bas) & (gunler <= (r_.bit if pd.notna(r_.bit) else gunler[-1])), r_.t] = True
            r126 = r126.where(uy)
        RS = r126.rank(axis=1, pct=True)
        for faz in (0, 1, 2):
            gf = {g for g in gunler[faz::3] if g >= SY.BAS}
            if u == 'U0':
                M = pd.read_csv(os.path.join(HERE, CE.FAZ[faz]), parse_dates=['gun']); M = M[M.t.isin(D0.keys()) & (M.gun >= SY.BAS)]
            else:
                M = pd.read_csv(os.path.join(HERE, f'kurulum_u2_f{faz}.csv.gz'), parse_dates=['gun']); M = M[M.t.isin(D.keys())]
            M = M[['t', 'gun', 'kaynak', 'entry', 'stop', 't1', 't2', 'ref', 'hk']].copy(); M['hk'] = M.hk.fillna(0.0)
            with cf.ProcessPoolExecutor() as ex:
                YR = list(ex.map(olaylar, [(t, D[t], spy, RS[t], gf) for t in T], chunksize=4))
            AD = {}
            for (o_, _, a_), t in zip(YR, T): AD[t] = a_
            M['adr'] = [AD.get(t, {}).get(g, np.nan) for t, g in zip(M.t, M.gun)]
            N = pd.DataFrame([r for o_, _, _ in YR for r in o_])
            if u == 'U2' and len(N): N = N[uye_maskesi(N, DU)]
            if faz == 0:
                I = pd.DataFrame([x for _, i_, _ in YR for x in i_], columns=['dar', 'yil', 'yon', 'r10'])
                oz = {}
                for dk, g in I.groupby('dar'):
                    oz[{0: 'rastgele_guclu', 1: 'dar_bant_D', 2: 'dar_bant_E'}[dk]] = dict(n=int(len(g)), yukari=round(float((g.yon == 'yukari').mean()), 3), asagi=round(float((g.yon == 'asagi').mean()), 3),
                                                                     yok=round(float((g.yon == 'yok').mean()), 3), r10_ort=round(float(g.r10.mean()), 4), r10_medyan=round(float(g.r10.median()), 4),
                                                                     yil_2010_sonrasi_yukari=round(float((g[g.yil >= 2010].yon == 'yukari').mean()), 3))
                out['once_kirilim'][u] = oz; print(u, 'önce kırılım', json.dumps(oz, ensure_ascii=False), flush=True)
            Dk = N[N.kaynak == 'D:kirilim'] if len(N) else N; Do = N[N.kaynak == 'D:once'] if len(N) else N
            P = {'mevcut': M, 'a ADR %3-7': M[(M.adr >= ADR_ALT) & (M.adr <= ADR_UST)], 'b ADR>%10 yarım risk': M, 'K ADR<%3 ele': M[M.adr >= ADR_ALT],
                 'D dar bant kırılımı': Dk, 'D+hacim': Dk[Dk.hkat >= 1.3], 'D önce al': Do,
                 'E tarama tanımı kırılım': Dk[Dk.e] if len(Dk) else Dk, 'E tarama tanımı önce al': Do[Do.e] if len(Do) else Do}
            say = {}
            for ad in SECENEK:
                X = P[ad].reset_index(drop=True); lm, _ = EA.lik_maske(X, R); X = X[lm].reset_index(drop=True)
                X['dur'] = X.gun.map(dur); X['tp'] = X.gun.map(tpi); X['rid'] = np.arange(len(X)); P[ad] = X
                say[ad] = int(len(X))
            out['sayim'][f'{u} faz{faz}'] = say; print(u, faz, say, 'sn', round(time.time() - t0), flush=True)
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
                Xs = P[ad][['t', 'gun', 'kaynak', 'hk', 'dur', 'tp', 'rid', 'adr']]
                for L_ in ('2h', '2a'):
                    S = EA.secim(L_, Xs) if not ad.startswith('D') else (PM.sec_hafta(Xs) if L_ == '2h' else PM.sec_ay(Xs))
                    T_ = S.merge(OK[ad][OK[ad].sec == LKEY[L_]].drop(columns=['sec']), on='rid'); T_['sira'] = T_.groupby('gun').cumcount()
                    SEC[(ad, L_)] = T_; rfk = ('b' + L_) if ad.startswith('b ') else L_
                    for mal in (0.002, 0.004): isler.append(((ad, L_, mal), T_, rfk, mal))
            with cf.ProcessPoolExecutor(mp_context=mp.get_context('fork')) as ex: RR = dict(ex.map(pf, isler, chunksize=1))
            a, z = PEN['ANA_2010_2026']
            def ana(cv): c = cv[(cv.index >= a) & (cv.index <= z)]; return c / c.iloc[0]
            so = {}
            for ad in SECENEK:
                for L_ in ('2h', '2a'):
                    r = RR[(ad, L_, 0.002)]; r2 = RR[(ad, L_, 0.004)]; b = RR[('mevcut', L_, 0.002)]; b2 = RR[('mevcut', L_, 0.004)]
                    if 'cv' not in r: so[f'{L_} · {ad}'] = r; print(u, faz, L_, ad, r, flush=True); continue
                    o = {k: dict(zip(('cagr', 'dd'), PM.ist(r['cv'], p, q))) for k, (p, q) in PEN.items()}; o['islem'] = r['n']
                    if ad != 'mevcut':
                        d_ = (PM.aylik(ana(r['cv'])) - PM.aylik(ana(b['cv']))).dropna(); o['ANA_fark_nw_t'] = PM.nwt(d_.to_numpy())
                    c2 = PM.ist(r2['cv'], a, z)[0]; cb2 = PM.ist(b2['cv'], a, z)[0]
                    s1 = dict(cagr_2x=c2, mevcut_2x=cb2, gecti=bool(c2 > 0 and (c2 > cb2 if ad != 'mevcut' else True)))
                    c = ana(r['cv']); ret = c.iloc[::45].pct_change().dropna(); pay = float((ret > 0).mean())
                    s2 = dict(artida=round(pay, 3), gecti=bool(pay >= 0.70))
                    ob = RR[(ad, '2a' if L_ == '2h' else '2h', 0.002)]
                    kr = float('nan')
                    if 'cv' in ob:
                        mm = pd.concat([PM.aylik(c), PM.aylik(ana(ob['cv']))], axis=1, sort=True).dropna(); kr = float(mm.iloc[:, 0].corr(mm.iloc[:, 1]))
                    s3 = dict(korelasyon=round(kr, 3), gecti=bool(kr < 0.7))
                    o['uc_sart'] = dict(s1_maliyet2x=s1, s2_45gun=s2, s3_kopya=s3, ucu_gecti=bool(s1['gecti'] and s2['gecti'] and s3['gecti']))
                    T_ = SEC[(ad, L_)].copy()
                    for c_ in ('giris_t', 'cikis_t'): T_[c_] = pd.to_datetime(T_[c_])
                    T_['h1_f'] = pd.to_numeric(T_.h1_f, errors='coerce')
                    x = T_[T_.giris_t >= a]
                    gr = np.where(x.h1_f.notna(), 0.5 * x.h1_f + 0.5 * x.cikis_f, x.cikis_f) / x.giris_f - 1 - 0.004
                    o['isabet_ANA_secilen'] = round(float((gr > 0).mean()), 3) if len(x) else None
                    o['h500_net_ANA'] = dict(zip(('son', 'dd', 'islem'), S58.hesap500(x, G['kapan'], gunler, 1.5, 0.001))) if len(x) else None
                    so[f'{L_} · {ad}'] = o
                    print(u, faz, L_, ad, '| ANA', o['ANA_2010_2026'], 'YAKIN', o['YAKIN_2017_2026'], 'ESKI', o['ESKI_1996_2009'], '| t', o.get('ANA_fark_nw_t'),
                          '| 2x', c2, '45g', s2['artida'], 'kor', s3['korelasyon'], '| isabet', o['isabet_ANA_secilen'], '500$', o['h500_net_ANA'], flush=True)
            out['sonuc'][f'{u} faz{faz}'] = so
            json.dump(out, open(os.path.join(HERE, 'sonuc_s60_adr_darbant.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
    print('süre sn', round(time.time() - t0), flush=True)


if __name__ == '__main__':
    main()
