"""Motor-ABD sınaması 30 (erdem 19 Ara: "Ama stoplu yapsak sıkışmaları vs buna bir ayar çeksek grafikler iyi çizilmiş çünkü" +
"Bu tekniğe bir de genel piyasa öngörüsü eklesek").
TrendSpider tipi çizimler (Teknik analiz kolunun tanımları: tsf_ta.py = claude/project-thread-bqrvor 8f9d18a engine/ts_formasyon.py kopyası)
bizim işlem kuralımızla (kapanışta AL, stop, H1/H2, süre, %0,2 maliyet, açılış boşluğunda gerçekçi stop) 1990-2026 sınanır.
  Günlük (3 işlem gününde bir tarama, olay son 3 mumda): sıkışma kırılımı, 52 hafta zirvesi kırılımı, düşen trend çizgisi kırılımı, uzun yatay bant kırılımı,
    kama/üçgen kırılımı (yeni tanım), tepeden aVWAP kırılımı, altın kesişim; dip türü (temas): Bollinger alt bandı, uzun ortalama teması, yükselen trend çizgisi,
    boşluktan / dipten aVWAP, eski direnç yeni destek, RSI / MACD pozitif uyumsuzluğu.
  Haftalık (her haftanın son günü, olay o hafta): kama/üçgen kırılımı, Weinstein Evre 2'ye geçiş, haftalık uyumsuzluk, 100/200 hafta ortalama teması, düşen trend, yatay kutu.
  Kendi adaylarım: (1) dip + teyit: dip türü olaydan sonra 10 gün içinde kapanış olay çevresindeki 5 mumun tepesini aşarsa AL (dip tek başına AL değil);
    (2) RS çizgisi (hisse/SPY) 52 hafta zirvesi + kapanış 50 g ortalama üstü; (3) cep pivotu (yükseliş günü hacmi son 10 günün en büyük düşüş günü hacminden büyük,
    kapanış 10 g zirvesine %3 yakın, 50 g ortalama üstü).
  Canlı havuz (karşılaştırma ve birlikte portföy için): hacimli 20 g kırılım, hacimli tepe kırılımı (ger_kirilim_sinama ile aynı) ve yayındaki formasyon kurulumu.
Stop: kama/üçgende alt çizgi − 0,1 ATR; diğerlerinde son 10 mumun dibi − 0,2 ATR (haftalıkta son 3 haftanın dibi); risk günlük 1-3,5 ATR (haftalıkta 1,5-6) ile sınırlı.
Hedefler TE.setup gibi (direnç pivotları, H2 ≥ 2,5R); kama/üçgende H2 ≥ formasyon yüksekliği.
Çıkış: R10 = 2 hafta (yarı H1, hedefte EMA20 üstü devam, süre sonu kârda uzatma), R60 = 2 ay odaklı (hedefler ×1,5, yarı satış yok); çıkış tarihi ve risk payı portföy için.
Piyasa durumu (her gün): SPY 200/50 g, genişlik (evrende 50 g / 200 g ortalama üstündeki hisse payı), 52 h zirve − dip payı, SPY 20 g getiri, SPY oynaklık / 1 yıl ort.
Çıktı: sinama_abd/islemler_tsaday.csv.gz, piyasa_durum.csv.gz (analiz yerelde)."""
import os, sys, time, concurrent.futures as cf, warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(HERE); sys.path.insert(0, ENG); sys.path.insert(0, HERE); os.chdir(ENG)
import tsf_ta as F
import ts_formasyon as F0
import kisa_sinama as K
from tarihsel_sinama import veri
from kirilim_sinama import ozellik
from odak_sinama import oyna_o
from ger_kirilim_sinama import hepsi, tepe_kirilim, _hedef
TE = K.TE; MAL = 0.002
CANLI_F = {'Düşen kama', 'Alçalan üçgen', 'Daralan üçgen'}
DIP = ('temas',)
dipmi = lambda r: r['durum'] == 'temas' or (r['tur'] in ('rsi', 'macd') and r['durum'] == 'oluşuyor')   # uyumsuzluk 'oluşuyor' = dipte


YALNIZ_CANLI = os.environ.get('YALNIZ_CANLI') == '1'   # portfoy_faz.py: yalnız canlı havuz (hız için)


