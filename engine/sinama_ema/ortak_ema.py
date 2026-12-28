"""Sınama 56 ortak araçları. Motor dosyalarını değiştirmez, içe aktarır (MOTOR = kol/motor-abd ağacı, SDVERI = indirilen fiyatlar).
Para hesabı pf(): Decimal, 28 hane, ROUND_HALF_EVEN (Banker's). Adet ve tutar yuvarlanmaz; yalnız rapor yuvarlanır. İstatistik (t, korelasyon) float."""
import os, sys, warnings; warnings.filterwarnings('ignore')
MOTOR = os.environ.get('MOTOR', '/tmp/ma/engine'); VER = os.environ.get('SDVERI', '/tmp/sd'); DEN = os.environ.get('DENETIM', '/tmp/dn/engine/sinama_denetim')
_cwd = os.getcwd(); sys.path[:0] = [DEN, MOTOR + '/sinama_abd', MOTOR]
from decimal import Decimal as Dm, getcontext, ROUND_HALF_EVEN
import numpy as np, pandas as pd
from numba import njit
getcontext().prec = 28; getcontext().rounding = ROUND_HALF_EVEN
ERTESI = os.environ.get('CIKIS') == 'ertesi'; EKAD = '_ertesi' if ERTESI else ''   # CIKIS=ertesi: kapanıştan üretilen bütün çıkışlar ertesi açılışta
AN = np.array(['acilis', 'gun', 'kapanis'])
P = {'1990-09': ('1990-01-01', '2009-12-31'), '2010-26': ('2010-01-01', '2026-12-31'), '2017-26': ('2017-01-01', '2026-12-31')}


def ema(s, n): return s.ewm(span=n, adjust=False).mean()


def atr(d, n=14):
    c = d.Close.shift(); return pd.concat([d.High - d.Low, (d.High - c).abs(), (d.Low - c).abs()], axis=1).max(axis=1).ewm(alpha=1 / n, adjust=False).mean()


@njit(cache=True)
def yol(O, H, L, C, E, i0, st, s, maxn, kR, ertesi=False):
    """Açılışta giriş (i0). s=+1 uzun, −1 açığa satış. Çıkış: stop (açılış boşluğunda açılış fiyatı), kapanış E'nin ters yanında, en çok maxn gün;
    kR>0 ise kR·R'de yarısı ve stop girişe. Aynı gün stop ve hedef varsa stop sayılır. ertesi: EMA ve süre çıkışı aynı kapanış yerine ertesi açılışta. Döner: h1 günü, h1 fiyatı, çıkış günü, fiyatı, anı (0/1/2), veri bitti mi."""
    e = O[i0]; r = s * (e - st); hd = e + s * kR * r; hi = -1; hp = np.nan; N = len(C)
    for i in range(i0, N):
        if i > i0 and s * (O[i] - st) <= 0: return hi, hp, i, O[i], 0, False
        x = L[i] if s > 0 else H[i]; y = H[i] if s > 0 else L[i]
        if s * (x - st) <= 0: return hi, hp, i, st, 1, False
        ys = st
        if kR > 0 and hi < 0 and s * (y - hd) >= 0:
            hi = i; hp = O[i] if (i > i0 and s * (O[i] - hd) > 0) else hd; ys = max(st, e) if s > 0 else min(st, e)
        if s * (C[i] - E[i]) < 0 or i - i0 + 1 >= maxn:
            if not ertesi: return hi, hp, i, C[i], 2, False
            if i + 1 < N: return hi, hp, i + 1, O[i + 1], 0, False
            return hi, hp, i, C[i], 2, True
        st = ys
    return hi, hp, N - 1, C[N - 1], 2, True


