"""Sınama 56 / 1b-1e, 2 (birlikte), 3a-3c, F2-F4: canlı kuralla birlikte ölçüm. Tanım ON_KAYIT.md. Kullanım: canli.py u0|u2|u3b [bas=2010]
Taban = uygulamadaki kural: likidite ≥20 M$ (U0'da izleme listesi ve portföy hisseleri muaf), 2 aylıkta formasyon yok, hacim katı uygulamadaki tanımla.
Üç tarama başlangıcı ayrı portföydür; "ort" üçünün ortalaması, t = üçünün ortalama aylık getirisi − taban (Newey-West 3)."""
import ortak_ema as oe, ortak as o, os, sys, numpy as np, pandas as pd, json
from concurrent.futures import ProcessPoolExecutor
import multiprocessing as mp
from sektor_sinama import sic_etf
import havuz_ema as HE
import t2_karar as TK
from ema9_donus import donus
from wl_list import WL, KEYPF
YOL = os.path.join(oe._cwd, os.path.basename(__file__)); u = sys.argv[1]; BAS = '2009-12-31' if u == 'u3b' or '--eski' not in sys.argv else '1995-12-29'
PEN = {'2010-26': oe.P['2010-26'], '2017-26': oe.P['2017-26'], **({'1996-09': ('1996-01-01', '2009-12-31')} if '--eski' in sys.argv else {})}
D = o.yukle(u); SPY = D['SPY'] if 'SPY' in D else o.yukle('u0')['SPY']; G = SPY.index; GI = pd.Series(np.arange(len(G)), G); IR = oe.irx(G); PM = o.PM; MU = set(WL) | set(KEYPF)
EK = pd.read_pickle(o.VER + '/ek.pkl'); c = SPY.Close; DUR = o.dur_(SPY)
DURE = pd.Series(np.where(c > oe.ema(c, 200), 'normal', np.where(c > oe.ema(c, 50), 'acik', 'kapali')), G)
CK = {'2h': (10, 1.0, True, True), '2a': (60, 1.5, False, True)}


def oku(y):
    if '--eski' in sys.argv:   # U0 1996-2026: depodaki canlı havuz (19 Aralık'ta üretildi, aynı kod)
        K = pd.concat([pd.read_csv(o.HER + f'canli_havuz{n}.csv.gz', parse_dates=['gun']).assign(faz=f) for f, n in enumerate(('', '_f1', '_f2'))]); K = K[K.t.isin(D)].reset_index(drop=True); K['dv20'] = np.nan; K['tp'] = K.gun.map(GI)
        for t, q in K.groupby('t'):
            d = D[t]; K.loc[q.index, 'dv20'] = (d.Close * d.Volume).rolling(20).mean().reindex(q.gun).to_numpy(); r = d.Close.reindex(q.gun).to_numpy() / q.ref.to_numpy()   # sonraki temettü düzeltmesi için seviye eşitleme
            for c_ in ('ref', 'stop', 't1', 't2'): K.loc[q.index, c_] = q[c_].to_numpy() * r
    else: K = pd.read_pickle(f'{o.VER}/k_{u}_{y}.pkl')
    K = K[K.gun >= BAS].reset_index(drop=True); K['form'] = K.kaynak.str.contains('formasyon'); lik = K.dv20 >= 2e7
    if u == 'u0': lik |= K.t.isin(MU)
    if u == 'u2': lik &= K.uye
    K = K[lik].reset_index(drop=True); K['rid'] = np.arange(len(K)) + (10 ** 8 if y == 'sma' else 0); v = {}; e = {}
    for t in K.t.unique(): d = D[t].Volume; v[t] = d / d.rolling(20).mean(); e[t] = d / oe.ema(d, 20)
    K['hk'] = [v[t].get(g, 0.) for t, g in zip(K.t, K.gun)]; K['hke'] = [e[t].get(g, 0.) for t, g in zip(K.t, K.gun)]; K['dur'] = K.gun.map(DUR); K['dure'] = K.gun.map(DURE); return K


def _don(t): d = D[t]; J, S, E = donus(d); return t, d.index[J], S