def oyna10(k, dd, n=10):
    """kirilim_sinama.oyna(devam=True, tara=False) ile aynı; ayrıca çıkış tarihi ve risk payı."""
    i0 = dd.index.searchsorted(pd.Timestamp(k['gun']), side='right'); g = k['ref']; st = k['stop']; t1 = k['t1']; t2 = k['t2']; risk = abs(g - st) or 1e-9
    O, H, L, C = dd.Open.values, dd.High.values, dd.Low.values, dd.Close.values; E20 = dd.EMA20.values; A = dd.ATR.values
    h1 = False; son = i0 + n; iz = False; uz = False; i = i0
    R = lambda x, j: ((((0.5 * (t1 - g) + 0.5 * (x - g)) if h1 else (x - g)) / risk) - MAL * g / risk, risk / g, dd.index[min(j, len(C) - 1)])
    while i < min(son, len(C)):
        o, h, l, c = O[i], H[i], L[i], C[i]
        if o <= st: return R(o, i)
        if l <= st: return R(st, i)
        if not iz and h >= t2:
            if c > E20[i]: iz = True; h1 = True; st = max(st, t1); son = max(son, i + 1 + n)
            else: h1 = True; return R(t2, i)
        elif not h1 and h >= t1: h1 = True
        if iz: st = max(st, c - 2 * A[i])
        i += 1
        if i == son and i < len(C):
            cb = C[i - 1]
            if iz: return R(cb, i - 1)
            if cb > g and not uz: uz = True; st = max(st, g); son = i + n; continue
            return R(cb, i - 1)
    return None


def kayit(t, g, kaynak, grup, e, stop, f, dd, hacim, yuk=None, alt_r=1.0, ust_r=3.5):
    a = float(f.ATR.iloc[-1])
    if not (a > 0 and e > 0): return None
    risk = min(max(e - stop, alt_r * a), ust_r * a); stop = e - risk
    stop, t1, t2 = _hedef(f, e, stop)
    if yuk: t2 = max(t2, e + float(yuk))
    k = dict(t=t, gun=str(pd.Timestamp(g).date()), kaynak=kaynak, grup=grup, entry=float(e), stop=float(stop), t1=float(t1), t2=float(t2), ref=float(e),
             h2p=float(t2 / e - 1), hacim=None if hacim is None or not np.isfinite(hacim) else float(hacim))
    r = oyna10(dict(k), dd); k['R10'], k['rp10'], k['c10'] = r if r else (np.nan, np.nan, None)
    r = oyna_o(dict(k), dd); k['R60'], k['rp60'], k['c60'] = r if r else (np.nan, np.nan, None)
    return k


def evren(dd, x, j):
    g = dd.index[j]; atrp = float(dd.ATR.iloc[j] / dd.Close.iloc[j] * 100)
    y = x[x.index <= g].iloc[-252:]; bt = float(y.h.cov(y.m) / y.m.var()) if len(y) >= 120 else None
    return atrp >= 2 and ((bt is not None and bt >= 1) or atrp >= 3.5)


def gunluk_olay(B):
    R = []
    for f in (F.kama_ucgen, F.ortalama, F.trend_kirilim, F.yatay_bant, F.rsi_uyumsuzluk, F.avwap, F.macd_uyumsuzluk, F.bollinger_alt, F.sikisma,
              F.yil_zirvesi, F.avwap_bosluk, F.yukselen_trend, F.avwap_dip, F.kesisim, F.yatay_kutu):
        try: R += f(B)
        except Exception: pass
    return R


def haftalik_olay(B):
    R = []
    for f in (F.ortalama_h, F.kama_ucgen, F.rsi_uyumsuzluk, F.evre_h, F.macd_uyumsuzluk, F.yukselen_trend, F.avwap_dip, lambda A: F.yatay_kutu(A, 52, 0.35, 400),
              F.trend_kirilim, F.yatay_bant):
        try: R += f(B)
        except Exception: pass
    return R