def islem(t, d, J, stop, s, E, maxn, kR, ek=None, asgari=0.003):
    """J: sinyal günü dizinleri, stop: dizi. Aynı araçta açık işlem varken yenisi alınmaz."""
    O, H, L, C = (d[c].to_numpy(float) for c in ('Open', 'High', 'Low', 'Close')); ix = d.index; out = []; son = -1
    for q, j in enumerate(J):
        i0 = j + 1
        if i0 >= len(C) or i0 <= son: continue
        e, st = O[i0], stop[q]
        if not (s * (e - st) / e > asgari) or st <= 0: continue
        hi, hp, xi, xf, an, acik = yol(O, H, L, C, E, i0, st, s, maxn, kR, ERTESI); son = xi if an else xi - 1
        out.append(dict(t=t, side=s, gun=ix[j], giris_t=ix[i0], giris_f=e, stop=st, h1_t=ix[hi] if hi >= 0 else None, h1_f=hp if hi >= 0 else None,
                        cikis_t=ix[xi], cikis_f=xf, cikis_an=AN[an], acik=acik, sure=xi - i0 + 1, **({k: v[j] for k, v in ek.items()} if ek else {})))
    return out


def ertesi_acilis(T, D):
    """Canlı kuralın olaylarında (portfoy_mtm.yol) kapanış çıkışlarını ertesi açılışa taşır; veri sonunda açık kalan ve ertesi günü olmayan işlem aynen kalır."""
    X = T.to_dict('records')
    for k in X:
        if k['cikis_an'] != 'kapanis' or k['acik']: continue
        d = D[k['t']]; i = d.index.get_loc(k['cikis_t']) + 1
        if i < len(d): k.update(cikis_t=d.index[i], cikis_f=d.Open.iloc[i], cikis_an='acilis')
    return pd.DataFrame(X, index=T.index, columns=T.columns)


def R_ekle(T, mal=0.002, odunc=0.0):
    """Net R: maliyet gidiş-dönüş mal, ödünç yıllık (takvim günü)."""
    s = T.side; e = T.giris_f; x = np.where(T.h1_f.notna(), (T.h1_f.astype(float).fillna(0) + T.cikis_f) / 2, T.cikis_f)
    T['net'] = s * (x / e - 1) - mal - odunc * ((pd.to_datetime(T.cikis_t) - pd.to_datetime(T.giris_t)).dt.days + 1) / 365 * (s < 0); T['R'] = T.net / (s * (e - T.stop) / e); return T


def t_ay(x, gun):
    q = pd.DataFrame(dict(x=np.asarray(x, float), a=pd.DatetimeIndex(gun).to_period('M'))).dropna(subset=['x'])
    if len(q) < 20: return dict(n=len(q), ort=np.nan, t=np.nan)
    m = q.x.mean(); g = q.groupby('a').x.agg(['sum', 'size']); u = g['sum'] - m * g['size']; return dict(n=len(q), ort=m, t=m * len(q) / np.sqrt((u ** 2).sum()))


def Rtab(T, pen=P):
    o = {}
    for p, (a, z) in pen.items():
        y = T[(T.gun >= a) & (T.gun <= z)]; r = t_ay(y.R, y.gun); o[p] = f"{r['n']} işlem, kazanan %{100 * (y.R > 0).mean():.0f}, {r['ort']:+.3f}R, t {r['t']:+.1f}" if r['n'] >= 20 else f"{r['n']} işlem"
    return o


