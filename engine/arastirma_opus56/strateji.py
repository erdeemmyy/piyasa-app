"""2. ve 3. bölüm: yazının A (sıkışma kırılımı), B (çiftler), D (bilanço sonrası) stratejileri tek başına ve masa olarak; doğrulama kapıları (ON_KAYIT.md).
Eğriler getiri endeksidir (istatistik, float); hesap bakiyesi değildir. Çıktı: sonuc_strateji.json"""
import json, time, itertools, concurrent.futures as cf, multiprocessing as mp
from ortak import *
import hazirla as HZ
G = {}; NK, NR = 200, 100


def pr(sec, h, faz, N, mal=.002):
    SA.MALIYET = mal; return SA.portfoy(sec, G['C'], G['O'], G['gun'], h, faz, N)
def sec_yap(S, faz, N, kap=None):
    o = {}
    for g in G['gun'][faz::3]:
        if kap is not None and not kap.get(g, False): continue
        s = S.get(g)
        if s: o[g] = s[:N]
    return o
def uc(S, h, kap=None, mal=.002, N=3): return ort([pr(sec_yap(S, f, N, kap), h, f, N, mal) for f in (0, 1, 2)])
def yer(a):
    ad, h, k = a; return a, uc(G['S'][ad], h, kaydir(G['K'][ad], k).to_dict())
def rast(r):
    S = {}; E = G['Ev']; rng = np.random.default_rng(9000 + r)
    for i, g in enumerate(G['gun']):
        c = np.flatnonzero(E[i])
        if len(c): S[g] = [G['Ta'][j] for j in rng.choice(c, min(3, len(c)), replace=False)]
    return uc(S, 5), uc(S, 5, mal=.004)


def adf(e):
    d = np.diff(e); y = d[1:]; X = np.c_[e[1:-1], d[:-1]]; b, *_ = np.linalg.lstsq(X, y, rcond=None); u = y - X @ b; s2 = u @ u / (len(y) - 2)
    return b[0] / np.sqrt(s2 * np.linalg.inv(X.T @ X)[0, 0])


def cift(D1, ciftler, kap, yo, mal=.002):
    """Dönüş: günlük getiri (10 yuva × %10 brüt), işlem listesi (net getiri = çift brüt tutarına göre)."""
    isl = []; fold = uygun = 0
    for a, b in ciftler:
        m = pd.concat([D1[a][['Open', 'Close']], D1[b][['Open', 'Close']]], axis=1, keys=['a', 'b']).dropna(); m = m[(m > 0).all(axis=1)]
        ix = m.index; la, lb = np.log(m['a'].Close.to_numpy()), np.log(m['b'].Close.to_numpy()); oa, ob, ca, cb = m['a'].Open.to_numpy(), m['b'].Open.to_numpy(), m['a'].Close.to_numpy(), m['b'].Close.to_numpy()
        cur = 0
        while cur + 235 <= len(ix):
            tr = slice(cur, cur + 180); t0, t1 = cur + 190, cur + 235; cur += 45; fold += 1
            be, al = np.polyfit(lb[tr], la[tr], 1)
            if be <= 0: continue
            e = la[tr] - al - be * lb[tr]; fi = np.polyfit(e[:-1], np.diff(e), 1)[0]
            if fi >= 0 or adf(e) > -3.37 or np.log(2) / -np.log(max(1 + fi, 1e-9)) >= yo: continue
            uygun += 1; z = (la - al - be * lb) / e.std(ddof=2); i = t0; wa, wb = 1 / (1 + be), be / (1 + be)
            while i < t1 - 1:
                if abs(z[i]) < 2.2 or abs(z[i]) > 4: i += 1; continue
                y = -np.sign(z[i]); g = i + 1; j = g
                while j < min(g + 4, len(ix) - 2) and z[j] * z[i] > 0 and abs(z[j]) <= 4: j += 1
                c = j + 1                                          # çıkış açılışı
                if c >= len(ix): break
                yol = [y * (wa * (ca[q] / oa[g] - 1) - wb * (cb[q] / ob[g] - 1)) for q in range(g, c)] + [y * (wa * (oa[c] / oa[g] - 1) - wb * (ob[c] / ob[g] - 1))]
                gr = np.diff(np.r_[0, yol]); gr[0] -= mal / 2; gr[-1] -= mal / 2
                isl.append(dict(a=a, b=b, sinyal=ix[i], net=yol[-1] - mal, brut=yol[-1], gunler=ix[g:c + 1], gr=gr)); i = c
    isl.sort(key=lambda x: x['sinyal']); return isl, fold, uygun


