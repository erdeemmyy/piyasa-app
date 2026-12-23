"""Kâr zinciri · 2. adım: trade'den çekilen kârın düzenlere göre dağıtılması (tanımlar ON_KAYIT.md).
Kullanım: python zincir.py VERI_KLASORU {biz|sp} CIKTI_KLASORU
Bütün aktarımlar ayın ilk işlem günü açılışında; tutarlar önceki kapanışa göre belirlenir. Getiri/istatistik hesabı olduğu için float; para defteri değildir."""
import os, sys, importlib.util, numpy as np, pandas as pd
from numba import njit
HERE = os.path.dirname(os.path.abspath(__file__)); PLAN = os.path.join(os.path.dirname(HERE), 'plan'); V, GRUP, CIK = os.path.abspath(sys.argv[1]), sys.argv[2], os.path.abspath(sys.argv[3])
sys.path.insert(0, PLAN); _s = importlib.util.spec_from_file_location('plan_sinama', os.path.join(PLAN, 'sinama.py')); S = importlib.util.module_from_spec(_s); _s.loader.exec_module(S); M, v = S.M, S.v
BIT = pd.Timestamp('2026-09-23'); MAL = .002; N = 20


@njit(cache=True)
def _zincir(C, O, hg, ay, puan, giris, cikis, sek, stop_o, hedef_o, bas, b1, son, TE, TC, X0, w, cek, sinir, geri, mal):
    """Çekirdek motor._sim ile aynı kararlar, gerçek para ve maliyet takibiyle. TE: trade özsermayesi (çekim sonrası), TC: o gün kapanışında çekilen kâr.
    X0: [çekirdek, altın, gümüş, agresif, SPY] başlangıç parası (b1 günü açılışta). w: çekilen trade kârının bu beş yere payı. cek: çekirdek kârı agresife.
    sinir: agresifin toplamdaki tavanı (0 yok). geri: tavanı aşanın çekirdeğe payı (kalan altın+gümüşe). O/C'nin son dört sütunu: GLD, SLV, agresif sepet, SPY."""
    D, KK = C.shape; K = KK - 4; val = np.zeros(K); B = np.zeros(K); tut = np.zeros(K, np.bool_); uye = np.zeros(K, np.bool_); stop = np.zeros(K); hedef = np.zeros(K)
    es, ea = np.zeros(K, np.bool_), np.zeros(K, np.bool_); y = np.zeros(4); cash = 0.0; ger = 0.0; zirve = 0.0; yari = mal / 2; hp = 0; out = np.zeros((D, 7)); den = False
    while hp < bas: hp += 1
    for d in range(hg[hp], son):
        fl = np.zeros(5)
        if d == b1: fl[:] = X0
        elif d > b1 and ay[d] != ay[d - 1]:
            p = d - 1; cek_d = val.sum() + cash; ag = y[2]; top = TE[p] + TC[p] + cek_d + y.sum(); fl[:] = TC[p] * w; kar = 0.0
            if cek and ger > zirve: kar = min(ger - zirve, cek_d); zirve += kar
            fl[0] -= kar; fl[3] += kar
            if sinir > 0:
                f = ag + fl[3] - sinir * top
                if f > 0: fl[3] -= f; fl[0] += f * geri; fl[1] += f * (1 - geri) / 2; fl[2] += f * (1 - geri) / 2
        if d > hg[bas]:
            for k in range(K):
                if val[k] > 0 and np.isfinite(O[d, k]) and np.isfinite(C[d - 1, k]): val[k] *= O[d, k] / C[d - 1, k]
            for k in range(K):
                if es[k] and tut[k]: g = val[k] * (1 - yari); cash += g; ger += g - B[k]; val[k] = 0.0; B[k] = 0.0; tut[k] = False
            hd = (cash + val.sum()) / N; na = 0
            for k in range(K):
                if ea[k]: na += 1
            if na > 0:
                x = min(hd, cash / na)
                for k in range(K):
                    if ea[k] and np.isfinite(O[d, k]): val[k] = x * (1 - yari); B[k] = x; cash -= x; tut[k] = True
        cash += fl[0]; n = 0
        for k in range(K):
            if tut[k]: n += 1
        if (den or d == b1) and n > 0:
            top = cash + val.sum(); bol = max(N / 2, n); hd = top / bol; f = 0.0
            for k in range(K):
                if tut[k]: f += abs(hd - val[k])
            m = f * yari; hd = (top - m) / bol; cash = top - m
            for k in range(K):
                if tut[k]:
                    if hd > val[k]: B[k] += (hd - val[k]) * (1 + yari)
                    elif val[k] > 0: z = 1 - hd / val[k]; ger += (val[k] - hd) * (1 - yari) - B[k] * z; B[k] *= 1 - z
                    val[k] = hd; cash -= hd
        if d > 0:
            for i in range(4): y[i] *= O[d, K + i] / C[d - 1, K + i]
        for i in range(4): y[i] += fl[i + 1] - abs(fl[i + 1]) * yari
        for i in range(4): y[i] *= C[d, K + i] / O[d, K + i]
        for k in range(K):
            if val[k] > 0 and np.isfinite(O[d, k]) and np.isfinite(C[d, k]): val[k] *= C[d, k] / O[d, k]
        out[d, 0] = val.sum() + cash; out[d, 1:5] = y; out[d, 5] = TE[d] + TC[d]; out[d, 6] = ger
        es[:] = False; ea[:] = False
        for k in range(K):
            if uye[k] and (not np.isfinite(C[d, k]) or C[d, k] < stop[k] or (hedef[k] > 0 and C[d, k] >= hedef[k])): uye[k] = False; es[k] = True
        if hp < len(hg) and d == hg[hp]:
            n = 0
            for k in range(K):
                if uye[k] and cikis[hp, k]: uye[k] = False; es[k] = True
                if uye[k]: n += 1
            ad = np.array([k for k in range(K) if giris[hp, k] and not uye[k] and not es[k] and np.isfinite(puan[hp, k])], dtype=np.int64)
            if len(ad): ad = ad[np.argsort(-puan[hp][ad], kind='mergesort')]
            if n >= N:
                kac = 0
                for a in ad:
                    if kac >= 3: break
                    z = -1
                    for k in range(K):
                        if uye[k] and not ea[k] and np.isfinite(puan[hp, k]) and (z < 0 or puan[hp, k] < puan[hp, z]): z = k
                    if z < 0 or puan[hp, a] < puan[hp, z] + 10.: break
                    uye[z] = False; es[z] = True; n -= 1; kac += 1
            for a in ad:
                if n >= N: break
                if sek[a] >= 0:
                    q = 0
                    for k in range(K):
                        if uye[k] and sek[k] == sek[a]: q += 1
                    if q >= 3: continue
                uye[a] = True; ea[a] = True; n += 1; stop[a] = C[d, a] * stop_o[hp, a] if np.isfinite(stop_o[hp, a]) else 0.0; hedef[a] = C[d, a] * hedef_o[hp, a] if np.isfinite(hedef_o[hp, a]) and hedef_o[hp, a] > 1.03 else 0.0
            hp += 1
        den = d + 1 < D and ay[d + 1] != ay[d]
    return out


