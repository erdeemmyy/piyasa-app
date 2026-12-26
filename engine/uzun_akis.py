"""Uzun vade / Agresif: para akışı, fon ve içeriden (yönetici/ortak) alım verisi — erdem 16 Ara 2026:
"hikâyesi güzel olsun, paralar oraya doğru akmaya başlamış mı, fonlar ya da büyük şirket sahipleri alım yapmış mı bak".

Kaynak: Yahoo quoteSummary (insiderTransactions = SEC Form 4 özetleri, institutionOwnership / fundOwnership = 13F ve fon
bildirimleri, majorHoldersBreakdown) + günlük fiyat/hacim (yfinance) + funds.json (10 ünlü fonun 13F alımları).
Bu bir BİLGİ katmanıdır, sınanmış bir alım kuralı değildir (geçmiş içeriden alım verisi tarih tarih elimizde yok).

Ölçütler (her biri evet/hayır):
  akış    : son 3 ayın günlük ortalama işlem hacmi ($) önceki 9 ayın ≥1,3 katı VE son 3 ayda hacmin ≥%55'i yükselen günlerde
  fon     : en büyük 10 kurumsal sahipten en az 6'sı son bildirimde payını artırmış, ya da 10 ünlü fondan biri son 13F'te almış
  içeriden: son 6 ayda en az bir yönetici/ortak borsadan kendi parasıyla almış (Form 4 "Purchase"; hediye, opsiyon, prim sayılmaz)
"""
import time, json, os

QS = 'https://query2.finance.yahoo.com/v10/finance/quoteSummary/'
MODS = 'insiderTransactions,institutionOwnership,fundOwnership,majorHoldersBreakdown,price,financialData,defaultKeyStatistics,summaryDetail'
GUN6 = 183 * 86400


def _r(x):
    if isinstance(x, dict): x = x.get('raw')
    try:
        x = float(x); return x if x == x else None
    except Exception: return None


def _ozet(Y, t):
    for dene in range(3):
        try:
            j = Y.get_raw_json(QS + t, params={'modules': MODS, 'formatted': 'false'})
            res = ((j or {}).get('quoteSummary') or {}).get('result')
            return res[0] if res else {}
        except Exception as e:
            if '404' in str(e): return {}
            time.sleep(2 + 3 * dene)
    return None


def _icerden(q, simdi):
    al, sat = [], []
    for x in ((q.get('insiderTransactions') or {}).get('transactions') or []):
        e = _r(x.get('startDate')) or 0
        if e < simdi - GUN6: continue
        tx = (x.get('transactionText') or '').lower()
        v = _r(x.get('value')) or 0; ad = (x.get('filerName') or '').title(); unv = x.get('filerRelation') or ''
        if tx.startswith('purchase'): al.append((v, ad, unv))
        elif tx.startswith('sale'): sat.append(v)
    al.sort(reverse=True)
    return dict(al_n=len(al), al_usd=round(sum(a[0] for a in al)), al_kim=[dict(ad=a[1], rol=a[2], usd=round(a[0])) for a in al[:2]],
                sat_n=len(sat), sat_usd=round(sum(sat)))


def _kurum(q, mod):
    L = ((q.get(mod) or {}).get('ownershipList') or [])[:10]
    ch = [_r(x.get('pctChange')) for x in L]; ch = [c for c in ch if c is not None]
    return dict(n=len(ch), art=sum(1 for c in ch if c > 0.02), azal=sum(1 for c in ch if c < -0.02),
                ilk=[dict(ad=x.get('organization'), deg=round(100 * (_r(x.get('pctChange')) or 0))) for x in L[:3]])


def _unlu(t, funds):
    out = []
    for k, v in (funds or {}).items():
        if not isinstance(v, dict): continue
        for b in v.get('buys') or []:
            if b.get('t') == t: out.append(dict(fon=k, tur=b.get('kind'), usd=round(b.get('usd') or 0), donem=v.get('period')))
    return out