def cift_egri(isl, gun, kap=None):
    r = pd.Series(0.0, index=gun); ac = []
    for x in isl:
        if kap is not None and not bool(kap.asof(x['sinyal'])): continue
        ac = [q for q in ac if q > x['sinyal']]
        if len(ac) >= 10: continue
        ac.append(x['gunler'][-1]); r = r.add(pd.Series(.1 * x['gr'], index=x['gunler']), fill_value=0)
    return (1 + r.reindex(gun).fillna(0)).cumprod()


def aykt(v, g):
    m = pd.Series(np.asarray(v), index=pd.DatetimeIndex(g)).groupby(pd.DatetimeIndex(g).to_period('M')).mean(); return PM.nwt(m)
def farkt(ac, ka):
    """Welch t, ay ortalamalarıyla (aynı aydaki işlemler tek gözlem)."""
    f = lambda q: pd.Series([x for _, x in q], index=pd.DatetimeIndex([g for g, _ in q]).to_period('M')).groupby(level=0).mean() if q else pd.Series(dtype=float)
    a, b = f(ac), f(ka)
    return round(float((a.mean() - b.mean()) / np.sqrt(a.var() / len(a) + b.var() / len(b))), 2) if len(a) > 5 and len(b) > 5 else None
def pencere(cv, p):
    c = cv[(cv.index >= p[0]) & (cv.index <= p[1])].to_numpy(); q = [c[i + 45] / c[i] - 1 for i in range(0, len(c) - 45, 45)]; return round(100 * float(np.mean([x > 0 for x in q])))