def hisse(args):
    t, d, spy, gunler = args; out = []
    try:
        dd = TE.ind(d); n = len(dd); A = F.diziler(d); A0 = F0.diziler(d); C, H, L, V = A['C'], A['H'], A['L'], A['V']; at = A['ATR']
        vma = pd.Series(V).rolling(20).mean().shift(1).to_numpy()
        wk = TE.ind(d.resample('W-FRI').agg({'Open': 'first', 'High': 'max', 'Low': 'min', 'Close': 'last', 'Volume': 'sum'}).dropna())
        sp = spy.Close.reindex(dd.index).ffill(); x = pd.concat([d.Close.pct_change(), spy.Close.pct_change()], axis=1).dropna(); x.columns = ['h', 'm']
        rs = (dd.Close / sp).to_numpy(); rsmax = pd.Series(rs).rolling(252).max().to_numpy()
        sma50 = pd.Series(C).rolling(50).mean().to_numpy(); ema10 = pd.Series(C).ewm(span=10, adjust=False).mean().to_numpy()
        gor = set()
        hv = lambda j: V[j] / vma[j] if vma[j] and vma[j] > 0 else None
        for j in range(300, n - 61):
            g = dd.index[j]
            if g not in gunler or not evren(dd, x, j): continue
            f = dd.iloc[max(0, j - 299):j + 1]; dprev = dd.iloc[:j + 1]
            # ---- canlı havuz
            w_ = wk[wk.index < g]
            for s in [s for s in hepsi(f, TE.trend(w_) if len(w_) >= 60 else 0, 2.0, 'g') if s['side'] == 'LONG' and s['type'] == 'Kırılım' and 'hacimli' in s['why']] + \
                     [s for s in [tepe_kirilim(f)] if s and s['rr'] >= 2.0 and 'hacimli' in s['why']]:
                if s['t2'] < s['t1']: continue
                e_, b = K.beklenti(s, dprev, dprev, float(at[j] / C[j] * 100), True)
                if b in ('zayıf', 'orta') or abs(s['t2'] / s['entry'] - 1) < 0.10: continue
                k = dict(t=t, gun=str(g.date()), kaynak='canlı:' + s['type'], grup='canli', entry=s['entry'], stop=s['stop'], t1=s['t1'], t2=s['t2'], ref=float(C[j]),
                         h2p=float(s['t2'] / s['entry'] - 1), hacim=ozellik(dprev, s)['hacim'])
                r = oyna10(dict(k), dd); k['R10'], k['rp10'], k['c10'] = r if r else (np.nan, np.nan, None)
                r = oyna_o(dict(k), dd); k['R60'], k['rp60'], k['c60'] = r if r else (np.nan, np.nan, None)
                out.append(k)
            a = max(0, j - 429)
            try: R0 = F0.kama_ucgen(F0.dilim(A0, a, j + 1))
            except Exception: R0 = []
            for r in R0:
                if r['ad'] in CANLI_F and r['yon'] > 0 and r['durum'] == 'kırılım' and r['gun'] >= j - a - 2 and ('c', r['ad'], a + r['gun']) not in gor:
                    gor.add(('c', r['ad'], a + r['gun']))
                    k = kayit(t, g, 'canlı:formasyon', 'canli', float(C[j]), float(r['alt']) - 0.1 * at[j], f, dd, hv(j), r.get('yuk'))
                    if k: out.append(k)
            if YALNIZ_CANLI: continue
            # ---- TrendSpider tipi günlük adaylar
            B = F.dilim(A, a, j + 1)
            for r in gunluk_olay(B):
                if r['yon'] <= 0 or r['gun'] < j - a - 2: continue
                gi = a + r['gun']; key = (r['ad'], gi)
                if key in gor: continue
                gor.add(key)
                dip = dipmi(r)
                if not dip and r['durum'] != 'kırılım': continue
                stop = float(r['alt']) - 0.1 * at[j] if r.get('alt') is not None and r['tur'] in ('kama', 'ucgen') else float(L[max(0, j - 9):j + 1].min()) - 0.2 * at[j]
                k = kayit(t, g, r['ad'] + (' · temas' if dip else ' · kırılım'), 'aday', float(C[j]), stop, f, dd, hv(j), r.get('yuk') if r['tur'] in ('kama', 'ucgen') else None)
                if k: out.append(k)
                if dip:                                           # kendi aday 1: dip + teyit
                    tepe = float(H[max(0, gi - 4):gi + 1].max())
                    for q in range(j + 1, min(j + 11, n - 61)):
                        if C[q] > tepe:
                            fq = dd.iloc[max(0, q - 299):q + 1]; stq = float(L[max(0, gi - 4):q + 1].min()) - 0.2 * at[q]
                            k = kayit(t, dd.index[q], r['ad'] + ' · teyitli', 'teyit', float(C[q]), stq, fq, dd, hv(q))
                            if k: out.append(k)
                            break
            # ---- kendi aday 2: RS çizgisi 52 h zirvesi
            if np.isfinite(rsmax[j]) and rs[j] >= rsmax[j] and not (rs[j - 20:j] >= rsmax[j - 20:j]).any() and C[j] > sma50[j]:
                k = kayit(t, g, 'RS çizgisi 52 h zirvesi', 'kendi', float(C[j]), float(L[j - 9:j + 1].min()) - 0.2 * at[j], f, dd, hv(j))
                if k: out.append(k)
            # ---- kendi aday 3: cep pivotu
            dn = [V[q] for q in range(j - 10, j) if C[q] < C[q - 1]]
            if C[j] > C[j - 1] and dn and V[j] > max(dn) and C[j] > sma50[j] and C[j] > ema10[j] and C[j] >= 0.97 * H[j - 9:j + 1].max() and ema10[j] > ema10[j - 5]:
                k = kayit(t, g, 'Cep pivotu', 'kendi', float(C[j]), float(L[j - 9:j + 1].min()) - 0.2 * at[j], f, dd, hv(j))
                if k: out.append(k)
        if YALNIZ_CANLI: return out
        # ---- haftalık adaylar (her haftanın son günü)
        AW = F.diziler_h(wk); wv = wk.Volume.rolling(20).mean().shift(1).to_numpy()
        for w in range(120, len(wk)):
            we = wk.index[w]; j = int(dd.index.searchsorted(we, side='right')) - 1
            if j < 300 or j >= n - 61 or dd.index[j] < we - pd.Timedelta(days=6): continue
            if not evren(dd, x, j): continue
            B = F.dilim(AW, max(0, w - 429), w + 1); f = dd.iloc[max(0, j - 299):j + 1]
            for r in haftalik_olay(B):
                if r['yon'] <= 0 or r['gun'] != len(B['C']) - 1: continue
                dip = dipmi(r)
                if not dip and r['durum'] != 'kırılım': continue
                lo = float(wk.Low.iloc[max(0, w - 2):w + 1].min())
                stop = (float(r['alt']) if r.get('alt') is not None and r['tur'] in ('kama', 'ucgen') else lo) - 0.2 * at[j]
                k = kayit(t, dd.index[j], 'Haftalık ' + r['ad'] + (' · temas' if dip else ' · kırılım'), 'haftalik', float(C[j]), stop, f, dd,
                          float(wk.Volume.iloc[w] / wv[w]) if wv[w] and wv[w] > 0 else None, r.get('yuk') if r['tur'] in ('kama', 'ucgen') else None, 1.5, 6.0)
                if k: out.append(k)
    except Exception as ex: print('hata', t, type(ex).__name__, ex)
    return out


