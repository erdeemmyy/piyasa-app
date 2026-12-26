"""Piyasa durumu (Türkçe yorum) + sektör rotasyonu (para nereye kaydı) + haberler (Türkçe) -> docs/data/market.json
app_build.py'den SONRA çalışır: haber kapsamı summary.json'daki hisselerdir (izleme listesi, işlem listeleri, uzun vade, riskli).
Hiçbir adım zorunlu değil: veri/çeviri gelmezse o bölüm boş ya da İngilizce kalır, uygulama çalışmaya devam eder."""
import sys, os, json, math, re, time, html, datetime as dt, warnings, logging
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pandas as pd, requests
warnings.filterwarnings('ignore'); logging.getLogger('yfinance').setLevel(logging.CRITICAL)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wl_list import WL
OUT = sys.argv[1] if len(sys.argv) > 1 else '../docs/data'
UA = {'User-Agent': 'Mozilla/5.0 (piyasa-app)'}

# ---------------------------------------------------------------- evrenler
SECTORS = [  # (ETF, Türkçe ad, grup)
    ('XLK', 'Teknoloji', 'Büyüme'), ('SMH', 'Yarı iletken', 'Büyüme'), ('IGV', 'Yazılım', 'Büyüme'),
    ('XLC', 'İletişim', 'Büyüme'), ('XLY', 'Tüketici (döngüsel)', 'Döngüsel'), ('XLF', 'Finans', 'Döngüsel'),
    ('KRE', 'Bölgesel bankalar', 'Döngüsel'), ('XLI', 'Sanayi', 'Döngüsel'), ('ITA', 'Savunma & havacılık', 'Döngüsel'),
    ('XLB', 'Hammadde', 'Döngüsel'), ('XLE', 'Enerji', 'Döngüsel'), ('XLU', 'Kamu hizmetleri', 'Defansif'),
    ('URA', 'Nükleer / uranyum', 'Tema'), ('XLV', 'Sağlık', 'Defansif'), ('XBI', 'Biyoteknoloji', 'Tema'),
    ('XLP', 'Temel tüketim', 'Defansif'), ('XLRE', 'Gayrimenkul', 'Defansif'), ('IWM', 'Küçük şirketler (Russell 2000)', 'Genişlik'),
    ('BOTZ', 'Robotik & yapay zekâ', 'Tema'), ('TAN', 'Güneş enerjisi', 'Tema'), ('ARKK', 'İnovasyon (ARKK)', 'Tema'),
    ('GDX', 'Altın madencileri', 'Emtia'),
]
INDIC = [  # (sembol, ad, birim)
    ('SPY', 'S&P 500', ''), ('QQQ', 'Nasdaq-100', ''), ('DIA', 'Dow Jones', ''), ('IWM', 'Russell 2000', ''),
    ('^VIX', 'VIX (korku endeksi)', 'p'), ('^TNX', 'ABD 10 yıllık faiz', '%'), ('DX-Y.NYB', 'Dolar endeksi (DXY)', ''),
    ('CL=F', 'Ham petrol (WTI)', '$'), ('GC=F', 'Altın (ons)', '$'), ('BTC-USD', 'Bitcoin', '$'),
]
SECT_NAME = {t: n for t, n, _ in SECTORS}

def clean(o):
    if isinstance(o, dict): return {str(k): clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)): return [clean(v) for v in o]
    if isinstance(o, (np.floating, float)): return None if (math.isnan(o) or math.isinf(o)) else round(float(o), 4)
    if isinstance(o, np.integer): return int(o)
    if isinstance(o, np.bool_): return bool(o)
    return o

# ---------------------------------------------------------------- fiyat verisi
def download(tickers):
    import yfinance as yf
    D = {}
    try:
        x = yf.download(tickers, period='1y', interval='1d', auto_adjust=True, group_by='ticker', progress=False, threads=True)
        for t in tickers:
            try:
                d = x[t][['Open', 'High', 'Low', 'Close', 'Volume']].dropna(subset=['Close'])
                if len(d) > 30: D[t] = d
            except Exception: pass
    except Exception as e: print('fiyat indirilemedi:', e)
    return D