if __name__ == '__main__':
    t0 = time.time(); V = pickle.load(open(os.path.join(WK, 'veri.pkl'), 'rb')); D, T, D1 = V['D'], V['T'], V['D1']; spy = D1['SPY']; gun = spy.index
    C, O, DV, E = SA.panel(D, T, gun, V['R'], V['uye']); E = E & (np.arange(len(gun))[:, None] >= gun.searchsorted(pd.Timestamp('1996-01-02')))
    P = lambda s: pd.DataFrame({t: D[t][s] for t in T}).reindex(gun)
    H, L, Vo = P('High'), P('Low'), P('Volume'); X = durumlar(D1)
    rv = np.log(C).diff().rolling(10).std(); sik = sum((rv <= rv.shift(k)).astype('int16') for k in range(30))   # kaç değer bugünden büyük/eşit (kendisi dahil)
    sik = (sik >= 26) & rv.shift(29).notna()                                   # yüzdelik ≤ %15: 30 değerin en çok 4'ü bugünden küçük
    sik5 = sik.shift(1).rolling(5).max() > 0; pc = C.shift(1)
    TR = pd.DataFrame(np.maximum(H - L, np.maximum((H - pc).abs(), (L - pc).abs())), index=gun, columns=T); ho = Vo / Vo.shift(1).rolling(20).mean()
    A = sik5 & (C > H.shift(1).rolling(10).max()) & (TR > TR.rolling(14).mean().shift(1)) & (ho > 1.3) & E
    ea = pd.DataFrame(np.nan, index=gun, columns=T); av = ea.to_numpy().copy(); ci = {t: j for j, t in enumerate(T)}; Cn = C.to_numpy()
    for t, gl in pickle.load(open(os.path.join(WK, 'bilanco.pkl'), 'rb')).items():
        for g in gl:
            if t not in ci: break
            i = gun.searchsorted(pd.Timestamp(g)); j = ci[t]
            if i < 1 or i + 2 >= len(gun) or not Cn[i - 1, j] > 0 or not np.isfinite(Cn[i + 1, j]): continue
            x = Cn[i + 1, j] / Cn[i - 1, j] - 1
            if x >= .05: av[i + 1:i + 4, j] = x                 # karar i+1..i+3 kapanışında, alım i+2..i+4 açılışında
    ea = pd.DataFrame(av, index=gun, columns=T).where(E)
    def liste(S, m):
        s = S.where(m); o = {}
        for g, r in zip(gun, s.to_numpy()):
            q = np.flatnonzero(np.isfinite(r))
            if len(q): o[g] = [T[j] for j in q[np.argsort(-r[q], kind='stable')][:3]]
        return o
    G.update(C=C, O=O, gun=gun, Ev=E.to_numpy(), Ta=np.array(T), S={'A': liste(ho, A), 'D': liste(ea, ea.notna())}, K={'A': X.G1, 'D': X.VOL})
    print('sinyal', {k: len(v) for k, v in G['S'].items()}, 'A hisse-gün', int(A.sum().sum()), 'sn', round(time.time() - t0), flush=True)
    KAY = [int(x) for x in np.random.default_rng(57).integers(250, len(gun) - 250, NK)]
    with cf.ProcessPoolExecutor(4, mp_context=mp.get_context('fork')) as ex:
        fy = ex.map(yer, [(a, 5, k) for a in 'AD' for k in KAY], chunksize=5); fr = ex.map(rast, range(NR), chunksize=4); YR = {r[0]: r[1] for r in fy}; RS = list(fr)
    print('kaydırma+rastgele sn', round(time.time() - t0), flush=True)
    EW = SA.esit(C, E); sp = spy.Close; out = dict(spy=dict(ana=ist(sp, ANA), eski=ist(sp, ESKI)), esit=dict(ana=ist(EW, ANA), eski=ist(EW, ESKI)), strateji={}); EG = {}
    F5, F10 = SA.ileri(C, O, 5), SA.ileri(C, O, 10)
    for ad, m in (('A', A), ('D', ea.notna())):
        S, K = G['S'][ad], G['K'][ad]; o = {}
        for n, kw in (('kapisiz', {}), ('kapili', dict(kap=K.to_dict())), ('kapisiz_2x', dict(mal=.004)), ('kapili_2x', dict(kap=K.to_dict(), mal=.004))):
            EG[ad + '_' + n] = cv = uc(S, 5, **kw); o[n] = dict(ana=ist(cv, ANA), eski=ist(cv, ESKI), t_spy=ayt(cv, sp, ANA))
        cv = uc(S, 10); o['tut10_kapisiz'] = dict(ana=ist(cv, ANA), eski=ist(cv, ESKI)); cv = uc(S, 10, K.to_dict()); o['tut10_kapili'] = dict(ana=ist(cv, ANA), eski=ist(cv, ESKI))
        ps = [ist(YR[(ad, 5, k)], ANA)[0] for k in KAY]; o['kaydirma'] = dict(medyan=round(float(np.median(ps)), 1), iyi=int(sum(o['kapili']['ana'][0] > x for x in ps)), n=NK)
        rr = [ist(x[0], ANA)[0] for x in RS]; o['rastgele'] = dict(medyan=round(float(np.median(rr)), 1), kapisiz_iyi=int(sum(o['kapisiz']['ana'][0] > x for x in rr)), n=NR)
        olay = {}
        for p, (a, z) in dict(ana=ANA, eski=ESKI).items():
            g_ = gun[(gun >= a) & (gun <= z)]; f = F5.loc[g_]; ms = f.where(m.loc[g_]).mean(axis=1); fark = (ms - f.where(E.loc[g_]).mean(axis=1)).dropna(); ms = ms.dropna(); k = K.reindex(ms.index).astype(bool)
            olay[p] = dict(hisse_gun=int(m.loc[g_].sum().sum()), ham_yuzde=round(100 * ms.mean(), 3), esitten_fark=round(100 * fark.mean(), 3), t_fark=aykt(fark, fark.index), acik=round(100 * ms[k].mean(), 3), kapali=round(100 * ms[~k].mean(), 3),
                           t_acik_kapali=farkt(list(ms[k].items()), list(ms[~k].items())), fark_acik=round(100 * fark[k].mean(), 3), fark_kapali=round(100 * fark[~k].mean(), 3), t_fark_acik_kapali=farkt(list(fark[k].items()), list(fark[~k].items())),
                           durum={d: round(100 * float(ms[X.durum.reindex(ms.index) == d].mean()), 3) for d in ('QUIET', 'VOL', 'CHOP')})
        o['olay_5g'] = olay; out['strateji'][ad] = o; print(ad, json.dumps(o, ensure_ascii=False), flush=True)
    btc = D1['BTC-USD'].index; o = {}
    for ad, cf_, tak, per in (('B_sektor', list(itertools.combinations(HZ.SEK, 2)), gun, dict(ana=ANA, eski=ESKI)), ('B_kripto', [(x, 'BTC-USD') for x in HZ.KR[1:]], btc, dict(ana=ANA))):
        for yo in (3, 10):
            isl, fo, uy = cift(D1, cf_, None, yo); i2 = cift(D1, cf_, None, yo, .004)[0]; o = dict(pencere=fo, uygun=uy, islem=len(isl))
            for p, (a, z) in per.items():
                q = [x for x in isl if a <= str(x['sinyal'].date()) <= z]
                if len(q) < 10: o[p] = dict(islem=len(q)); continue
                k = [bool(X.CHOP.asof(x['sinyal'])) for x in q]; ac = [(x['sinyal'], x['net']) for x, y in zip(q, k) if y]; ka = [(x['sinyal'], x['net']) for x, y in zip(q, k) if not y]
                o[p] = dict(islem=len(q), brut=round(100 * np.mean([x['brut'] for x in q]), 3), net=round(100 * np.mean([x['net'] for x in q]), 3), t_net=aykt([x['net'] for x in q], [x['sinyal'] for x in q]), kazanan=round(100 * np.mean([x['net'] > 0 for x in q])),
                            chop=[len(ac), round(100 * np.mean([y for _, y in ac]), 3) if ac else None], diger=[len(ka), round(100 * np.mean([y for _, y in ka]), 3) if ka else None], t_chop_diger=farkt(ac, ka))
            for n, kp, il in (('kapisiz', None, isl), ('kapili', X.CHOP, isl), ('kapisiz_2x', None, i2), ('kapili_2x', X.CHOP, i2)):
                cv = cift_egri(il, tak, kp); o[n] = {p: ist(cv, q) for p, q in per.items()}
                if yo == 3: EG[ad + '_' + n] = cv
            if yo == 3 and len(isl):
                ps = [ist(cift_egri(isl, tak, kaydir(X.CHOP, k)), ANA)[0] for k in KAY]; o['kaydirma'] = dict(medyan=round(float(np.median(ps)), 2), iyi=int(sum(o['kapili']['ana'][0] > x for x in ps)), n=NK)
            out['strateji'][f'{ad}_yo{yo}'] = o; print(ad, yo, json.dumps(o, ensure_ascii=False), 'sn', round(time.time() - t0), flush=True)
    # masa: A, B, D; günlük ağırlık dünkü durum ve sağlıkla
    gr = pd.DataFrame({k: EG[k + '_kapisiz'].reindex(gun).ffill().pct_change() for k in ('A', 'B_sektor', 'D')}).fillna(0); izin = pd.DataFrame({'A': X.G1, 'B_sektor': X.CHOP, 'D': X.VOL}).astype(float)
    kis = gr.rolling(21).mean(); uz = gr[gr.index >= '1996'].expanding(250).mean().reindex(gun); hr = kis / uz; sg = (hr >= .8) * .5 + (hr >= .4) * .5; sg = sg.where(uz > 0, 0.0).where(uz.notna(), 1.0)
    out['masa'] = {}
    for n, w in (('sabit', izin * 0 + .35), ('durum', izin * .35), ('saglik', sg * .35), ('durum+saglik', izin * sg * .35)):
        cv = (1 + (w.shift(1) * gr).sum(axis=1)).cumprod(); EG['masa_' + n] = cv; out['masa'][n] = dict(ana=ist(cv, ANA), eski=ist(cv, ESKI), ort_agirlik=round(float(w[w.index >= '2010'].sum(axis=1).mean()), 2))
    print('masa', out['masa'], flush=True)
    CE_ = pickle.load(open(os.path.join(WK, 'egriler_canli.pkl'), 'rb'))
    for l in ('2h', '2a'):
        for n, a in (('kapisiz', 'canli'), ('kapisiz_2x', 'canli_2x')): EG[f'canli_{l}_{n}'] = ort([CE_[(f, l, a, 0)] for f in (0, 1, 2)])
    AD = ['A', 'B_sektor', 'D', 'canli_2h', 'canli_2a']; kr = pd.DataFrame({k: EG[k + '_kapisiz'].reindex(gun).ffill().pct_change() for k in AD} | {'SPY': sp.pct_change()}); kr = kr[kr.index >= '2010'].corr().round(2)
    kapi = {k: dict(pencere_arti=pencere(EG[k + '_kapisiz'], ANA), iki_kat_maliyet=ist(EG[k + '_kapisiz_2x'], ANA)[0], en_yuksek_iliski=float(kr.loc[k, [x for x in AD if x != k]].max())) for k in AD}
    kapi['SPY'] = dict(pencere_arti=pencere(sp, ANA)); kapi['EŞİT'] = dict(pencere_arti=pencere(EW, ANA))
    rp = [(pencere(a, ANA), ist(b, ANA)[0], ist(a, ANA)[0]) for a, b in RS]
    kapi['rastgele_100'] = dict(pencere70=sum(x[0] >= 70 for x in rp), iki_kat_arti=sum(x[1] > 0 for x in rp), ikisi=sum(x[0] >= 70 and x[1] > 0 for x in rp), pencere_medyan=float(np.median([x[0] for x in rp])), pencere60=sum(x[0] >= 60 for x in rp))
    out['kapilar'] = kapi; out['iliski'] = kr.to_dict(); print(json.dumps(kapi, ensure_ascii=False, default=float)); print(kr)
    json.dump(out, open(os.path.join(BU, 'sonuc_strateji.json'), 'w'), ensure_ascii=False, indent=1, default=float); print('sn', round(time.time() - t0))
