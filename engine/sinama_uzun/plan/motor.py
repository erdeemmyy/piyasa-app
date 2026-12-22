"""Uzun vade test planı · ortak ölçüm motoru.
Zaman düzeni: karar haftanın son işlem günü kapanışında, işlem ERTESİ işlem gününün açılışında. Stop/hedef her gün kapanışta denetlenir (canlıdaki gibi), satış ertesi açılış.
Temel veri: filed ≤ karar günü. fs2 yüzdelikleri o hafta geçerli hisseler içinde (temel2.py tanımı). Maliyet: her alım ve satımda tutarın maliyet/2'si.
Getiriler temettü dahil (Adj Close). Oran/istatistik hesabı olduğu için float kullanılır; para defteri değildir."""
import os, sys, json, numpy as np, pandas as pd
from numba import njit
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, ENG); sys.path.insert(0, HERE)
from wl_list import SCAN_SECTOR, SECTOR
from wl_fund import ADR

BAS = pd.Timestamp('2011-01-03')      # ölçüm başı: SEC yapılandırılmış veri büyüme hesabına 2010 sonunda yetiyor
FAZ = 8                               # başlangıç haftası 0..7: yola bağlılığı ortalamak için


def yazilim_kume(T):
    import uzun_secim as US
    prof = json.load(open(os.path.join(ENG, 'profil.json'))); return {t for t in T if US.yazilim(t, prof)}


