"""B ve C bölümü (PLAN.md): trend çizgisi kırılımı + rekor hacim, başlangıç seviyesine geri dönüş; P1/P2 genişlik kapısı.
Kullanım: python3 kurulum.py <kol/motor-abd engine/sinama_abd klasörü (gunluk_1989.pkl dahil)>. Çıktı: sonuc_kurulum.json"""
import concurrent.futures as cf, json, os, sys, time, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); HERE = os.path.dirname(os.path.abspath(__file__)); SA = os.path.abspath(sys.argv[1]); sys.path[:0] = [SA, os.path.dirname(SA)]
import kacan2_sinama as K2, portfoy_mtm as PM, trade_engine as TE
SUT = ['t', 'gun', 'kaynak', 'hk', 'dur', 'tp', 'rid']
TW = ['TW1 kırılım + rekor hacim', 'TW2 TW1 + 200g üstü', 'TW3 TW2 + yukarı rekor hacim']
RT = ['RT1 seviyeye dönüş', 'RT2 RT1 + hacim', 'RT3 RT1 + rekor hacim']


def roundtrip(C, s200):
    """Her gün için: 2,5 katına çıkmış yükselişin başladığı B seviyesinin (yalnız geçmiş veriyle) yeniden ilk kez aşılması."""
    n = len(C); out = np.zeros(n, bool)
    for j in np.flatnonzero((C < s200) & (np.r_[False, C[1:] > C[:-1]])):
        a = max(0, j - 504); p = a + int(np.argmax(C[a:j + 1]))
        if j - p < 40 or C[p] < C[j] * 1.2: continue
        q = np.flatnonzero(C[max(0, p - 504):p] <= C[p] / 2.5)
        if not len(q): continue
        s = max(0, p - 504) + int(q[-1]); B = C[max(0, s - 60):s + 1].max()
        out[j] = C[j] > B and C[j - 1] <= B and C[max(p, j - 40):j].min() < B
    return out


def hisse(a):
    t, d, spy = a; dd = TE.ind(d); C, V = dd.Close, dd.Volume; s200 = C.rolling(200).mean(); n = len(dd); v = V.to_numpy(float); c = C.to_numpy()
    rek = (V > V.shift(1).rolling(252, min_periods=200).max()) & (V > 0); rek20 = rek.rolling(20, min_periods=1).max() > 0
    yuk20 = (rek & (C > C.shift())).rolling(20, min_periods=1).max() > 0
    x = pd.concat([C.pct_change(), spy.pct_change()], axis=1).dropna(); x.columns = ['h', 'm']
    beta = (x.h.rolling(252, min_periods=120).cov(x.m) / x.m.rolling(252, min_periods=120).var()).reindex(dd.index); atrp = dd.ATR / C * 100
    Z = pd.DataFrame(dict(gun=dd.index, t=t, j=np.arange(n), hk=(V / V.rolling(20).mean().shift(1)).to_numpy(), rek20=rek20.to_numpy(), yuk20=yuk20.to_numpy(), alt200=(C < s200).to_numpy(),
                          ev=((atrp >= 2) & ((beta >= 1) | (atrp >= 3.5))).to_numpy(), rt=roundtrip(c, s200.to_numpy()), **{f'r{h}': np.r_[c[h:] / c[:-h] - 1, np.full(h, np.nan)] if n > h else np.nan for h in (20, 60)}))
    return Z[(Z.gun >= '1993-01-01') & (Z.j >= 300) & (Z.j < n - 1)]


def olay_olc(Z, m, T):
    y = Z[m]; o = dict(n=int(len(y)), hisse=int(y.t.nunique()))
    for h in (20, 60):
        e = y[f'x{h}'].dropna(); g = y.gun[e.index]; ay = e.groupby(g.dt.to_period('M')).mean()
        o[f'{h}g'] = dict(fark_puan=round(100 * float(e.mean()), 2), medyan_fark=round(100 * float(e.median()), 2), t=PM.nwt(ay), **{d: round(100 * float(e[q].mean()), 2) for d, q in (('1993-2009', g < '2010'), ('2010-2026', g >= '2010')) if q.any()})
    return o


