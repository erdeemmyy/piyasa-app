"""Rehber puanı · 2. adım: her dosyalama gününde o an bilinen rehber ölçütleri (tanımlar ON_KAYIT.md).
Kullanım: python puan.py VERI_KLASORU   → rehber_temel.pkl. Oran/istatistik hesabı olduğu için float; para defteri değildir."""
import os, sys, datetime as dt, multiprocessing as mp, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(os.path.dirname(HERE)); sys.path[:0] = [ENG, os.path.join(ENG, 'sinama_abd')]
import temel_sinama as TS
import sec_fund as SF
FORM = ('10-Q', '10-K', '20-F', '40-F', '6-K')
FAIZ = ['InterestExpense', 'InterestExpenseDebt', 'InterestExpenseNonoperating', 'InterestPaidNet']
C2 = TS.C2 + ['DebtSecuritiesAvailableForSaleExcludingAccruedInterestCurrent']
D1 = TS.D1 + ['LongTermDebtAndCapitalLeaseObligations']; D2 = TS.D2 + ['LongTermDebtAndCapitalLeaseObligationsCurrent']
D3 = ['LongTermDebtAndCapitalLeaseObligationsIncludingCurrentMaturities', 'DebtLongtermAndShorttermCombinedAmount', 'DebtInstrumentCarryingAmount']
TAZE = 400      # gün: birçok şirket borcu yalnız yıllık raporda verir
nan = np.nan; sayi = lambda x: x is not None and np.isfinite(x)


def finans(sic): return 6000 <= sic <= 6499 or (6700 <= sic <= 6799 and sic != 6798)


def hazirla(g):
    """{etiket: {birim: [(filed, start|None, end, val, gün)]}} hızlı as-of okuma için dosyalama gününe göre sıralı."""
    out = {}
    for k, v in g.items():
        out[k] = {u: sorted((f['filed'], f.get('start') or '', f['end'], float(f['val'])) for f in L if f.get('form', '').startswith(FORM) and f.get('val') is not None) for u, L in v['units'].items()}
    return out


class Okur:
    """Tek hisse, tek gün (asof): yalnız filed ≤ asof kayıtlar."""
    def __init__(s, h, asof): s.h, s.asof = h, asof

    def fs(s, adlar, birim='USD'):
        """adlardaki bütün etiketler; en güncel tarihli etiket başta."""
        L = []
        for n in adlar:
            x = [r for r in s.h.get(n, {}).get(birim, ()) if r[0] <= s.asof]
            if x: L.append((max(r[2] for r in x), x))
        return [x for _, x in sorted(L, key=lambda z: z[0], reverse=True)]

    def ceyrek(s, adlar, birim='USD', turet=True):
        """çeyreklik seri; güncel etikette olmayan dönemler diğer etiketlerden (örtüşende %10'dan çok ayrışan etiket alınmaz)."""
        q = {}
        for x in s.fs(adlar, birim):
            y = SF.quarterly([dict(filed=a, end=e, val=v, **({'start': b} if b else {})) for a, b, e, v in x], derive=turet)
            if not q: q = y; continue
            ort = [(y[e], q[e]) for e in y if e in q and q[e]]
            if any(abs(a / b - 1) > .10 for a, b in ort): continue
            q = {**y, **q}
        return q

    def bilanco(s, adlar, tarih):
        """tarihe (≤) en yakın bilanço değeri, en çok TAZE gün eski; etiketler arasından en güncel olan."""
        en = None; alt = (tarih - dt.timedelta(days=TAZE)).isoformat(); ust = (tarih + dt.timedelta(days=10)).isoformat()
        for n in adlar:
            for f, b, e, v in s.h.get(n, {}).get('USD', ()):
                if f <= s.asof and not b and alt <= e <= ust and (en is None or (e, f) > en[:2]): en = (e, f, v)
        return en[2] if en else nan


def ttm(q, son, geri=0):
    v = []
    for k in range(4):
        h = son - dt.timedelta(days=round(91.31 * (k + 4 * geri))); x = [q[e] for e in q if abs((SF.D(e) - h).days) <= 20]
        if not x: return nan
        v.append(x[0])
    return float(sum(v))


def topla(a, b): return nan if not (sayi(a) or sayi(b)) else (a if sayi(a) else 0) + (b if sayi(b) else 0)