def chg(c, n):
    return (c.iloc[-1] / c.iloc[-1 - n] - 1) * 100 if len(c) > n else np.nan

def perf(d):
    c = d.Close
    return dict(close=c.iloc[-1], d1=chg(c, 1), w1=chg(c, 5), m1=chg(c, 21), m3=chg(c, 63),
                a50=bool(c.iloc[-1] > c.rolling(50).mean().iloc[-1]), a200=bool(len(c) >= 200 and c.iloc[-1] > c.rolling(200).mean().iloc[-1]))

def cmf(d, n=20):
    rng = (d.High - d.Low).replace(0, np.nan)
    mfm = ((d.Close - d.Low) - (d.High - d.Close)) / rng
    return float((mfm * d.Volume).rolling(n).sum().iloc[-1] / d.Volume.rolling(n).sum().iloc[-1])

def sector_table(D):
    spy = D.get('SPY')
    if spy is None: return []
    out = []
    for t, name, grp in SECTORS:
        d = D.get(t)
        if d is None or len(d) < 80: continue
        j = d.index.intersection(spy.index); c = d.Close.loc[j]; s = spy.Close.loc[j]
        rs = c / s
        ratio = 100 * rs / rs.rolling(50).mean()          # JdK RS-Ratio yaklaşımı
        mom = 100 * ratio / ratio.shift(10)                # RS-Momentum
        r, m = ratio.iloc[-1], mom.iloc[-1]
        quad = 'Lider' if r >= 100 and m >= 100 else 'Zayıflıyor' if r >= 100 else 'Toparlanıyor' if m >= 100 else 'Geride'
        p = perf(d.loc[j]); ps = perf(spy.loc[j])
        dv = (d.Close * d.Volume)
        vr = float(dv.iloc[-5:].mean() / dv.iloc[-50:].mean()) if dv.iloc[-50:].mean() > 0 else np.nan   # 5g / 50g işlem hacmi
        cf = cmf(d.loc[j])
        rs1w = p['w1'] - ps['w1']; rs1m = p['m1'] - ps['m1']
        # para akışı skoru: göreli getiri (1H ağırlıklı) + hacim artışı + CMF
        flow = 0.5 * rs1w + 0.3 * rs1m / 2 + 4 * cf + (2 * (vr - 1) if rs1w > 0 else -2 * (vr - 1))
        out.append(dict(t=t, name=name, grp=grp, **p, rs1w=rs1w, rs1m=rs1m, ratio=r, mom=m, quad=quad, vr=vr, cmf=cf, flow=flow))
    out.sort(key=lambda x: -x['flow'])
    return out

def f1(v): return f"{v:+.1f}".replace('.', ',') if v is not None and not (isinstance(v, float) and math.isnan(v)) else '—'

def rotation_text(sec):
    if not sec: return []
    inn = [s for s in sec if s['flow'] > 0][:4]; out = [s for s in sec[::-1] if s['flow'] < 0][:4]
    L = []
    if inn: L.append('Para girişi (son 1 hafta, S&P 500\'e göre): ' + ', '.join(f"{s['name']} ({f1(s['rs1w'])} puan)" for s in inn) + '.')
    if out: L.append('Para çıkışı: ' + ', '.join(f"{s['name']} ({f1(s['rs1w'])} puan)" for s in out) + '.')
    grp = {}
    for s in sec: grp.setdefault(s['grp'], []).append(s['rs1m'])
    g = {k: np.nanmean(v) for k, v in grp.items()}
    off, on = g.get('Defansif', 0), np.nanmean([g.get('Büyüme', 0), g.get('Döngüsel', 0)])
    if on - off > 2: L.append('Risk iştahı yüksek: büyüme ve döngüsel sektörler son 1 ayda defansifleri geçiyor.')
    elif off - on > 2: L.append('Risk iştahı düşüyor: para defansif sektörlere (kamu hizmetleri, temel tüketim, sağlık) kayıyor.')
    else: L.append('Büyüme ve defansif sektörler arasında belirgin bir tercih yok; rotasyon seçici.')
    lead = [s['name'] for s in sec if s['quad'] == 'Lider'][:4]; rec = [s['name'] for s in sec if s['quad'] == 'Toparlanıyor'][:4]
    wk = [s['name'] for s in sec if s['quad'] == 'Zayıflıyor'][:4]
    if lead: L.append('Yükseliş trendindeki liderler: ' + ', '.join(lead) + '.')
    if rec: L.append('Toparlanmaya başlayanlar (izlenmeli): ' + ', '.join(rec) + '.')
    if wk: L.append('Liderlikten düşenler: ' + ', '.join(wk) + '.')
    return L