def _akis(df):
    """df: tek hissenin günlük Close/Volume serisi (en az ~1 yıl)."""
    try:
        df = df.dropna()
        if len(df) < 200: return None
        dv = df['Close'] * df['Volume']; son = dv.iloc[-63:]; once = dv.iloc[-252:-63]
        kat = float(son.mean() / once.mean()) if once.mean() > 0 else None
        up = df['Close'].diff().iloc[-63:] > 0
        pay = float(df['Volume'].iloc[-63:][up].sum() / df['Volume'].iloc[-63:].sum())
        g3 = float(df['Close'].iloc[-1] / df['Close'].iloc[-64] - 1)
        return dict(hacim_kat=round(kat, 2) if kat else None, yukari_pay=round(pay, 2), g3=round(100 * g3, 1))
    except Exception:
        return None


def _teknik(df):
    """Günlük kapanıştan teknik durum: 50/200 gün ortalaması, 52 hafta zirvesine uzaklık, RSI14, 1 ay ve 12 ay getiri."""
    try:
        c = df['Close'].dropna()
        if len(c) < 200: return None
        px = float(c.iloc[-1]); s50 = float(c.iloc[-50:].mean()); s200 = float(c.iloc[-200:].mean()); z = float(c.iloc[-252:].max())
        d = c.diff().iloc[-15:]; up = d.clip(lower=0).mean(); dn = (-d.clip(upper=0)).mean()
        rsi = 100.0 if dn == 0 else 100 - 100 / (1 + up / dn)
        g1 = px / float(c.iloc[-22]) - 1; g12 = px / float(c.iloc[-min(len(c), 253)]) - 1
        return dict(px=round(px, 2), s50=round(s50, 2), s200=round(s200, 2), zirve=round(px / z - 1, 3), rsi=round(float(rsi)), g1=round(g1, 3), g12=round(g12, 3))
    except Exception:
        return None


def oneri(tk):
    """Haftalık öneri etiketi (erdem 16 Ara 2026 20:36 UTC isteği; kural Claude'un, geçmişte sınanmadı).
    AL: fiyat 200 gün ortalamasının üstünde ve RSI < 75. KADEMELİ AL: 200 gün üstünde ama aşırı alımda (RSI ≥ 75),
    ya da 200 gün altında ama 50 gün üstünde (dipten toparlanma). İZLE: 50 ve 200 gün ortalamasının altında (düşen trend)."""
    if not tk: return None
    p, s50, s200, r = tk['px'], tk['s50'], tk['s200'], tk['rsi']
    if p >= s200: return 'AL' if r < 75 else 'KADEMELİ AL'
    if p >= s50: return 'KADEMELİ AL'
    return 'İZLE'


def teknik_metin(tk, en=False):
    if not tk: return ''
    p, s50, s200, r = tk['px'], tk['s50'], tk['s200'], tk['rsi']
    if p >= s50 >= s200 or (p >= s200 and p >= s50): d = 'rising trend: above 50- and 200-day averages' if en else 'yükselen trend: 50 ve 200 günlük ortalamanın üstünde'
    elif p >= s200: d = 'pullback in an uptrend: below 50-day, above 200-day' if en else 'yükselen trendde düzeltme: 50 günlüğün altında, 200 günlüğün üstünde'
    elif p >= s50: d = 'recovering from a low: above 50-day, below 200-day' if en else 'dipten toparlanma: 50 günlüğün üstünde, 200 günlüğün altında'
    else: d = 'falling trend: below 50- and 200-day averages' if en else 'düşen trend: 50 ve 200 günlük ortalamanın altında'
    f = (lambda x: f"{x * 100:+.0f}%") if en else (lambda x: f"%{x * 100:+.0f}".replace('%+', '+%').replace('%-', '−%'))
    if en:
        ek = f"RSI {r}{' (overbought)' if r >= 75 else ' (oversold)' if r <= 30 else ''} · {f(tk['zirve'])} from 52-week high · 1 month {f(tk['g1'])}, 12 months {f(tk['g12'])} · 50-day {tk['s50']}, 200-day {tk['s200']}"
    else:
        ek = f"RSI {r}{' (aşırı alım)' if r >= 75 else ' (aşırı satım)' if r <= 30 else ''} · 52 hafta zirvesine {f(tk['zirve'])} · 1 ay {f(tk['g1'])}, 12 ay {f(tk['g12'])} · 50 gün {str(tk['s50']).replace('.', ',')}, 200 gün {str(tk['s200']).replace('.', ',')}"
    return (d[0].upper() + d[1:]) + ' · ' + ek