class Veri:
    """grup: 'biz' (uygulama listesi) ya da 'sp' (o gün S&P 500 üyesi olan, fiyatı bulunan hisseler)."""
    def __init__(s, V, grup='biz', teknik=True):
        from indir import evren
        s.V = V; s.grup = grup; P = pd.read_pickle(f'{V}/fiyat.pkl'); biz, ek = evren(); spy = P['SPY']; s.gun = spy.index[spy.index >= '2009-06-01']; g = s.gun
        s.T = T = [t for t in (biz if grup == 'biz' else sorted(set(biz) | set(ek))) if t in P]; K = len(T); s.ix = {t: k for k, t in enumerate(T)}
        s.spy = spy['Adj Close'].reindex(g).ffill().values; nan = lambda: np.full((len(g), K), np.nan)
        s.C, s.O, s.ham, s.dv, s.s200, s.sp = nan(), nan(), nan(), nan(), nan(), np.ones((len(g), K)); s.mom = nan(); s.bol = {}
        for k, t in enumerate(T):
            d = P[t]; a = d['Adj Close'].astype(float); sp = d['Stock Splits'].replace(0, 1.0).fillna(1.0); sonra = sp[::-1].cumprod()[::-1].shift(-1).fillna(1.0)
            s.C[:, k] = a.reindex(g).ffill(limit=5); s.O[:, k] = (d['Open'] * a / d['Close']).reindex(g); s.ham[:, k] = (d['Close'] * sonra).reindex(g).ffill(limit=5)
            s.dv[:, k] = (d['Close'] * d['Volume']).rolling(20).mean().reindex(g).ffill(limit=5); s.s200[:, k] = a.rolling(200).mean().reindex(g).ffill(limit=5)
            s.mom[:, k] = (a.shift(21) / a.shift(252) - 1).reindex(g).ffill(limit=5); s.sp[:, k] = sp.reindex(g).fillna(1.0); s.bol[t] = [(x, float(v)) for x, v in sp[sp != 1].items()]
        onc = np.vstack([np.full(K, np.nan), s.C[:-1]]); s.O = np.where(np.isfinite(s.O), s.O, onc)
        w = pd.Series(np.arange(len(g)), index=g); s.hg = w[w.index >= '2010-06-01'].resample('W-FRI').last().dropna().astype(int).values; s.H = g[s.hg]; s.nH = len(s.hg)
        s.sek = [SCAN_SECTOR.get(t) or SECTOR.get(t, '') for t in T]; u = {x: i for i, x in enumerate(sorted(set(s.sek) - {''}))}; s.sekk = np.array([u.get(x, -1) for x in s.sek])
        yz = yazilim_kume(T); s.yaz = np.array([t in yz for t in T]) if grup == 'biz' else np.zeros(K, bool)
        s.likit = (s.ham[s.hg] > 5) & (s.dv[s.hg] > 2e7)
        s.uye = np.ones((s.nH, K), bool)
        if grup == 'sp':
            U = pd.read_csv(os.path.join(ENG, 'sinama_abd', 'girdi', 'sp500_uyelik.csv.gz')); s.uye[:] = False; ilk = {t: P[t].index[0] for t in T}
            U['a'] = pd.to_datetime(U.start_date); U['b'] = pd.to_datetime(U.end_date).fillna(pd.Timestamp('2100-01-01'))
            for r in U.itertuples():
                t = r.ticker.replace('.', '-')
                if t in s.ix and (ilk[t] <= max(r.a, pd.Timestamp('2007-01-10'))): s.uye[(s.H >= r.a) & (s.H < r.b), s.ix[t]] = True      # sembol sonradan başka şirkete geçtiyse alınmaz
        s.temel = {}; s.F = s.oku('temel.pkl')
        s.stop_o = s.hedef_o = s.tsk = np.full((s.nH, K), np.nan)
        if teknik:
            X = pd.concat([pd.read_pickle(f'{V}/teknik_{q}.pkl') for q in (['biz'] if grup == 'biz' else ['biz', 'sp'])]); X = X[X.tarih >= s.H[0]]
            pv = lambda c: X.pivot(index='tarih', columns='t', values=c).reindex(index=s.H, columns=T)
            s.tsk, s.stop_o, s.hedef_o = (pv(c).values.astype(float) for c in ('tscore', 'stop_o', 'hedef_o')); s.ayi = pv('ayi').fillna(False).values.astype(bool); s.kad = pv('kademe').fillna(False).values.astype(bool); s.bolge = pv('bolge').fillna(False).values.astype(bool)

    def oku(s, dosya='temel.pkl', gecikme=0, donem_sonu=False):
        """Her hafta × hisse için bilinen son özet. gecikme: dosyalamadan kaç takvim günü sonra kullanılır. donem_sonu=True: İLERİ BAKMALI (çeyrek bittiği gün biliniyormuş gibi)."""
        X = s.temel.get(dosya)
        if X is None: X = pd.read_pickle(f'{s.V}/{dosya}'); X = X[X.t.isin(s.ix)].copy(); X['fd'] = pd.to_datetime(X.filed); X['sn'] = pd.to_datetime(X.son); X['shd'] = pd.to_datetime(X.sh_filed); X['rev_ttm'] = X.rev_ttm.fillna(X.rev_ttm_canli); X['yoy'] = X.yoy.fillna(X.yoy_canli); X['fcf2_ttm'] = X.fcf2_ttm.fillna(X.fcf_ttm); s.temel[dosya] = X      # birleşik okuma boşsa canlı okuma
        kol = [c for c in X.columns if c not in ('t', 'filed', 'son', 'sh_filed', 'fd', 'sn', 'shd')]; A = {c: np.full((s.nH, len(s.T)), np.nan) for c in kol}; A['yas'] = np.full((s.nH, len(s.T)), np.nan); A['shd'] = np.full((s.nH, len(s.T)), np.nan)
        for t, x in X.groupby('t'):
            k = s.ix[t]; x = x.sort_values('fd'); b = x.fd
            if donem_sonu: x = x.drop_duplicates('sn', keep='first'); b = x.sn
            j = np.searchsorted(b.values, (s.H - pd.Timedelta(days=gecikme)).values, side='right') - 1; ok = j >= 0; jj = j[ok]
            for c in kol: A[c][ok, k] = x[c].values.astype(float)[jj]
            A['yas'][ok, k] = (s.H[ok] - pd.DatetimeIndex(x.sn.values[jj])).days; A['shd'][ok, k] = x.shd.values.astype('datetime64[D]').astype(float)[jj]
        return A

    def deger(s, F, bolunme=True, taze=False):
        """fscore/EV hesabı. bolunme=True: hisse sayısı dosyalandıktan sonra olan bölünmeler düzeltilir (canlı kodda düzeltilmiyor → False = canlı).
        taze=True: nakit/borç yalnız son bilanço tarihinden (canlı kod eski yıldan kalan kalemi de toplar → False = canlı)."""
        px = s.ham[s.hg].copy(); sh = F['shares'].copy()
        for t in ADR:
            if t in s.ix: sh[:, s.ix[t]] /= ADR[t]
        if bolunme:
            hd = s.H.values.astype('datetime64[D]').astype(float)
            for t, L in s.bol.items():
                k = s.ix[t]
                for x, v in L:
                    xd = np.datetime64(x, 'D').astype(float); m = (F['shd'][:, k] < xd) & (hd >= xd); sh[m, k] *= v
        mc = sh * px; rv, ni = F['rev_ttm'], F['ni_ttm']
        with np.errstate(all='ignore'):
            mc[(ni > 0) & (mc / ni < 4) & (mc / rv < 1.2)] = np.nan
            nc = (np.nan_to_num(F['cash_t']) - np.nan_to_num(F['debt_t'])) if taze else F['cash'] - F['debt']
            evs = np.where(rv > 0, (mc - nc) / rv, np.nan)
        eski = ~(F['yas'] <= 200); evs[eski] = np.nan; yoy = np.where(eski, np.nan, F['yoy']); return dict(mc=mc, evs=evs, yoy=yoy, ev=mc - nc)

    def fs2(s, F=None, **kw):
        D = s.deger(s.F if F is None else F, **{'bolunme': False, **kw}); m = s.likit & s.uye & np.isfinite(s.C[s.hg])
        e, y = np.where(m, D['evs'], np.nan), np.where(m, D['yoy'], np.nan)
        return ((pd.DataFrame(e).rank(axis=1, pct=True, ascending=False) + pd.DataFrame(y).rank(axis=1, pct=True)) / 2 * 100).values