def breadth():
    try:
        D = pd.read_pickle('wl_daily.pkl'); a50 = a200 = n = 0
        for t, d in D.items():
            c = d.Close.dropna()
            if len(c) < 200 or t.endswith('-USD'): continue
            n += 1; a50 += c.iloc[-1] > c.rolling(50).mean().iloc[-1]; a200 += c.iloc[-1] > c.rolling(200).mean().iloc[-1]
        return dict(n=n, a50=100 * a50 / n if n else None, a200=100 * a200 / n if n else None)
    except Exception as e:
        print('genişlik hesaplanamadı', e); return {}

def overview_text(ind, sec, br):
    I = {x['t']: x for x in ind}; L = []
    spy, qqq, iwm = I.get('SPY'), I.get('QQQ'), I.get('IWM')
    if spy and qqq:
        tone = 'yükselişte' if spy['d1'] > 0.3 else 'düşüşte' if spy['d1'] < -0.3 else 'yatay'
        L.append(f"ABD piyasası son seansta {tone}: S&P 500 %{f1(spy['d1'])}, Nasdaq-100 %{f1(qqq['d1'])}"
                 + (f", Russell 2000 %{f1(iwm['d1'])}" if iwm else '') + f". Haftalık S&P %{f1(spy['w1'])}, aylık %{f1(spy['m1'])}.")
        tr = ('ana trend yukarı (200 günlük ortalamanın üstünde)' if qqq['a200'] else 'ana trend zayıf (200 günlük ortalamanın altında)')
        L.append(f"Nasdaq-100'de {tr}; kısa vadede {'50 günlük ortalamanın üstünde, momentum olumlu' if qqq['a50'] else '50 günlük ortalamanın altında, momentum zayıf'}.")
        if iwm and spy:
            dif = iwm['m1'] - spy['m1']
            if abs(dif) > 1.5: L.append(f"Küçük şirketler son 1 ayda S&P 500'ün {'önünde' if dif > 0 else 'gerisinde'} ({f1(dif)} puan): yükselişin genişliği {'artıyor' if dif > 0 else 'daralıyor, birkaç büyük hisseye bağlı'}.")
    vix = I.get('^VIX')
    if vix:
        v = vix['close']; lv = 'düşük, piyasa sakin' if v < 15 else 'normal' if v < 20 else 'yüksek, oynaklık arttı' if v < 28 else 'çok yüksek, panik bölgesi'
        L.append(f"VIX {v:.1f} ({lv}; haftalık %{f1(vix['w1'])}).".replace('.', ',', 1))
    tnx, dxy = I.get('^TNX'), I.get('DX-Y.NYB')
    if tnx:
        bp = (tnx['close'] - tnx['close'] / (1 + tnx['w1'] / 100)) * 100
        L.append(f"10 yıllık faiz %{tnx['close']:.2f} (haftalık {bp:+.0f} baz puan){'; yükselen faiz büyüme hisselerine baskı yapar' if bp > 8 else '; gerileyen faiz büyüme hisselerini destekler' if bp < -8 else ''}.".replace('.', ',', 1))
    if dxy: L.append(f"Dolar endeksi haftalık %{f1(dxy['w1'])}" + (', güçlenen dolar emtia ve gelişen piyasalar için olumsuz.' if dxy['w1'] > 1 else ', zayıflayan dolar riskli varlıklara destek.' if dxy['w1'] < -1 else '.'))
    oil, gold, btc = I.get('CL=F'), I.get('GC=F'), I.get('BTC-USD')
    em = [f"{n} %{f1(x['w1'])}" for n, x in (('petrol', oil), ('altın', gold), ('Bitcoin', btc)) if x]
    if em: L.append('Haftalık: ' + ', '.join(em) + '.')
    if br.get('n'):
        a50, a200 = br['a50'], br['a200']
        L.append(f"Piyasa genişliği: analiz evrenindeki {br['n']} hissede 50 günlük ortalama üstündekilerin oranı %{a50:.0f}, 200 günlük üstündekilerin oranı %{a200:.0f}"
                 + (' (geniş katılım, sağlıklı).' if a50 > 60 else ' (zayıf katılım, seçici ol).' if a50 < 40 else ' (orta katılım).'))
    if sec:
        ws = sorted(sec, key=lambda x: -(x['w1'] if x['w1'] == x['w1'] else -99))
        L.append(f"Haftanın en güçlü sektörü {ws[0]['name']} (%{f1(ws[0]['w1'])}), en zayıfı {ws[-1]['name']} (%{f1(ws[-1]['w1'])}).")
    return L