def agresif():
    """Vekil sepet: her çeyreğin ilk işlem gününde, önceki kapanışa kadarki 252 günün en oynak 20 uygun hissesi; eşit ağırlık, çeyrek içinde dokunulmaz. Döner: açılış ve kapanış endeksi."""
    g = v.gun; r = pd.DataFrame(v.C).pct_change(fill_method=None); oy = r.rolling(252, min_periods=200).std().values; q = g.to_period('Q'); D = len(g); nO, nC = np.ones(D), np.ones(D); w = np.zeros(len(v.T)); nav = 1.0; sec = {}
    for d in range(1, D):
        f = np.nan_to_num(v.O[d] / v.C[d - 1], nan=1.0); w = w * f; nav = w.sum() if w.sum() > 0 else nav; nO[d] = nav; h = np.searchsorted(v.hg, d) - 1
        if q[d] != q[d - 1] and h >= 0:
            m = v.likit[h] & v.uye[h] & S.yz & np.isfinite(oy[d - 1]) & np.isfinite(v.O[d]) & np.isfinite(v.C[d - 1])
            if m.sum() >= 40: i = np.argsort(-np.where(m, oy[d - 1], -1))[:N]; h_ = np.zeros(len(w)); h_[i] = nav / N; f = np.abs(h_ - w).sum() * MAL / 2; nav -= f; w = np.zeros(len(w)); w[i] = nav / N;  sec[g[d]] = [v.T[k] for k in i]
        f = np.nan_to_num(v.C[d] / v.O[d], nan=1.0); w = w * f; nav = w.sum() if w.sum() > 0 else nav; nC[d] = nav
    return nO, nC, sec