def piyasa(D):
    spy = D['SPY'].Close; ix = spy.index
    S = pd.DataFrame(index=ix); S['spy'] = spy; S['spy200'] = spy > spy.rolling(200).mean(); S['spy50'] = spy > spy.rolling(50).mean()
    S['spy_m20'] = spy.pct_change(20); v = spy.pct_change().rolling(20).std(); S['vol_oran'] = v / v.rolling(252).mean()
    a50 = []; a200 = []; yz = []
    for t, d in D.items():
        if t == 'SPY': continue
        c = d.Close.reindex(ix)
        a50.append((c > c.rolling(50).mean()).where(c.rolling(50).count() >= 50)); a200.append((c > c.rolling(200).mean()).where(c.rolling(200).count() >= 200))
        hi = c.rolling(252).max(); lo = c.rolling(252).min(); yz.append(((c >= hi).astype(float) - (c <= lo).astype(float)).where(c.rolling(252).count() >= 252))
    S['gen50'] = pd.concat(a50, axis=1).astype(float).mean(axis=1); S['gen200'] = pd.concat(a200, axis=1).astype(float).mean(axis=1)
    S['zirve_dip'] = pd.concat(yz, axis=1).mean(axis=1); S['n'] = pd.concat(a50, axis=1).notna().sum(axis=1)
    return S


if __name__ == '__main__':
    t0 = time.time(); D = veri(); spy = D['SPY']; gunler = set(spy.index[::3])
    P = piyasa(D); P.to_csv(os.path.join(HERE, 'piyasa_durum.csv.gz')); print('piyasa', round(time.time() - t0))
    with cf.ProcessPoolExecutor() as ex: res = [r for L in ex.map(hisse, [(t, D[t], spy, gunler) for t in D if t != 'SPY'], chunksize=2) for r in L]
    X = pd.DataFrame(res); X.to_csv(os.path.join(HERE, 'islemler_tsaday.csv.gz'), index=False)
    print(X.groupby('kaynak').agg(n=('R10', 'size'), R10=('R10', 'mean'), R60=('R60', 'mean')).round(3).to_string())
    print('süre sn', round(time.time() - t0))
