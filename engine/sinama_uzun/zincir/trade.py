"""Kâr zinciri · 1. adım: canlı trade kuralının olayları ve iki listenin ay sonu kâr çekimli hesabı.
Kullanım: python trade.py MOTOR_ABD_KOPYASI VERI_KLASORU {biz|sp}
MOTOR_ABD_KOPYASI: kol/motor-abd dalının engine klasörünü içeren ayrı kopya (o dalın dosyalarına yazılmaz; fiyat önbelleği kopyada oluşur).
Çıktı: zincir_trade_<grup>.pkl. Para hesabı Decimal (portfoy_mtm ile aynı kurallar, 28 hane, ROUND_HALF_EVEN)."""
import os, sys, concurrent.futures as cf
from decimal import Decimal as Dm
import numpy as np, pandas as pd
KOP, V, GRUP = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]), sys.argv[3]
SA = os.path.join(KOP, 'engine', 'sinama_abd'); sys.path[:0] = [SA, os.path.join(KOP, 'engine')]
import portfoy_mtm as PM
import canli_esle as CE
import sp500_yarim as SY
from tarihsel_sinama import veri
BAS, BIT = pd.Timestamp('2011-01-03'), pd.Timestamp('2026-09-23'); D0 = Dm(0); mh = Dm('0.001')


class Hesap:
    """portfoy_mtm.portfoy'un günlük adımı (aynı sıra); ek olarak gerçekleşen kâr sayılır ve ay sonunda para çekilebilir."""
    def __init__(s, T_, riskf, kapan, irx, para):
        s.recs = T_.sort_values(['giris_t', 'sira']).to_dict('records'); s.j = 0; s.riskf, s.kapan, s.irx = riskf, kapan, irx; s.cash = para; s.acik = []; s.eq = para; s.ger = D0

    def al(s, k, eq):
        e = PM.dm(k['giris_f']); rp = (e - PM.dm(k['stop'])) / e
        if rp <= 0: return
        pos = min(PM.dm(s.riskf(k)) * eq / rp, Dm('0.5') * eq); m = pos * mh
        if pos + m > s.cash: return
        s.cash -= pos + m; q = pos / e
        s.acik.append(dict(k, adet=q, birim=(pos + m) / q, h1ok=False, son=e))

    def sat(s, p, fiyat, q):
        tut = q * PM.dm(fiyat) * (1 - mh); s.cash += tut; s.ger += tut - q * p['birim']; p['adet'] -= q

    def kapat(s, p): s.sat(p, p['cikis_f'], p['adet']); s.acik.remove(p)

    def gun(s, d):
        r = s.irx.get(d)
        if r is not None and r == r: s.cash += s.cash * PM.dm(r) / Dm(100) / Dm(252)
        dun = s.eq
        while s.j < len(s.recs) and s.recs[s.j]['giris_t'] < d: s.j += 1
        while s.j < len(s.recs) and s.recs[s.j]['giris_t'] == d: s.al(s.recs[s.j], dun); s.j += 1
        for p in list(s.acik):
            if p['cikis_t'] < d or (p['cikis_t'] == d and p['cikis_an'] == 'acilis'): s.kapat(p)
        for p in list(s.acik):
            if p['h1_t'] is not None and p['h1_t'] <= d and not p['h1ok']: s.sat(p, p['h1_f'], p['adet'] / 2); p['h1ok'] = True
            if p['cikis_t'] == d and p['cikis_an'] == 'gun': s.kapat(p)
        for p in list(s.acik):
            if p['cikis_t'] == d: s.kapat(p)
        for p in s.acik:
            c = s.kapan[p['t']].get(d)
            if c is not None and c == c: p['son'] = PM.dm(c)
        s.eq = s.cash + sum(p['adet'] * p['son'] for p in s.acik)

    def cek(s, x): s.cash -= x; s.eq -= x


def kos(HH, gunler, cekim):
    """HH: iki hesap. cekim=True: birikmiş net gerçekleşen kârın önceki zirveyi aşan kısmı ay sonunda çekilir (nakitle sınırlı, serbest nakitle orantılı).
    Döner: günlük özsermaye, günlük çekim, birikmiş gerçekleşen kâr."""
    zirve = D0; eq, ce, ge = [], [], []; ay = gunler.to_period('M')
    for i, d in enumerate(gunler):
        for h in HH: h.gun(d)
        x = D0
        if cekim and i + 1 < len(gunler) and ay[i + 1] != ay[i]:
            hak = sum(h.ger for h in HH) - zirve; nak = sum(max(h.cash, D0) for h in HH)
            if hak > 0 and nak > 0:
                x = min(hak, nak); zirve += x
                for h, pay in [(h, max(h.cash, D0) / nak) for h in HH]: h.cek(x * pay)
        eq.append(float(sum(h.eq for h in HH))); ce.append(float(x)); ge.append(float(sum(h.ger for h in HH)))
    return pd.DataFrame(dict(oz=eq, cekim=ce, ger=ge), index=gunler)