def ozet(t, h, asof, bol):
    o = Okur(h, asof); rev = o.ceyrek(TS.REV)
    if not rev: return None
    son = SF.D(max(rev))
    if (SF.D(asof) - son).days > 200: return None
    oi, da, ocf, ni, fz = (o.ceyrek(x) for x in (TS.OI, TS.DA, TS.OCF, TS.NI, FAIZ))
    g = {k: {'units': {'USD': [dict(filed=a, end=e, val=v, form='10-K', **({'start': b} if b else {})) for a, b, e, v in h[k].get('USD', ()) if a <= asof]}} for k in SF.CAP + SF.CAP_OG + SF.CAP_DIGER + SF.CAP_EK if k in h}
    cap = SF.capex(g, SF.quarterly); r = dict(t=t, filed=asof, son=son.isoformat()); borcsuz = None
    for i in range(4):      # i yıl önceki 12 ay
        d = son - dt.timedelta(days=round(365.25 * i)); R, C, K = ttm(rev, son, i), ttm(ocf, son, i), ttm(cap, son, i)
        r[f'rev{i}'], r[f'fcf{i}'], r[f'ni{i}'], r[f'oi{i}'] = R, C - K, ttm(ni, son, i), ttm(oi, son, i)
        if i == 3: continue
        b = topla(o.bilanco(D1, d), o.bilanco(D2, d)); b = b if sayi(b) else o.bilanco(D3, d)
        if not sayi(b):
            f = ttm(fz, son, i); borcsuz = not sayi(f) or (sayi(R) and R > 0 and abs(f) < .001 * R)
            if borcsuz: b = 0.0
        r[f'borc{i}'] = b; r[f'nakit{i}'] = topla(o.bilanco(TS.C1, d), o.bilanco(C2, d)); r[f'oz{i}'] = o.bilanco(TS.EQ, d)
    r['da0'] = ttm(da, son)
    # ağırlıklı seyreltilmiş hisse sayısı: dosyalandığı günden asof'a kadarki bölünmelerle düzeltilir
    wd = {}
    for x in o.fs(TS.WD, 'shares')[:1]:
        for f, b, e, v in x:
            if b and 80 <= (SF.D(e) - SF.D(b)).days <= 100 and v > 0: wd[e] = (f, v)      # dosyalama sırasında gezilir: en son dosyalanan kalır
    def hisse(i):
        d = son - dt.timedelta(days=round(365.25 * i)); L = [(abs((SF.D(e) - d).days), e) for e in wd if abs((SF.D(e) - d).days) <= 100]      # 4. çeyrek ayrı yazılmaz: ±1 çeyrek
        if not L: return nan
        f, v = wd[min(L)[1]]
        for x, k in bol:
            if f < x <= asof: v *= k
        return v
    for i in (0, 1, 3): r[f'hs{i}'] = hisse(i)
    return r


def is_(a):
    t, g, bol = a; h = hazirla(g); gun = sorted({r[0] for v in h.values() for L in v.values() for r in L if r[0] >= '2010-03-01'}); out = []
    for d in gun:
        x = ozet(t, h, d, bol)
        if x: out.append(x)
    return out