# ---------------------------------------------------------------- haberler
# Kelime sınırlı kalıplar: parça eşleşmesi yok ("Bargain" içindeki gain, "Executive" içindeki cut, "mission" içindeki miss sayılmaz)
POS = r"beat(?:s|en|ing)?|surg(?:e|es|ed|ing)|soar(?:s|ed|ing)?|jump(?:s|ed|ing)?|rall(?:y|ies|ied|ying)|record(?:s|-high)?|upgrad(?:e|es|ed|ing)|rais(?:e|es|ed)|boost(?:s|ed|ing)?|tops|strong(?:er|est|ly)?|wins?|award(?:s|ed)?|contracts?|partnerships?|approv(?:al|als|e|es|ed)|bullish|outperform(?:s|ed|ing|ance)?|buy rating|expands?|growth|higher|gain(?:s|ed|ing|ers?)?"
NEG = r"miss(?:es|ed|ing)?|plung(?:e|es|ed|ing)|tumbl(?:e|es|ed|ing)|slump(?:s|ed|ing)?|drop(?:s|ped|ping)?|fall(?:s|en|ing)?|sink(?:s|ing)?|downgrad(?:e|es|ed|ing)|cuts?|cutting|lawsuits?|prob(?:e|es|ed)|investigat(?:e|es|ed|ing|ion|ions|ors?)|recall(?:s|ed|ing)?|weak(?:er|est|ens?|ness)?|warn(?:s|ed|ing|ings)?|bearish|underperform(?:s|ed|ing|ance)?|sell rating|halt(?:s|ed|ing)?|delay(?:s|ed|ing)?|loss(?:es)?|lower(?:s|ed|ing)?|declin(?:e|es|ed|ing)|layoffs?|fraud|short[- ]sellers?|dilut(?:e|es|ed|ion|ive)|offerings?"
_POS, _NEG = (re.compile(rf"\b(?:{k})\b", re.I) for k in (POS, NEG))
def sentiment(t):
    p = len(_POS.findall(t)); n = len(_NEG.findall(t))
    return 1 if p > n else -1 if n > p else 0

def _ts(x):
    try:
        if isinstance(x, (int, float)): return int(x)
        return int(pd.Timestamp(x).timestamp())
    except Exception: return None

