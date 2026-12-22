"""3. adım: her dosyalama gününde o an bilinen temel veri özeti (sinama_abd/temel_sinama.anlik ile aynı okuma) + denetim alanları.
Kullanım: python temel.py VERI_KLASORU   → temel.pkl (o günkü sürüm), temel_revize.pkl (İLERİ BAKMALI kıyas: aynı dönemlerin sonradan düzeltilmiş son değerleri)
Satır: t, filed (bu günden itibaren bilinir), son (son çeyrek sonu), kalemler."""
import os, sys, datetime as dt, multiprocessing as mp, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(os.path.dirname(HERE)); sys.path[:0] = [ENG, os.path.join(ENG, 'sinama_abd')]
V = os.path.abspath(sys.argv[1])
import temel_sinama as TS
import sec_fund as SF
FAIZ = ['InterestExpense', 'InterestExpenseDebt', 'InterestExpenseNonoperating', 'InterestPaidNet']
FORM = ('10-Q', '10-K', '20-F', '40-F', '6-K')


def ttm(q, son, geri=0):
    """son'dan geri*4 çeyrek önce biten 4 çeyreğin toplamı; dört çeyrek eksiksiz değilse nan."""
    e0 = SF.D(son); v = []
    for k in range(4):
        hedef = e0 - dt.timedelta(days=round(91.31 * (k + 4 * geri)))
        x = [q[e] for e in q if abs((SF.D(e) - hedef).days) <= 20]
        if not x: return np.nan
        v.append(x[0])
    return float(sum(v))


def an(fs, son, geri_gun=0, tol=20):
    """Bilanço kalemi: son - geri_gun tarihine en yakın (±tol gün) kaydın en son dosyalanan değeri; yoksa nan."""
    h = SF.D(son) - dt.timedelta(days=geri_gun); L = [f for f in fs if 'start' not in f and abs((SF.D(f['end']) - h).days) <= tol]
    return float(max(L, key=lambda f: (f['end'], f['filed']))['val']) if L else np.nan


def topla(*x):
    x = [v for v in x if v == v]; return float(sum(x)) if x else np.nan


def gelir(g):
    """Çeyreklik gelir: canlı kodun seçtiği etiket; eksik çeyrekler diğer gelir etiketlerinden (2018'de muhasebe standardı değişince etiket değişti,
    canlı okuma tek etikete baktığı için o yıl hisselerin dörtte biri 12 aylık gelirsiz kalıyordu). Örtüşen çeyrekte %10'dan fazla ayrışan etiket alınmaz."""
    s0 = SF._secilen(g, TS.REV); q = SF.quarterly(SF._facts(g, [s0])) if s0 else {}
    yakin = lambda d, e: next((d[x] for x in d if abs((SF.D(x) - SF.D(e)).days) <= 10), None)
    for n in TS.REV:
        if n == s0 or n not in g: continue
        q2 = SF.quarterly(SF._facts(g, [n])); ort = [(v, yakin(q, e)) for e, v in q2.items() if yakin(q, e)]
        if any(abs(a / b - 1) > 0.10 for a, b in ort): continue
        q = {**{e: v for e, v in q2.items() if yakin(q, e) is None}, **q}
    return q


def ozet(t, g0, asof):
    f = TS.anlik(g0, asof, t)
    if not f: return None
    g = TS.pit(g0, asof); F = lambda n, u='USD': SF._facts(g, n, u); Q = f['Q']
    rev = gelir(g); son = max(SF.quarterly(F(TS.REV))); onc = next((rev[e] for e in rev if 350 <= (SF.D(son) - SF.D(e)).days <= 380), np.nan)
    wd = [r for r in F(TS.WD, 'shares') if 'start' in r and 80 <= (SF.D(r['end']) - SF.D(r['start'])).days <= 100]
    shf = max((r for r in wd), key=lambda r: (r['end'], r['filed']))['filed'] if wd else None      # hisse sayısının dosyalandığı gün (sonraki bölünme düzeltmesi için)
    oi = SF.quarterly(F(TS.OI)); ocf = SF.quarterly(F(TS.OCF)); cap = SF.capex(g, SF.quarterly); fz = SF.quarterly(F(FAIZ)); da = SF.quarterly(F(TS.DA))
    d1, d2, c1, c2, eq = (F(n) for n in (TS.D1, TS.D2, TS.C1, TS.C2, TS.EQ))
    ocf_t, cap_t = ttm(ocf, son), ttm(cap, son)
    return dict(t=t, filed=asof, son=son, yoy=(rev[son] / onc - 1) * 100 if onc > 0 else np.nan, rev_ttm=ttm(rev, son), yoy_canli=float(Q.yoy.iloc[0]), rev_ttm_canli=f['rev_ttm'], ni_ttm=f['ni_ttm'], fcf_ttm=f['fcf_ttm'], shares=f['shares'], sh4=f['sh4'], sh_filed=shf,
                cash=f['cash'], debt=f['debt'], equity=f['equity'],
                # aşağıdakiler yalnız denetim ve yeni süzgeçler için (dönemi tutan kayıt şart, eski kalem taşınmaz)
                cash_t=topla(an(c1, son), an(c2, son)), debt_t=topla(an(d1, son), an(d2, son)), equity_t=an(eq, son),
                debt_1y=topla(an(d1, son, 365), an(d2, son, 365)), rev_ttm_1y=ttm(rev, son, 1), rev_ttm_3y=ttm(rev, son, 3),
                oi_ttm=ttm(oi, son), da_ttm=ttm(da, son), faiz_ttm=ttm(fz, son), ocf_ttm=ocf_t, fcf2_ttm=ocf_t - cap_t, fcf2_1y=ttm(ocf, son, 1) - ttm(cap, son, 1))


def revize(g):
    """İleri bakmalı sürüm: her dönem için ilk dosyalama günü korunur, değer en son düzeltilmiş değerle değiştirilir."""
    out = {}
    for k, v in g.items():
        out[k] = {'units': {}}
        for u, L in v['units'].items():
            L = [f for f in L if f.get('form', '').startswith(FORM)]; sonra = {}
            for f in L:
                a = (f.get('start'), f['end'])
                if a not in sonra or f['filed'] > sonra[a]['filed']: sonra[a] = f
            out[k]['units'][u] = [{**f, 'val': sonra[(f.get('start'), f['end'])]['val']} for f in L]
    return out


def is_(a):
    t, g = a; gun = set()
    for v in g.values():
        for L in v['units'].values(): gun |= {f['filed'] for f in L if f.get('form', '').startswith(FORM)}
    gun = sorted(x for x in gun if x >= '2009-06-01'); A, B, hata = [], [], 0; g2 = revize(g)
    for d in gun:
        for g_, L in ((g, A), (g2, B)):
            try:
                o = ozet(t, g_, d)
                if o: L.append(o)
            except (ValueError, KeyError, IndexError, ZeroDivisionError, TypeError): hata += 1
    return A, B, hata


if __name__ == '__main__':
    C = pd.read_pickle(f'{V}/sec.pkl'); A, B, hata = [], [], 0
    with mp.Pool(int(os.environ.get('CPU', '4'))) as pool:
        for k, (a, b, h) in enumerate(pool.imap_unordered(is_, C.items(), chunksize=2)):
            A += a; B += b; hata += h
            if k % 100 == 0: print(k, len(A), hata, flush=True)
    pd.DataFrame(A).to_pickle(f'{V}/temel.pkl'); pd.DataFrame(B).to_pickle(f'{V}/temel_revize.pkl'); print('bitti', len(A), 'özet', pd.DataFrame(A).t.nunique(), 'hisse, hata', hata)