def hazirla():
    P = pd.read_pickle(f'{V}/zincir_metal.pkl') if os.path.exists(f'{V}/zincir_metal.pkl') else None
    if P is None:
        import yfinance as yf
        P = yf.download(['GLD', 'SLV', 'SPY'], start='2009-01-01', end='2026-12-19', auto_adjust=True, group_by='ticker', progress=False); P.to_pickle(f'{V}/zincir_metal.pkl')
    g = v.gun; aO, aC, sec = agresif(); f = lambda t, c: P[t][c].reindex(g).ffill().values
    ek_C = np.column_stack([f('GLD', 'Close'), f('SLV', 'Close'), aC, f('SPY', 'Close')]); ek_O = np.column_stack([f('GLD', 'Open'), f('SLV', 'Open'), aO, f('SPY', 'Open')])
    assert np.isfinite(ek_C[-3500:]).all() and np.isfinite(ek_O[-3500:]).all()
    return np.column_stack([v.C, ek_C]), np.column_stack([v.O, ek_O]), sec


CC, OO, SEC = hazirla(); ayi = (v.gun.year * 12 + v.gun.month - 1).values.astype(np.int64); B0 = int(np.searchsorted(v.H, pd.Timestamp('2010-11-01'))); B1 = int(np.searchsorted(v.gun, M.BAS)); SON = int(np.searchsorted(v.gun, BIT, side='right'))
with np.errstate(invalid='ignore'):
    _uy = S.uy0; GIR = (S.fs0 >= 70) & _uy & S.taban85 & ~v.ayi & v.kad & (v.bolge | S.ust[:, None]); CIKI = S.fs0 < 40; PU = np.where(np.isfinite(S.fs0), .6 * S.fs0 + .4 * v.tsk, np.nan)
TR = pd.read_pickle(f'{V}/zincir_trade_{GRUP}.pkl')['yol']


def yol(tf, faz, w, cek=False, sinir=0., geri=1., bas_trade=1., bas=(0, 0, 0, 0, 0), cekim=True, mal=MAL, b1=None):
    """Tek yol: günlük [çekirdek, altın, gümüş, agresif, SPY, trade, çekirdeğin gerçekleşen kârı]."""
    x = TR[(tf, cekim)].reindex(v.gun); te = (x.oz * bas_trade).fillna(0.).values; tc = (x.cekim * bas_trade).fillna(0.).values
    return _zincir(CC, OO, v.hg.astype(np.int64), ayi, PU, GIR, CIKI, v.sekk, v.stop_o, v.hedef_o, B0 + faz, B1 if b1 is None else b1, SON, te, tc, np.array(bas, float), np.array(w, float), cek, sinir, geri, mal)


def ort(**k): return np.mean([yol(tf, f, **k) for tf in (0, 1, 2) for f in range(M.FAZ)], axis=0)


Y0 = (0, 0, 0, 0, 0)
DUZ = {'a · kâr trade\'de kalsın': dict(w=Y0, cekim=False), 'b · kâr çekirdeğe': dict(w=(1, 0, 0, 0, 0)), 'c · kâr SPY\'ye': dict(w=(0, 0, 0, 0, 1)), 'd · erdem zinciri': dict(w=(.5, .25, .25, 0, 0), cek=True),
       'e · zincir + agresif ≤ %15': dict(w=(.5, .25, .25, 0, 0), cek=True, sinir=.15, geri=1.), 'f · 50/30/20, agresif ≤ %20': dict(w=(.5, .15, .15, .2, 0), sinir=.2, geri=.625), 'g · yarı SPY, yarı altın+gümüş': dict(w=(0, .25, .25, 0, .5)),
       '0a · hepsi baştan SPY': dict(w=Y0, bas_trade=0., bas=(0, 0, 0, 0, 1)), '0b · hepsi baştan çekirdek': dict(w=Y0, bas_trade=0., bas=(1, 0, 0, 0, 0))}


def f_(c, m, a, s=.2): return dict(w=(c / 100, m / 200, m / 200, a / 100, 0), sinir=s, geri=c / (c + m))