def cek(tickers, funds_fn='funds.json'):
    """{t: dict(akis, ic, kurum, fon, unlu, isaret=[...], n)}; hata olursa boş sözlük (uygulama bölümü gizler)."""
    try:
        import yfinance as yf
        from yfinance.data import YfData
    except Exception:
        return {}
    simdi = time.time(); Y = YfData()
    try: funds = json.load(open(funds_fn)) if os.path.exists(funds_fn) else {}
    except Exception: funds = {}
    try:
        H = yf.download(list(tickers) + ['SPY'], period='13mo', interval='1d', group_by='ticker', auto_adjust=True, progress=False, threads=True)
    except Exception:
        H = None
    spy = _akis(H['SPY']) if H is not None and 'SPY' in H.columns.get_level_values(0) else None
    out = {}
    for t in tickers:
        q = _ozet(Y, t)
        if q is None: continue
        a = _akis(H[t]) if H is not None and t in H.columns.get_level_values(0) else None
        tk = _teknik(H[t]) if H is not None and t in H.columns.get_level_values(0) else None
        ic = _icerden(q, simdi); ku = _kurum(q, 'institutionOwnership'); fo = _kurum(q, 'fundOwnership'); un = _unlu(t, funds)
        mh = q.get('majorHoldersBreakdown') or {}
        isaret = []
        if a and (a['hacim_kat'] or 0) >= 1.3 and a['yukari_pay'] >= 0.55: isaret.append('akis')
        if (ku['n'] >= 6 and ku['art'] >= 6) or any(u['tur'] in ('yeni', 'arttırdı', 'artırdı') for u in un): isaret.append('fon')
        if ic['al_n'] >= 1: isaret.append('ic')
        out[t] = dict(akis=a, spy_g3=spy and spy['g3'], ic=ic, kurum=ku, fon=fo, unlu=un,
                      kurum_pay=_r(mh.get('institutionsPercentHeld')), ic_pay=_r(mh.get('insidersPercentHeld')),
                      mcap=_r((q.get('price') or {}).get('marketCap')), temel=_temel(q), teknik=tk, isaret=isaret, n=len(isaret))
        time.sleep(0.3)
    return out


def _temel(q):
    """Temel ve piyasa ölçüleri (Yahoo): gelir büyümesi, ileriye dönük F/K, F/S, analist ortalama hedefi, 200 gün ortalamasına uzaklık, nakit/borç, açığa satış."""
    fd = q.get('financialData') or {}; ks = q.get('defaultKeyStatistics') or {}; sd = q.get('summaryDetail') or {}
    px = _r(fd.get('currentPrice')); tm = _r(fd.get('targetMeanPrice')); m200 = _r(sd.get('twoHundredDayAverage'))
    fpe = _r(sd.get('forwardPE')) or _r(ks.get('forwardPE'))
    return dict(buyume=_r(fd.get('revenueGrowth')), fpe=fpe, ps=_r(sd.get('priceToSalesTrailing12Months')),
                hedef=round(tm / px - 1, 3) if tm and px else None, analist=_r(fd.get('numberOfAnalystOpinions')),
                trend=round(px / m200 - 1, 3) if px and m200 else None, nakit=_r(fd.get('totalCash')), borc=_r(fd.get('totalDebt')),
                aciga=_r(ks.get('shortPercentOfFloat')), brut=_r(fd.get('grossMargins')))