@njit(cache=True)
def _sim(C, O, hg, ay, puan, giris, cikis, sek, stop_o, hedef_o, N, sek_azami, rot_fark, rot_azami, min_tut, tutma_sira, sira, bas, mal, agirlik, tavan, stavan, tavan_ay):
    """agirlik: 0 = her ay başında eşitle, 1 = serbest bırak (tavan>0 ise tavan_ay'da bir denetle; aşan varsa hepsini eşitle).
    tutma_sira>0: sırası bunun dışına düşen üye çıkar (rotasyon yerine)."""
    D, K = C.shape; val = np.zeros(K); uye = np.zeros(K, np.bool_); stop = np.zeros(K); hedef = np.zeros(K); eklendi = np.full(K, -9999); cash = 1.0
    nav = np.ones(D); katki = np.zeros(K); emir_sat = np.zeros(K, np.bool_); emir_al = np.zeros(K, np.bool_); dengele = False; devir = np.zeros(D); nis = 0; tut = 0.0; sayi = np.zeros(D)
    hp = 0
    while hp < len(hg) and hp < bas: hp += 1
    d0 = hg[hp]
    for d in range(d0, D):
        # 1) dünkü kararlar bugünkü açılışta
        if d > d0:
            for k in range(K):
                if val[k] > 0:
                    r = O[d, k] / C[d - 1, k] if np.isfinite(O[d, k]) and np.isfinite(C[d - 1, k]) else 1.0
                    katki[k] += val[k] * (r - 1) / nav[d - 1]; val[k] *= r
            for k in range(K):
                if emir_sat[k] and val[k] > 0:
                    cash += val[k] * (1 - mal / 2); devir[d] += val[k]; val[k] = 0.0; nis += 1; tut += d - eklendi[k]
            top = cash + val.sum(); hd = top / N; na = 0
            for k in range(K):
                if emir_al[k]: na += 1
            if na > 0:
                x = min(hd, cash / na)
                for k in range(K):
                    if emir_al[k] and np.isfinite(O[d, k]): val[k] = x * (1 - mal / 2); cash -= x; devir[d] += x; nis += 1; eklendi[k] = d
            if dengele:
                n = 0
                for k in range(K):
                    if val[k] > 0: n += 1
                if n > 0:
                    top = cash + val.sum(); bol = max(N / 2, n); hd = top / bol; f = 0.0      # liste dolmasa da para üyelere bölünür (hisse başına en çok 2/N)
                    for k in range(K):
                        if val[k] > 0: f += abs(hd - val[k])
                    m = f * mal / 2; hd = (top - m) / bol; cash = top - m
                    for k in range(K):
                        if val[k] > 0: val[k] = hd; cash -= hd
                    devir[d] += f
            devir[d] /= top
            for k in range(K):
                if val[k] > 0 and np.isfinite(O[d, k]) and np.isfinite(C[d, k]):
                    r = C[d, k] / O[d, k]; katki[k] += val[k] * (r - 1) / top; val[k] *= r
            nav[d] = cash + val.sum()
        emir_sat[:] = False; emir_al[:] = False; dengele = False
        # 2) günlük stop / hedef / fiyatı biten hisse
        for k in range(K):
            if uye[k] and (not np.isfinite(C[d, k]) or C[d, k] < stop[k] or (hedef[k] > 0 and C[d, k] >= hedef[k])): uye[k] = False; emir_sat[k] = True
        # 3) haftalık değerlendirme
        if hp < len(hg) and d == hg[hp]:
            n = 0
            for k in range(K):
                if uye[k]:
                    if cikis[hp, k] or (tutma_sira > 0 and not (sira[hp, k] <= tutma_sira)) :
                        if (d - eklendi[k]) >= min_tut or cikis[hp, k]: uye[k] = False; emir_sat[k] = True
                    if uye[k]: n += 1
            ad = np.array([k for k in range(K) if giris[hp, k] and not uye[k] and not emir_sat[k] and np.isfinite(puan[hp, k])], dtype=np.int64)
            if len(ad): ad = ad[np.argsort(-puan[hp][ad], kind='mergesort')]
            if n >= N and rot_azami > 0:
                kac = 0
                for a in ad:
                    if kac >= rot_azami: break
                    z = -1
                    for k in range(K):
                        if uye[k] and not emir_al[k] and np.isfinite(puan[hp, k]) and (d - eklendi[k]) >= min_tut and (z < 0 or puan[hp, k] < puan[hp, z]): z = k
                    if z < 0 or puan[hp, a] < puan[hp, z] + rot_fark: break
                    uye[z] = False; emir_sat[z] = True; n -= 1; kac += 1
            for a in ad:
                if n >= N: break
                if sek_azami > 0 and sek[a] >= 0:
                    q = 0
                    for k in range(K):
                        if uye[k] and sek[k] == sek[a]: q += 1
                    if q >= sek_azami: continue
                uye[a] = True; emir_al[a] = True; n += 1; stop[a] = C[d, a] * stop_o[hp, a] if np.isfinite(stop_o[hp, a]) else 0.0; hedef[a] = C[d, a] * hedef_o[hp, a] if np.isfinite(hedef_o[hp, a]) and hedef_o[hp, a] > 1.03 else 0.0
            hp += 1
        # 4) ağırlık
        if d + 1 < D and ay[d + 1] != ay[d]:
            if agirlik == 0: dengele = True
            elif tavan > 0 and ay[d + 1] % tavan_ay == 0 and nav[d] > 0:
                for k in range(K):
                    if val[k] / nav[d] > tavan: dengele = True
                if stavan > 0 and not dengele:
                    for z in range(sek.max() + 1):
                        q = 0.0
                        for k in range(K):
                            if sek[k] == z: q += val[k]
                        if q / nav[d] > stavan: dengele = True
        sayi[d] = 0
        for k in range(K):
            if val[k] > 0: sayi[d] += 1
    return nav, devir, katki, nis, tut, sayi