def kos(a):
    ad, L_, Y, rf = a; S = PM.sec_hafta(Y) if L_ == '2h' else PM.sec_ay(Y); T_ = S.merge(G['OK'][G['OK'].sec == K2.LKEY[L_]].drop(columns=['sec']), on='rid'); T_['sira'] = T_.groupby('gun').cumcount()
    cv, df, atl = PM.portfoy(T_, (lambda k: 0.01 if L_ == '2h' else 0.02) if rf is None else rf_p1(L_), G['kapan'], 0.002, True, G['irx'], G['gunler'])
    y = [p for p in df if p['kaynak'] == 'yeni']; return ad, L_, cv, dict(islem=len(df), yeni=len(y), yeni_zararda=sum(p['kar'] < 0 for p in y))


def rf_p1(L_):  # yayındaki risk: 2h %1, 2a normal %2 / acik %1; P1 ile açılan günlerde ('p1') ikisi de yarım
    return lambda k: {'2h': {'p1': 0.005}, '2a': {'normal': 0.02}}[L_].get(k['dur'], 0.01)


G = {}
if __name__ == '__main__':
    t0 = time.time(); D = pd.read_pickle(os.path.join(SA, 'gunluk_1989.pkl')); spy = D['SPY'].Close; gunler = D['SPY'].index; T = [t for t in D if t != 'SPY']
    with cf.ProcessPoolExecutor(4) as ex: Z = pd.concat(ex.map(hisse, [(t, D[t], spy) for t in T], chunksize=8), ignore_index=True)
    Z = Z[Z.ev].reset_index(drop=True); print('satır', len(Z), round(time.time() - t0), flush=True)
    for h in (20, 60): Z[f'x{h}'] = Z[f'r{h}'] - Z.groupby('gun')[f'r{h}'].transform('mean')
    dur = pd.Series(np.where(spy > spy.rolling(200).mean(), 'normal', np.where(spy > spy.rolling(50).mean(), 'acik', 'kapali')), index=gunler)
    faz0 = set(gunler[0::3]); Z['dur'] = Z.gun.map(dur); Z['tp'] = Z.gun.map(pd.Series(np.arange(len(gunler)), index=gunler)); Z['kaynak'] = 'yeni'; Z['rid'] = np.arange(len(Z)) + 10 ** 7; Z['hk'] = Z.hk.fillna(0)
    X = pd.read_csv(os.path.join(SA, 'islemler_tsaday.csv.gz'), parse_dates=['gun'], usecols=['t', 'gun', 'kaynak']); X = X[X.kaynak == 'Düşen trend çizgisi · kırılım'].drop_duplicates(['t', 'gun'])
    Z['kir'] = pd.MultiIndex.from_frame(Z[['t', 'gun']]).isin(pd.MultiIndex.from_frame(X[['t', 'gun']]))
    M = {'(karşılaştırma) kırılım, rekor hacimsiz': Z.kir & ~Z.rek20, TW[0]: Z.kir & Z.rek20, TW[1]: Z.kir & Z.rek20 & ~Z.alt200, TW[2]: Z.kir & Z.yuk20 & ~Z.alt200,
         '(karşılaştırma) SMA200 altı': Z.alt200, RT[0]: Z.rt, RT[1]: Z.rt & (Z.hk > 1.3), RT[2]: Z.rt & Z.rek20}
    out = dict(kirilim_eslesen=[int(Z.kir.sum()), len(X)], olay={a: olay_olc(Z, m, a) for a, m in M.items()})
    for a, o in out['olay'].items(): print(a, json.dumps(o, ensure_ascii=False), flush=True)
    # portföy: C'de her gün oluşan sinyaller de alınır; günlük sinyal, tarama günü şartı canlı tabanla aynı olsun diye faz 0'a taşınmaz (olay günü = sinyal günü)
    rng = np.random.default_rng(41); ay = Z.gun.dt.to_period('M'); sets = {}
    for a in TW + RT:
        m = M[a]; hv = (Z.kir & ~Z.rek20) if a in TW else (Z.alt200 & ~Z.rt); sets[a] = Z.index[m]; say = ay[m].value_counts(); gr = {k: v.to_numpy() for k, v in pd.Series(np.flatnonzero(hv)).groupby(ay[hv].to_numpy())}
        for r in range(3): sets[f'plasebo{r} {a}'] = np.concatenate([rng.choice(gr[k], min(s, len(gr[k])), replace=False) for k, s in say.items() if k in gr])
    Pg = Z.loc[np.unique(np.concatenate(list(sets.values())))]; CH = pd.read_csv(os.path.join(SA, 'canli_havuz.csv.gz'), parse_dates=['gun']); CH = CH[CH.t.isin(D)].reset_index(drop=True); CH['rid'] = CH.index
    with cf.ProcessPoolExecutor(4) as ex:
        oy = [r for L in ex.map(K2.kurulum, [(t, D[t], g[['rid', 'gun', 'j']].to_dict('records')) for t, g in Pg.groupby('t')], chunksize=4) for r in L]
        oc = pd.DataFrame([r for L in ex.map(PM.olay, [(t, D[t], g.to_dict('records'), K2.CKS) for t, g in CH.groupby('t')], chunksize=4) for r in L])
    oc = oc[oc.neden.isna()].drop(columns='neden').merge(CH[['rid', 'stop']], on='rid'); G['OK'] = pd.concat([oc, pd.DataFrame(oy).drop(columns=['entry', 't1', 't2'])], ignore_index=True)
    hv = pd.read_csv(os.path.join(SA, 'hedge_veri.csv.gz'), parse_dates=['Date']).set_index('Date')
    G.update(kapan={t: D[t].Close.to_dict() for t in set(CH.t) | set(Pg.t)}, irx=hv['^IRX'].dropna().reindex(gunler).ffill().shift(1).to_dict(), gunler=gunler)
    C0 = CH[SUT]; b = pd.read_csv(os.path.join(HERE, 'genislik.csv.gz'), parse_dates=['Date']).set_index('Date').b.reindex(gunler)
    s3 = ((b > 35) & (b.shift() <= 35) & (b.rolling(20).min() < 25)); acan = s3.rolling(20, min_periods=1).max() > 0; kap = (dur == 'kapali').to_numpy()
    def ac(pen):
        q = C0.copy(); g = set(gunler[pen & kap]); q.loc[q.gun.isin(g) & (q.dur == 'kapali'), 'dur'] = 'p1'; return q
    Js = [('taban', C0), ('P1 genişlik dönüşünde AL aç', ac(acan.to_numpy())), ('P2 b>84 iken AL yok', C0[~C0.gun.isin(set(gunler[(b > 84).to_numpy()]))])]
    hedef = int((acan.to_numpy() & kap).sum()); bas = np.flatnonzero(kap)
    for r in range(3):
        pen = np.zeros(len(gunler), bool)
        while (pen & kap).sum() < hedef: i = rng.choice(bas); pen[i:i + 20] = True
        Js.append((f'plasebo{r} P1', ac(pen)))
    zr = Z[['t', 'gun', 'rek20']]; q = C0.merge(zr, on=['t', 'gun'], how='left'); q['hk'] = q.hk + 1e6 * q.rek20.fillna(False).astype(float); Js.append(('L1 rekor hacim öne', q[SUT])); out['L1_pay'] = round(float(q.rek20.fillna(False).astype(float).mean()), 3)
    Js += [(f'{a} · ek', pd.concat([C0, Z.loc[s, SUT]], ignore_index=True)) for a, s in sets.items()]
    print('portföy koşusu', len(Js) * 2, round(time.time() - t0), 'P1 açılan gün', hedef, 'kapalı gün', int(kap.sum()), flush=True); out['P1_gun'] = [hedef, int(kap.sum())]
    import multiprocessing as mp
    with cf.ProcessPoolExecutor(4, mp_context=mp.get_context('fork')) as ex: R = list(ex.map(kos, [(a, L_, Y, 1) for a, Y in Js for L_ in ('2h', '2a')]))
    baz = {L_: cv for a, L_, cv, o in R if a == 'taban'}; out['portfoy'] = {f'{L_} · {a}': dict(**PM.rap(cv, None if a == 'taban' else baz[L_]), **o) for a, L_, cv, o in R}
    json.dump(out, open(os.path.join(HERE, 'sonuc_kurulum.json'), 'w'), ensure_ascii=False, indent=1, default=str)
    for a, o in sorted(out['portfoy'].items()): print(a, o['tum'], o['A_1993_2009'], o['B_2010_2026'], o['on_yil'], o.get('nw_t_fark'), o['islem'], o['yeni'], o['yeni_zararda'], flush=True)
    print('süre', round(time.time() - t0))