def yf_news(sym, n=8):
    """yfinance haber listesi (eski ve yeni biçim)"""
    import yfinance as yf
    out = []
    for _ in range(2):
        try:
            raw = yf.Ticker(sym).news or []; break
        except Exception: time.sleep(1.5); raw = []
    for it in raw[:n * 2]:
        c = it.get('content') if isinstance(it, dict) and 'content' in it else it
        if not isinstance(c, dict): continue
        title = c.get('title') or ''
        url = (c.get('canonicalUrl') or {}).get('url') or (c.get('clickThroughUrl') or {}).get('url') or c.get('link') or ''
        src = (c.get('provider') or {}).get('displayName') or c.get('publisher') or ''
        ts = _ts(c.get('pubDate') or c.get('displayTime') or c.get('providerPublishTime'))
        summ = re.sub(r'\s+', ' ', html.unescape(re.sub('<[^>]+>', ' ', c.get('summary') or c.get('description') or ''))).strip()
        if title and url and ts:
            rel = [x.get('symbol') for x in (c.get('finance') or {}).get('stockTickers') or [] if isinstance(x, dict)] or it.get('relatedTickers') or []
            out.append(dict(en=title, sen=summ[:260], src=src, url=url, ts=ts, rel=rel[:6]))
    return out[:n]

def rss(url, src, n=15):
    try:
        r = requests.get(url, headers=UA, timeout=15); r.raise_for_status()
        root = ET.fromstring(r.content); out = []
        for it in root.iter('item'):
            g = lambda k: (it.findtext(k) or '').strip()
            ts = _ts(pd.to_datetime(g('pubDate'), utc=True, errors='coerce')) if g('pubDate') else None
            d = re.sub(r'\s+', ' ', html.unescape(re.sub('<[^>]+>', ' ', g('description')))).strip()
            if g('title') and g('link'): out.append(dict(tr=html.unescape(g('title')), str=d[:260], src=src, url=g('link'), ts=ts or int(time.time())))
            if len(out) >= n: break
        return out
    except Exception as e:
        print('rss alınamadı', src, type(e).__name__); return []

_TRC = {}
def translate(texts):
    """İngilizce -> Türkçe (Google çeviri uç noktası, toplu). Başarısız olursa None döner (metin İngilizce kalır)."""
    todo = [t for t in dict.fromkeys(texts) if t and t not in _TRC]
    SEP = '\n⁂\n'; i = 0; fails = 0
    while i < len(todo) and fails < 4:
        batch = []; size = 0
        while i < len(todo) and size + len(todo[i]) < 3800:
            batch.append(todo[i]); size += len(todo[i]) + 3; i += 1
        if not batch: batch = [todo[i][:3800]]; i += 1
        try:
            r = requests.post('https://translate.googleapis.com/translate_a/single', params=dict(client='gtx', sl='en', tl='tr', dt='t'),
                              data={'q': SEP.join(batch)}, headers=UA, timeout=20)
            r.raise_for_status(); js = r.json()
            full = ''.join(seg[0] for seg in js[0] if seg and seg[0])
            parts = [p.strip() for p in re.split(r'\s*⁂\s*', full)]
            if len(parts) == len(batch):
                for a, b in zip(batch, parts): _TRC[a] = b
            else:   # ayırıcı kaydıysa tek tek dene (küçük partiler)
                for a in batch[:25]:
                    try:
                        rr = requests.get('https://translate.googleapis.com/translate_a/single', params=dict(client='gtx', sl='en', tl='tr', dt='t', q=a), headers=UA, timeout=15)
                        _TRC[a] = ''.join(seg[0] for seg in rr.json()[0] if seg and seg[0]).strip()
                    except Exception: pass
            time.sleep(0.4)
        except Exception as e:
            fails += 1; print('çeviri hatası', type(e).__name__); time.sleep(2)
    return {t: _TRC.get(t) for t in texts}