def kos(v, puan, giris, cikis=None, N=20, sek_azami=3, rot_fark=10., rot_azami=3, min_tut=0, tutma_sira=0, sira=None, maliyet=0.002, agirlik=0, tavan=0., stavan=0., tavan_ay=3, stop=True, hedef=True, faz=None, bilgi=False):
    """FAZ farklı başlangıç haftasının günlük getiri ortalaması. Döner: günlük getiri Serisi (BAS'tan), bilgi sözlüğü."""
    bos = np.full(puan.shape, np.nan); b0 = int(np.searchsorted(v.H, pd.Timestamp('2010-11-01'))); ay = (v.gun.year * 12 + v.gun.month - 1).values.astype(np.int64); R = []; dv = []; ka = []; nn = []; tt = []; sy = []; fz = []
    cik = np.zeros(puan.shape, bool) if cikis is None else cikis; sr = bos if sira is None else sira; m = v.gun >= BAS
    for f in (range(FAZ) if faz is None else faz):
        nav, de, k, n, tut, s = _sim(v.C, v.O, v.hg.astype(np.int64), ay, puan, giris, cik, v.sekk, v.stop_o if stop else bos, v.hedef_o if hedef else bos, N, sek_azami, float(rot_fark), rot_azami, min_tut, tutma_sira, sr, b0 + f, maliyet, agirlik, float(tavan), float(stavan), tavan_ay)
        r = pd.Series(nav, index=v.gun).pct_change()[m]; R.append(r); dv.append(de[m].sum() / 2 / (m.sum() / 252)); ka.append(k); nn.append(n); tt.append(tut / max(n / 2, 1) / 21); sy.append(s[m].mean()); fz.append(cagr(r))
    o = dict(devir=float(np.mean(dv)), tutma_ay=float(np.mean(tt)), hisse=float(np.mean(sy)), faz=fz, katki=np.mean(ka, axis=0)); return pd.concat(R, axis=1).mean(axis=1), o