def temel_puan(d):
    """Temel puanı (0-35) ve parçaları. Büyüme 8, değerleme 8, analist hedefi 7, trend 6, bilanço 6; açığa satış >%20 ise −2.
    Eşikler Claude'un seçimi (16 Ara 2026), geçmişte sınanmadı."""
    t = (d or {}).get('temel') or {}
    b = t.get('buyume'); fpe = t.get('fpe'); ps = t.get('ps'); h = t.get('hedef'); tr = t.get('trend')
    nk = t.get('nakit'); br = t.get('borc'); ac = t.get('aciga')
    p = {}   # eksik veri puan almaz (0); gerçek sıfır ayrı (denetim #8, 20 Ara)
    p['buyume'] = 0 if b is None else 8 if b >= 0.5 else 6 if b >= 0.25 else 4 if b >= 0.10 else 2 if b >= 0 else 0
    if fpe is not None and fpe > 0:
        p['deger'] = 8 if fpe <= 12 else 6 if fpe <= 20 else 4 if fpe <= 35 else 1
    else:
        p['deger'] = 0 if ps is None else 6 if ps <= 3 else 4 if ps <= 8 else 2 if ps <= 20 else 0
    p['hedef'] = 0 if h is None else 7 if h >= 0.6 else 5 if h >= 0.3 else 3 if h >= 0.1 else 1 if h >= 0 else 0
    p['trend'] = 0 if tr is None else 6 if 0 <= tr <= 0.3 else 4 if tr > 0.3 else 3 if tr >= -0.15 else 1
    if nk is None or br is None: p['bilanco'] = 0                       # nakit ya da borç bilinmiyor
    else: p['bilanco'] = 6 if nk >= br else 3 if br <= 2 * nk else 0
    p['aciga'] = -2 if (ac or 0) > 0.2 else 0
    return max(0, sum(p.values())), p


def puan(d):
    """Para akışı puanı (0-50): işaretler (para girişi 12, fonlar 10, içeriden alım 12, büyük alım +3) + hacim artışı (≤7) + yükselen gün hacim payı (≤6)."""
    if not d: return 0.0
    a = d.get('akis') or {}; ic = d.get('ic') or {}; i = d.get('isaret') or []
    s = 12 * ('akis' in i) + 10 * ('fon' in i) + 12 * ('ic' in i) + (3 if (ic.get('al_usd') or 0) >= 1e6 else 0)
    s += max(0.0, min(7.0, 7 * ((a.get('hacim_kat') or 0) - 1)))
    s += max(0.0, min(6.0, 6 * ((a.get('yukari_pay') or 0) - 0.45) / 0.15))
    return round(min(50.0, s), 1)


def metin(d, en=False):
    """Kısa tek satır: uygulamada hisse notunun altında."""
    if not d: return ''
    p = []
    a = d.get('akis')
    if a and a.get('hacim_kat'):
        k = f"{a['hacim_kat']:.1f}".replace('.', ',') if not en else f"{a['hacim_kat']:.1f}"
        p.append((f"volume {k}x (3m vs prior 9m), {round(a['yukari_pay'] * 100)}% on up days" if en else
                  f"hacim {k} kat (3 ay / önceki 9 ay), yükselen günlerin hacim payı %{round(a['yukari_pay'] * 100)}"))
    ku = d.get('kurum') or {}
    if ku.get('n'):
        p.append(f"top {ku['n']} institutions: {ku['art']} added, {ku['azal']} cut" if en else f"en büyük {ku['n']} kurum: {ku['art']} artırdı, {ku['azal']} azalttı")
    for u in (d.get('unlu') or [])[:2]:
        p.append(f"{u['fon']} {('bought' if en else u['tur'])} (13F)")
    ic = d.get('ic') or {}
    if ic.get('al_n'):
        usd = ic['al_usd']; s = f"{usd / 1e6:.1f}M$" if usd >= 1e6 else f"{round(usd / 1e3)}K$"
        p.append(f"insider buys 6m: {ic['al_n']} ({s})" if en else f"içeriden alım 6 ay: {ic['al_n']} ({s.replace('.', ',')})")
    elif ic.get('sat_n'):
        p.append(f"insiders: no buys, {ic['sat_n']} sales in 6m" if en else f"içeriden: alım yok, 6 ayda {ic['sat_n']} satış")
    return ' · '.join(p)


if __name__ == '__main__':
    import sys
    T = sys.argv[1:] or ['AMKR', 'ONTO']
    R = cek(T)
    for t, d in R.items(): print(t, d['isaret'], '|', metin(d))