def pf(T, KP, gunler, irx=None, mal='0.002', risk='0.005', maxpay='0.5', maxkisa='1', bas=None, N=Dm):
    """Günlük özsermaye. T sütunları: t side giris_t giris_f stop h1_t h1_f cikis_t cikis_f cikis_an [risk odunc sira]. KP: t -> {gün: kapanış}.
    Uzun alımlar nakitle sınırlı (kaldıraç yok); açığa satışta satış bedeli kullanılamaz, toplam kısa ≤ maxkisa × özsermaye. Ödünç takvim günüyle (365): giriş günü 1 gün, taşınan pozisyon önceki işlem gününden bu yana geçen gün (R_ekle ile aynı toplam).
    Sıra: açılış girişleri (dünkü nakit) → açılış çıkışları → gün içi → kapanış çıkışları → değerleme (portfoy_mtm.portfoy ile aynı)."""
    f = (lambda x: N(repr(float(x)))) if N is Dm else float; Z = f(0); mh = N(mal) / 2; cash = N(1); ac = []; cv = {}; eqd = N(1); atl = 0; y365 = f(365); mp = N(maxpay); mk = N(maxkisa)
    T = T.sort_values(['giris_t', 'sira'] if 'sira' in T else ['giris_t'], kind='stable'); rec = T.to_dict('records'); j = 0; n = len(rec); b = pd.Timestamp(bas) if bas else T.giris_t.min(); al = []; once = None
    for d in gunler[gunler >= b]:
        if irx is not None:
            r = irx.get(d)
            if r is not None and r == r: cash += (cash - sum((p['q'] * p['e'] for p in ac if p['s'] < 0), Z) if ac else cash) * f(r) / 100 / 252
        while j < n and rec[j]['giris_t'] < d: j += 1
        while j < n and rec[j]['giris_t'] == d:
            k = rec[j]; j += 1; e = f(k['giris_f']); rp = k['side'] * (e - f(k['stop'])) / e
            if rp <= 0: continue
            pos = min(N(str(k.get('risk', risk))) * eqd / rp, mp * eqd)
            if k['side'] > 0:
                serbest = cash - sum((p['q'] * p['e'] for p in ac if p['s'] < 0), Z)
                if pos * (1 + mh) > serbest: atl += 1; continue
                cash -= pos * (1 + mh)
            else:
                if sum((p['q'] * p['son'] for p in ac if p['s'] < 0), Z) + pos > mk * eqd: atl += 1; continue
                cash += pos * (1 - mh)
            ac.append(dict(k=k, s=k['side'], q=pos / e, e=e, son=e, h=False, od=f(k.get('odunc', 0) or 0), gt=d)); al.append(k)
        gd = f((d - once).days) if once is not None else f(1); once = d
        def kap(p, x, pay=1):
            nonlocal cash
            q = p['q'] * pay; tut = q * f(x); cash += p['s'] * tut - tut * mh; p['q'] -= q
        for p in list(ac):
            k = p['k']
            if p['s'] < 0 and p['od']: cash -= p['q'] * p['son'] * p['od'] * (gd if p['gt'] < d else f(1)) / y365
            if k['cikis_t'] < d or (k['cikis_t'] == d and k['cikis_an'] == 'acilis'): kap(p, k['cikis_f']); ac.remove(p); continue
            if k['h1_t'] is not None and k['h1_t'] == k['h1_t'] and k['h1_t'] <= d and not p['h']: kap(p, k['h1_f'], N('0.5')); p['h'] = True
            if k['cikis_t'] == d: kap(p, k['cikis_f']); ac.remove(p); continue
            c = KP[k['t']].get(d)
            if c is not None and c == c: p['son'] = f(c)
        eqd = cash + sum((p['s'] * p['q'] * p['son'] for p in ac), Z); cv[d] = float(eqd)
    return pd.Series(cv), len(al), atl


def ist(c, a, z):
    c = c[(c.index >= a) & (c.index <= z)]
    if len(c) < 100: return (np.nan, np.nan)
    y = (c.index[-1] - c.index[0]).days / 365.25; return 100 * ((c.iloc[-1] / c.iloc[0]) ** (1 / y) - 1), 100 * (c / c.cummax() - 1).min()


def art45(c, a='2010-01-01', z='2026-12-31'):
    b = c[(c.index >= a) & (c.index <= z)].iloc[::45].pct_change().dropna(); return 100 * (b > 0).mean()


def aylik(c): return c.resample('ME').last().pct_change().dropna()


def kor(a, b, z0='2010-01-01'):
    m = pd.concat([aylik(a), aylik(b)], axis=1).loc[z0:].dropna(); return m.iloc[:, 0].corr(m.iloc[:, 1])


def nwt(x, L=3):
    x = np.asarray(x, float); x = x[np.isfinite(x)]; n = len(x); e = x - x.mean(); v = (e @ e) / n
    for k in range(1, L + 1): v += 2 * (1 - k / (L + 1)) * (e[k:] @ e[:-k]) / n
    return x.mean() / np.sqrt(v / n) if v > 0 else np.nan


def irx(gunler, gecikme=1):
    h = pd.read_csv(MOTOR + '/sinama_abd/hedge_veri.csv.gz', parse_dates=['Date']).set_index('Date')['^IRX'].dropna().reindex(gunler).ffill(); return h.shift(gecikme).to_dict()