def esit(v, uygun, maliyet=0.002):
    """Aynı uygun hisselerin eşit ağırlıklı tut-beklesi: her ay başı açılışında eşitlenir (aynı maliyetle)."""
    ay = (v.gun.year * 12 + v.gun.month - 1).values; D, K = v.C.shape; nav = np.ones(D); w = np.zeros(K); hs = -1; j = 0; basladi = False; tik = np.concatenate([[False], ay[1:] != ay[:-1]]); C, O = v.C, v.O
    for d in range(1, D):
        while j < v.nH and v.hg[j] < d: hs = j; j += 1
        g = np.nan_to_num(O[d] / C[d - 1], nan=1.0); w2 = w * g; top = w2.sum() if basladi else 1.0; nav[d] = nav[d - 1] * top
        if tik[d] and hs >= 0 and uygun[hs].sum() >= 20:
            y = uygun[hs] & np.isfinite(O[d]); y = y / y.sum(); eski = w2 / top if basladi else np.zeros(K); nav[d] *= 1 - np.abs(y - eski).sum() * maliyet / 2; w2 = y; basladi = True
        elif basladi: w2 = w2 / top
        if basladi: g = np.nan_to_num(C[d] / O[d], nan=1.0); w = w2 * g; t = w.sum(); nav[d] *= t; w = w / t
    return pd.Series(nav, index=v.gun).pct_change()[v.gun >= BAS]


def cagr(r): return ((1 + r).prod() ** (252 / len(r)) - 1) * 100
def dusus(r): e = (1 + r).cumprod(); return (e / e.cummax().clip(lower=1) - 1).min() * 100
def nw(x, L=3):
    x = np.asarray(x, float); n = len(x); e = x - x.mean(); s = e @ e / n
    for l in range(1, L + 1): s += 2 * (1 - l / (L + 1)) * (e[l:] @ e[:-l]) / n
    return x.mean() / np.sqrt(s / n)
def aylik(r): return (1 + r).groupby(r.index.to_period('M')).prod() - 1


def blok(n, B=4000, uz=6, tohum=22):
    """durağan bootstrap (ortalama blok 6 ay) indeksleri"""
    g = np.random.default_rng(tohum); I = np.empty((B, n), int); I[:, 0] = g.integers(0, n, B); y = g.random((B, n)) < 1 / uz; r = g.integers(0, n, (B, n))
    for j in range(1, n): I[:, j] = np.where(y[:, j], r[:, j], (I[:, j - 1] + 1) % n)
    return I


def kiyas(r, b):
    """r'nin b'ye göre yıllık farkı (puan, bileşik), aylık farkın Newey-West t'si, bootstrap %95 aralığı ve iki yönlü p."""
    x, y = aylik(r), aylik(b); d = np.log1p(x) - np.log1p(y); n = len(d); I = blok(n); X, Y = np.log1p(x.values)[I].mean(1) * 12, np.log1p(y.values)[I].mean(1) * 12
    f = (np.exp(X) - np.exp(Y)) * 100; m0 = d.values - d.values.mean(); p = (np.abs(m0[I].mean(1)) >= abs(d.mean())).mean()
    return dict(fark=cagr(r) - cagr(b), t=nw(d.values), alt=np.percentile(f, 2.5), ust=np.percentile(f, 97.5), p=p, gor=2.8 * d.std() / np.sqrt(n) * 1200)


DONEM = {'2011-2026': ('2011', '2026'), '2017-2026': ('2017', '2026')}


def satir(ad, r, kars, o=None):
    out = dict(ad=ad)
    for dn, (a, b) in DONEM.items():
        x = r[a:b]; q = dict(yil=cagr(x), dus=dusus(x), sharpe=x.mean() / x.std() * 252 ** .5)
        for kn, kr in kars.items(): z = kiyas(x, kr[a:b]); q.update({f'{kn}_{k}': w for k, w in z.items()})
        out.update({f'{dn[2:4]}_{k}': w for k, w in q.items()})
    if o: out.update(devir=o['devir'], tutma_ay=o['tutma_ay'], hisse=o['hisse'], faz_min=min(o['faz']), faz_max=max(o['faz']))
    return out