def is_(a):
    f, cekim = a; o = G[f]; return a, kos([Hesap(o[L], RF[L], G['kapan'], G['irx'], Dm('0.5')) for L in ('2h', '2a')], G['gun'], cekim)


RF = {'2h': lambda k: .01, '2a': lambda k: .02 if k['dur'] == 'normal' else .01}
G = {}
if __name__ == '__main__':
    os.chdir(SA); d0 = veri(); spy = d0['SPY']; tum = spy.index; hv = pd.read_csv(os.path.join(SA, 'hedge_veri.csv.gz'), parse_dates=['Date']).set_index('Date')
    G['irx'] = hv['^IRX'].dropna().reindex(tum).ffill().shift(1).to_dict(); G['gun'] = tum[(tum >= BAS) & (tum <= BIT)]
    if GRUP == 'sp':
        DU = pd.read_csv(os.path.join(SA, 'sp500_fiyat_durum.csv.gz')); fn = f'{V}/zincir_u2.pkl'
        if not os.path.exists(fn): pd.to_pickle(SY.indir(sorted(DU[DU.fiyatli].t.unique())), fn)
        D = pd.read_pickle(fn); dosya = {f: f'kurulum_u2_f{f}.csv.gz' for f in (0, 1, 2)}
    else: D = d0; dosya = CE.FAZ
    fn = f'{V}/zincir_gercek_{GRUP}.pkl'
    if not os.path.exists(fn): pd.to_pickle(CE.gercek([t for t in D if t != 'SPY'])[0], fn)
    R = pd.read_pickle(fn); G['kapan'] = {t: D[t].Close.to_dict() for t in D}; kont = {}
    for f in (0, 1, 2):
        H = pd.read_csv(os.path.join(SA, dosya[f]), parse_dates=['gun']); H = H[H.t.isin(D.keys()) & (H.gun >= CE.BAS)].reset_index(drop=True); H['rid'] = np.arange(len(H)); H['hk'] = H.hk.fillna(0.0); H = CE.bayrak(H, R, CE.MUAF)
        with cf.ProcessPoolExecutor() as ex: oc = [r for L in ex.map(PM.olay, [(t, D[t], g.to_dict('records'), CE.CKS) for t, g in H.groupby('t')], chunksize=2) for r in L]
        OK = pd.DataFrame(oc); OK = OK[OK.neden.isna()].drop(columns=['neden']).merge(H[['rid', 'stop']], on='rid')
        for c in ('h1_t', 'h1_f'): OK[c] = OK[c].astype(object).where(OK[c].notna(), None)
        G[f] = {}
        for L in ('2h', '2a'):
            Y = H[H.lik_ok]; Y = Y[~Y.form] if L == '2a' else Y; S = (PM.sec_hafta(Y[CE.SUT], N=3) if L == '2h' else PM.sec_ay(Y[CE.SUT], N=1)); S = S[(S.gun >= BAS) & (S.gun <= BIT)]
            T_ = S.merge(OK[OK.sec == CE.LKEY[L]].drop(columns=['sec']), on='rid'); T_['sira'] = T_.groupby('gun').cumcount(); G[f][L] = T_
            # denetim: çekimsiz hesap portfoy_mtm.portfoy ile aynı olmalı
            cv, _, _ = PM.portfoy(T_, RF[L], G['kapan'], 0.002, True, G['irx'], G['gun']); b = kos([Hesap(T_, RF[L], G['kapan'], G['irx'], Dm(1))], G['gun'], False).oz
            k = b.reindex(cv.index); kont[f'{f}-{L}'] = dict(islem=len(T_), fark=float((k / cv - 1).abs().max()), ist=PM.ist(cv))
        print(GRUP, f, {k: v for k, v in kont.items() if k[0] == str(f)}, flush=True)
    with cf.ProcessPoolExecutor(3) as ex: X = dict(ex.map(is_, [(f, c) for f in (0, 1, 2) for c in (False, True)]))
    pd.to_pickle(dict(yol=X, kontrol=kont), f'{V}/zincir_trade_{GRUP}.pkl')
    for k, v in X.items(): print(k, 'son', round(v.oz.iloc[-1], 2), 'çekilen', round(v.cekim.sum(), 2), 'ay', int((v.cekim > 0).sum()))