def finalize(items):
    """çeviri + duygu + tekilleştirme"""
    seen = set(); res = []
    for x in sorted(items, key=lambda z: -z['ts']):
        k = re.sub(r'\W+', '', (x.get('en') or x.get('tr') or '').lower())[:70]
        if k in seen: continue
        seen.add(k); res.append(x)
    tr = translate([x['en'] for x in res if x.get('en')] + [x['sen'] for x in res if x.get('sen')])
    for x in res:
        if x.get('en'):
            x['tr'] = tr.get(x['en']) or None; x['s'] = sentiment(x['en'] + ' ' + x.get('sen', ''))
            x['str'] = tr.get(x['sen']) if x.get('sen') else ''
            if not x['str'] and x.get('sen'): x['str'] = None
        else: x['s'] = 0
    return res

def news_universe():
    try: S = json.load(open(f'{OUT}/summary.json'))
    except Exception: return list(WL)
    T = list(WL)
    for w in S.get('trades', {}).values():
        for k, L in w.items():
            if k != 'etf': T += [s['t'] for s in L]
    T += [m['t'] for m in S.get('longterm', {}).get('members', [])] + [r['t'] for r in S.get('risk', [])]
    T = [t for t in dict.fromkeys(T) if t not in ('GLD', 'SLV', 'BTC-USD', 'QQQ', 'SPY', 'NASA', 'DRAM')]
    return T

def main():
    t0 = time.time(); now = int(time.time())
    syms = list(dict.fromkeys([t for t, _, _ in SECTORS] + [t for t, _, _ in INDIC]))
    D = download(syms)
    ind = []
    for t, name, u in INDIC:
        if t in D: ind.append(dict(t=t, name=name, u=u, **perf(D[t])))
    sec = sector_table(D); br = breadth()
    ov = overview_text(ind, sec, br); rot = rotation_text(sec)
    print('göstergeler', len(ind), 'sektör', len(sec), f'{time.time()-t0:.0f}s')
    # --- piyasa haberleri
    mk = []
    for s in ('SPY', 'QQQ', '^GSPC', '^IXIC', 'DIA'):
        try: mk += yf_news(s, 10)
        except Exception as e: print('piyasa haberi', s, e)
    mk = [x for x in mk if now - x['ts'] < 4 * 86400]
    trn = rss('https://www.bloomberght.com/rss', 'Bloomberg HT', 20) + rss('https://tr.investing.com/rss/news_25.rss', 'Investing.com TR', 15)
    trn = [x for x in trn if now - x['ts'] < 3 * 86400]
    # --- hisse haberleri
    U = news_universe(); SN = {}
    def one(t):
        try: return t, [x for x in yf_news(t, 6) if now - x['ts'] < 10 * 86400]
        except Exception: return t, []
    with ThreadPoolExecutor(6) as ex:
        for t, L in ex.map(one, U):
            if L: SN[t] = L
    print('hisse haberi', sum(map(len, SN.values())), 'haber /', len(SN), 'hisse', f'{time.time()-t0:.0f}s')
    mk = finalize(mk)[:30]
    allst = [x | {'t': t} for t, L in SN.items() for x in L]
    fin = finalize(allst); SN = {}
    for x in fin:
        t = x.pop('t')
        if len(SN.setdefault(t, [])) < 6: SN[t].append(x)
    ntr = sum(1 for x in fin if x.get('tr'))
    print('çevrildi', ntr, '/', len(fin), f'{time.time()-t0:.0f}s')
    out = dict(built=dt.datetime.utcnow().strftime('%Y-%m-%dT%H:%MZ'), overview=ov, breadth=br, indicators=ind, sectors=sec, rotation=rot,
               news=dict(market=mk, tr=sorted(trn, key=lambda z: -z['ts'])[:30], stocks=SN), translated=ntr > 0 or not fin)
    os.makedirs(OUT, exist_ok=True)
    json.dump(clean(out), open(f'{OUT}/market.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    print('market.json yazıldı', f'{time.time()-t0:.0f}s')

if __name__ == '__main__':
    main()