DUY = {f'f {c}/{m}/{a}, sınır %{int(s * 100)}': f_(c, m, a, s) for c, m, a, s in ((50, 30, 20, .2), (60, 30, 10, .2), (60, 20, 20, .2), (50, 40, 10, .2), (50, 20, 30, .2), (40, 40, 20, .2), (40, 30, 30, .2), (50, 30, 20, .1), (50, 30, 20, .3))}
YER = ['çekirdek', 'altın', 'gümüş', 'agresif', 'SPY', 'trade']


def rapor(ad, A, bas=1.):
    g = v.gun[B1:SON]; z = pd.Series(A[B1:SON, :6].sum(1), index=g); r = z.pct_change(); r.iloc[0] = z.iloc[0] / bas - 1; p = A[SON - 1, :6] / z.iloc[-1] * 100
    return r, dict(duzen=ad, yil=M.cagr(r), dusus=M.dusus(r), son_kat=z.iloc[-1], **{f'pay_{k}': x for k, x in zip(YER, p)}, cekirdek_gerceklesen=A[SON - 1, 6])


if __name__ == '__main__':
    g = v.gun[B1:SON]; assert (TR[(0, True)].index == g).all()
    # denetim: baştan çekirdekte tek yol = plan motorunun A tabanı
    r0, _ = S.A(S.fs0, S.uy0, faz=[3]); nav = v.gun >= M.BAS; d0 = int(v.hg[B0 + 3]); A = yol(0, 3, Y0, bas_trade=0., bas=(1, 0, 0, 0, 0), b1=d0 + 1); z = pd.Series(A[:, 0], index=v.gun).pct_change()[nav][:SON - B1]; print('çekirdek denetimi, en büyük günlük fark', float((z - r0[:len(z)]).abs().max()))
    spy = pd.Series(CC[:, -1], index=v.gun).pct_change()[nav][:SON - B1]; spy.iloc[0] = 0.; sat, R, YR = [], {}, {}
    for ad, k in DUZ.items(): R[ad], q = rapor(ad, ort(**k)); sat.append(q)
    for q in sat:
        r = R[q['duzen']]; a = R['a · kâr trade\'de kalsın']
        for n, b in (('a', a), ('spy', spy), ('d', R['d · erdem zinciri'])):
            if r is not b: k = M.kiyas(r, b); q |= {f'{n}_fark': k['fark'], f'{n}_t': k['t']}
        q |= {f'yil_{x}_{y}': M.cagr(r[str(x):str(y)]) for x, y in ((2011, 2015), (2016, 2020), (2021, 2026))}
    X = pd.DataFrame(sat); X.to_csv(f'{CIK}/zincir_{GRUP}.csv', index=False, float_format='%.4f'); print(X.round(2).T.to_string())
    L = [rapor(ad, ort(**k))[1] for ad, k in DUY.items()]; Y = pd.DataFrame(L); Y.to_csv(f'{CIK}/duyarlilik_{GRUP}.csv', index=False, float_format='%.4f'); print(Y.round(2).to_string())
    L = []      # başlangıç yarı trade, yarı çekirdek
    for ad, k in DUZ.items():
        if ad[0] != '0': r, q = rapor(ad, ort(**{**k, 'bas_trade': .5, 'bas': (.5, 0, 0, 0, 0)})); q |= {f'a_{i}': j for i, j in M.kiyas(r, YR.setdefault('a', r)).items() if i in ('fark', 't')}; L.append(q)
    Y = pd.DataFrame(L); Y.to_csv(f'{CIK}/yari_baslangic_{GRUP}.csv', index=False, float_format='%.4f'); print(Y.round(2).to_string())
    ta = [TR[(f, c)] for c in (False, True) for f in (0, 1, 2)]; print('trade gerçekleşen kâr: çekimsiz', np.mean([x.ger.iloc[-1] for x in ta[:3]]).round(2), 'çekimli', np.mean([x.ger.iloc[-1] for x in ta[3:]]).round(2))
    pc = lambda i: pd.Series(CC[:, i], index=v.gun).pct_change()[nav][1:SON - B1]; print({n: (round(M.cagr(pc(i)), 1), round(M.dusus(pc(i)), 1)) for n, i in (('GLD', -4), ('SLV', -3), ('agresif', -2), ('SPY', -1))}); print('agresif ilk/son', list(SEC.items())[4], list(SEC.items())[-2])