def olcut(X, mc, peg=False):
    """X: sütunlar/diziler sözlüğü; mc: piyasa değeri. Döner: puan, bayraklar ve parçalar (ON_KAYIT.md)."""
    I = lambda x, xp, fp: np.where(np.isfinite(x), np.interp(np.nan_to_num(x), xp, fp), nan)
    with np.errstate(all='ignore'):
        X = dict(X); v = lambda k: np.asarray(X[k], float)
        for k in ('hs1', 'hs3'): o = v('hs0') / v(k); X[k] = np.where((o > .1) & (o < 10), v(k), nan)      # 10 kattan büyük sıçrama: bin/adet birim karışıklığı → bilinmiyor
        L = []
        for i in range(3):
            s = v(f'oz{i}') + v(f'borc{i}') - np.nan_to_num(v(f'nakit{i}')); q = v(f'oi{i}'); y = np.where(s > 0, 79 * q / s, np.where(q > 0, 20., 0.)); y = np.clip(y, -50, 100); y = np.where(np.isfinite(s) & np.isfinite(q), y, nan); L.append(y)
        A = np.array(L); n = np.isfinite(A).sum(0); roic = np.where(n > 0, np.nansum(A, 0) / np.maximum(n, 1), nan)
        S_r = np.where(roic < 5, 0, I(roic, [5, 10, 15, 20], [30, 60, 80, 100])); S_r = np.where(np.isfinite(roic), S_r, nan)
        f0, f1, f3 = v('fcf0'), v('fcf1'), v('fcf3'); marj = np.where(v('rev0') > 0, f0 / v('rev0') * 100, nan)
        S_m = np.where(np.isfinite(marj), np.where(marj < 0, 0, I(marj, [0, 5, 12, 20], [15, 45, 75, 100])), nan)
        yy = np.where(f3 > 0, (np.maximum(f0, 0) / f3) ** (1 / 3) - 1, np.where(f1 > 0, f0 / f1 - 1, nan)) * 100
        S_g = np.where(f0 < 0, 0, np.where(np.isfinite(yy), np.where(yy < 0, 0, I(yy, [0, 8, 15], [40, 70, 100])), nan)); S_f = np.where(np.isfinite(S_g), .6 * S_m + .4 * S_g, S_m)
        nb = v('borc0') - np.nan_to_num(v('nakit0')); fv = v('oi0') + v('da0'); kat = np.where(fv > 0, nb / fv, nan)
        S_b = np.where(~np.isfinite(nb), nan, np.where(np.isfinite(fv), np.where(fv > 0, np.where(nb < 0, 100, I(kat, [0, 1, 2, 3.5, 6], [99, 85, 65, 30, 0])), np.where(nb < 0, 29, 0)), np.where(nb < 0, 100, nan)))
        e0, e1, e3 = v('ni0') / v('hs0'), v('ni1') / v('hs1'), v('ni3') / v('hs3'); eg = np.where(e3 > 0, (np.maximum(e0, 0) / e3) ** (1 / 3) - 1, np.where(e1 > 0, e0 / e1 - 1, nan)) * 100
        PG = np.where((e0 > 0) & (eg > 0), mc / v('ni0') / eg, nan); S_p = np.where(v('ni0') <= 0, 0, np.where(np.isfinite(eg) & np.isfinite(mc), np.where(eg <= 0, 0, np.where(PG > 3, 0, I(PG, [0, 1, 1.5, 2, 3], [100, 90, 70, 45, 20]))), nan))
        P = [(S_r, .30), (S_f, .25), (S_b, .25)]; yeter = sum(np.isfinite(p) for p, _ in P) >= 2
        if peg: P.append((S_p, .20))
        w = sum(np.where(np.isfinite(p), a, 0) for p, a in P); puan = np.where(yeter, sum(np.nan_to_num(p) * a for p, a in P) / np.maximum(w, 1e-9), nan)
        b_n = (f0 < 0) & (f1 < 0); b_b = (kat > 4.5) | ((fv <= 0) & (nb > 0)); hart = np.where(v('hs3') > 0, v('hs0') / v('hs3') - 1, nan) * 100; b_h = hart > 20
        puan = np.where((b_n | b_b) & np.isfinite(puan), np.minimum(puan, 55), puan)
    return dict(puan=puan, bayrak=b_n | b_b | b_h, b_nakit=b_n, b_borc=b_b, b_hisse=b_h, roic=roic, fcf_marj=marj, fcf_buyume=yy, borc_favok=kat, peg=PG, hisse_artis=hart, S_roic=S_r, S_fcf=S_f, S_borc=S_b, S_peg=S_p)


if __name__ == '__main__':
    V = os.path.abspath(sys.argv[1]); C = pd.read_pickle(f'{V}/rehber_sec.pkl'); P = pd.read_pickle(f'{V}/fiyat.pkl'); out = []
    bol = {t: [(str(x.date()), float(k)) for x, k in P[t]['Stock Splits'].items() if k and k > 0 and k != 1 and (k >= 1.2 or k <= .84)] if t in P else [] for t in C}
    with mp.Pool(int(os.environ.get('CPU', '4'))) as pool:
        for i, x in enumerate(pool.imap_unordered(is_, [(t, v['g'], bol[t]) for t, v in C.items()], chunksize=2)):
            out += x
            if i % 200 == 0: print(i, len(out), flush=True)
    X = pd.DataFrame(out); X['fin'] = X.t.map({t: finans(v['sic']) for t, v in C.items()}); X.to_pickle(f'{V}/rehber_temel.pkl')
    s = X.sort_values('filed').groupby('t').tail(1); print('bitti', len(X), 'özet', X.t.nunique(), 'hisse; finans', int(s.fin.sum())); print(X.notna().mean().round(2).to_string())