def kurul(t, g, st, faz, hk, rid):   # EMA9 dönüşünden kurulum: hedefler 1,5R / 2,5R (canlı 2 aylıkta ×1,5)
    e = D[t].Close[g]; r = e - st; return dict(t=t, gun=g, faz=faz, ref=e, stop=st, t1=e + 1.5 * r, t2=e + 2.5 * r, hk=hk, hke=hk, form=False, dur=DUR[g], dure=DURE[g], tp=GI[g], rid=rid)


def _olay(a): t, R, y = a; HE.yontem(y); return PM.olay((t, D[t], R, {L: v for L, v in CK.items()}))


def bitir(Q, K):   # girilemeyenleri at; stop işareti çıkış kaydırılmadan önce konur (F4 kullanır)
    Q = Q[Q.neden.isna()].drop(columns='neden') if 'neden' in Q else Q; b = K.set_index('rid'); Q = Q.assign(t=b.t.reindex(Q.rid).to_numpy()); Q['stoplu'] = (Q.cikis_an != 'kapanis') & (Q.cikis_f <= b.stop.reindex(Q.rid).to_numpy())
    return (oe.ertesi_acilis(Q, D) if oe.ERTESI else Q).drop(columns='t')


def olaylar(K, y='ema'):
    with ProcessPoolExecutor(NP, mp_context=mp.get_context('fork')) as ex: L = [r for x in ex.map(_olay, [(t, g.to_dict('records'), y) for t, g in K.groupby('t')], chunksize=4) for r in x]
    return bitir(pd.DataFrame(L), K)


def sec(K, L, key='hk', dur='dur'):
    Y = K if L == '2h' else K[~K.form]; Y = Y.assign(dur=Y[dur])[['t', 'gun', key, 'dur', 'tp', 'rid', 'stop', 'faz']].rename(columns={key: 'k_'}); return (PM.sec_hafta if L == '2h' else PM.sec_ay)(Y, key='k_')


def ema21_cik(T):   # F3: kapanış kârı bir kez ≥1R olduktan sonra kapanış EMA21 altına inince kapanışta sat
    T = T.copy(); X = T.to_dict('records')
    for k in X:
        d = D[k['t']]; a, b = d.index.get_loc(k['giris_t']), d.index.get_loc(k['cikis_t']); C = d.Close.to_numpy()[a:b]; E = E21[k['t']][a:b]; i = np.flatnonzero(C >= 2 * k['giris_f'] - k['stop'])
        if len(i):
            j = np.flatnonzero(C[i[0]:] < E[i[0]:])
            if len(j):
                q = i[0] + j[0]
                if oe.ERTESI: k.update(cikis_t=d.index[a + q + 1], cikis_f=d.Open.iloc[a + q + 1], cikis_an='acilis')
                else: k.update(cikis_t=d.index[a + q], cikis_f=C[q], cikis_an='kapanis')
    return pd.DataFrame(X)


def _pf(a):
    ad, L, f, T, m = a; c, n, atl = oe.pf(T, KP, G, IR, m, bas=BAS); return ad, L, f, m, c, n, atl


NP = 4
if __name__ == '__main__':
    K = oku('ema'); S = pd.read_pickle(f'{o.VER}/k_{u}_sma.pkl') if u != 'u3b' and '--eski' not in sys.argv else None; KS = oku('sma') if S is not None else None
    with ProcessPoolExecutor(NP, mp_context=mp.get_context('fork')) as ex: DN = {t: (g, s) for t, g, s in ex.map(_don, sorted(D.keys() - {'SPY', 'QQQ'}), chunksize=8)}
    E21 = {t: oe.ema(d.Close, 21).to_numpy() for t, d in D.items()}; fz = lambda g: GI[g] % 3
    # EMA9 dönüşü bayrağı (son 5 gün) ve sektör ETF kapısı
    don5 = np.array([bool((lambda x: ((x > g - pd.Timedelta(days=15)) & (x <= g) & (x >= G[max(GI[g] - 5, 0)])).any())(DN[t][0])) for t, g in zip(K.t, K.gun)]); K['don5'] = don5
    SIC = pd.read_csv(o.HER + 'sektor_sic.csv.gz').set_index('t').sic if u == 'u0' else pd.read_pickle(o.VER + '/sic.pkl'); ET = {t: sic_etf(SIC.get(t)) for t in K.t.unique()}; alt = {e: (EK[e].Close < oe.ema(EK[e].Close, 50)) for e in set(ET.values()) - {None}}
    K['sek_alt'] = [bool(alt[ET[t]].get(g, False)) if ET[t] else False for t, g in zip(K.t, K.gun)]
    print(u, 'kurulum', len(K), 'don5 payı', round(K.don5.mean(), 3), 'sektörü EMA50 altında payı', round(K.sek_alt.mean(), 3), 'SIC bilinen', round(np.mean([v is not None for v in ET.values()]), 2), 'EMA/SMA kapı farklı gün payı 2010+', round((DUR != DURE)[G >= '2010'].mean(), 3), flush=True)
    # 1b: bütün EMA9 dönüşleri (ema9.py'nin evren ve lider şartından geçmiş sinyaller)
    U = pd.read_pickle(f'{o.VER}/sin_{u}.pkl'); U = U[(U.gun >= BAS) & U.gun.isin(G)]; EB = pd.DataFrame([kurul(t, g, st, fz(g), m, 2 * 10 ** 8 + i) for i, (t, g, st, m) in enumerate(zip(U.t, U.gun, U.stop, U.m63))])
    # 1c: canlı AL sonrası 20 işlem günü içinde, taramaya denk gelen ilk dönüş
    IK = []
    for f in range(3):
        for r in K[(K.faz == f) & (K.dur != 'kapali')].itertuples():
            g, s = DN[r.t]; i = GI[r.gun]; w = [(q, z) for q, z in zip(g, s) if r.gun < q <= G[min(i + 20, len(G) - 1)] and fz(q) == f]
            if w: IK.append(kurul(r.t, w[0][0], w[0][1], f, r.hk, 0) | dict(form=r.form))
    IK = pd.DataFrame(IK).sort_values('hk', ascending=False).drop_duplicates(['t', 'gun', 'faz']); IK['rid'] = np.arange(len(IK)) + 3 * 10 ** 8
    tum = pd.concat([K, EB, IK]); OL = olaylar(tum); OS = olaylar(KS, 'sma') if KS is not None else None
    if OS is not None: OL = pd.concat([OL, OS])
    OL = {L: OL[OL.sec == L].drop(columns='sec').set_index('rid') for L in CK}
    KP = {t: D[t].Close.to_dict() for t in tum.t.unique()}; W = {}
    def ekle(ad, L, f, Y, key='hk', dur='dur', cik=None):
        T = sec(Y[Y.faz == f], L, key, dur).join(OL[L], on='rid', how='inner'); T['sira'] = T.groupby('gun').cumcount(); T['side'] = 1; T['risk'] = '0.01' if L == '2h' else np.where(T.dur == 'normal', '0.02', '0.01'); W[ad, L, f] = cik(T) if cik else T; return T
    for L in CK:
        for f in range(3):
            B = ekle('taban', L, f, K); ekle('1b yalnız EMA9 dönüşü', L, f, EB); ekle('1c-i kırılım yerine ilk EMA9 dönüşü', L, f, IK); ekle('1c-ii kırılım + ikinci giriş', L, f, pd.concat([K, IK]))
            ekle('1d yalnız EMA9 dönüşü olan kırılım', L, f, K[K.don5]); ekle('1e EMA9 dönüşü olan öne', L, f, K.assign(hx=K.hk + 1000 * K.don5), 'hx'); ekle('3a SPY kapısı EMA', L, f, K, dur='dure'); ekle('3b hacim EMA', L, f, K, 'hke')
            if KS is not None: ekle('3c hisse ortalaması SMA', L, f, KS)
            ekle('F2 sektörü EMA50 altındaysa AL yok', L, f, K[~K.sek_alt]); ekle('F3 1R sonrası EMA21 altı çıkış', L, f, K, cik=ema21_cik)
            # F4: seçilen ve stop olan işlemden sonra 10 gün içinde tarama gününe denk gelen ilk dönüş
            R = []
            for r in B[B.stoplu].itertuples():
                g, s = DN[r.t]; i = GI[r.cikis_t]; w = [(q, z) for q, z in zip(g, s) if r.cikis_t < q <= G[min(i + 10, len(G) - 1)] and fz(q) == f]
                if w: R.append(kurul(r.t, w[0][0], w[0][1], f, r.k_, 0))
            R = pd.DataFrame(R).drop_duplicates(['t', 'gun']); R['rid'] = np.arange(len(R)) + 4 * 10 ** 8 + 10 ** 6 * f; q = pd.DataFrame([x for t, g in R.groupby('t') for x in PM.olay((t, D[t], g.to_dict('records'), {L: CK[L]}))]); q = bitir(q, R)
            z = OL[L]; OL[L] = pd.concat([z, q.drop(columns='sec').set_index('rid')]); ekle('F4 stop sonrası EMA9 dönüşünde yeniden al', L, f, pd.concat([K, R])); OL[L] = z
    # 2: açığa satışla birlikte
    import kisa_etf as KE
    ks = KE.uret(KE.ETF).assign(risk='0.005', odunc=.01, sira=99); hs = pd.read_pickle(f'{o.VER}/ks_{u}{oe.EKAD}.pkl'); hs = hs.sort_values(['gun', 'rs'], ascending=[True, False]); hs = hs[hs.groupby('gun').cumcount() < 3].assign(risk='0.005', odunc=.03, sira=99)
    KP |= {t: D[t].Close.to_dict() for t in set(hs.t) - KP.keys()} | {t: EK[t].Close.to_dict() for t in KE.ETF}
    for L in CK:
        for f in range(3):
            for ad, x in (('2 + ETF açığa satış', ks), ('2 + hisse açığa satış', hs)): W[ad, L, f] = pd.concat([W['taban', L, f], x[(x.gun >= BAS)]])
    J = [(ad, L, f, T, m) for (ad, L, f), T in W.items() for m in ('0.002', '0.004')]
    with ProcessPoolExecutor(NP, mp_context=mp.get_context('fork')) as ex: Z = {(a, L, f, m): (c, n, atl) for a, L, f, m, c, n, atl in ex.map(_pf, J, chunksize=2)}
    ay = lambda ad, L, m='0.002': pd.concat([oe.aylik(Z[ad, L, f, m][0]) for f in range(3)], axis=1).mean(axis=1); s = SPY.Close; out = []
    for L in CK:
        for ad in dict.fromkeys(k[0] for k in W):
            for p, (a, z) in PEN.items():
                if ad.startswith('3c') and p == '1996-09': continue
                x = [oe.ist(Z[ad, L, f, '0.002'][0], a, z) for f in range(3)]; x2 = [oe.ist(Z[ad, L, f, '0.004'][0], a, z)[0] for f in range(3)]; fk = (ay(ad, L) - ay('taban', L)).loc[a:z]; dg = '2a' if L == '2h' else '2h'
                out.append(dict(L=L, ad=ad, donem=p, **{f'f{f}': x[f][0] for f in range(3)}, ort=np.mean([v[0] for v in x]), dd=min(v[1] for v in x), t=oe.nwt(fk) if ad != 'taban' else np.nan, ort_2x=np.mean(x2), art45=np.mean([oe.art45(Z[ad, L, f, '0.004'][0], a, z) for f in range(3)]),
                                kor_diger=ay(ad, L).loc[a:z].corr(ay('taban', dg).loc[a:z]), kor_ayni=ay(ad, L).loc[a:z].corr(ay('taban', L).loc[a:z]), n=np.mean([((W[ad, L, f].gun >= a) & (W[ad, L, f].gun <= z)).sum() for f in range(3)])))
    R = pd.DataFrame(out); R.insert(0, 'evren', u); R.round(3).to_csv(f"{os.path.dirname(YOL)}/sonuc/canli_{u}{'_eski' if '--eski' in sys.argv else ''}{oe.EKAD}{TK.EK}.csv", index=False); pd.to_pickle({k: v[0] for k, v in Z.items()}, f"{o.VER}/z_{u}{'_eski' if '--eski' in sys.argv else ''}{oe.EKAD}{TK.EK}.pkl")
    pd.set_option('display.width', 250); print({p: tuple(round(float(v), 1) for v in oe.ist(s, *z)) for p, z in PEN.items()}, 'SPY')
    for p in PEN: print(p); print(R[R.donem == p].drop(columns=['evren', 'donem']).round(2).to_string(index=False))
