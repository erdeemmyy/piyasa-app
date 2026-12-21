"""Motor-ABD sınaması 39, 1. aşama (erdem 21 Ara: "kaçırdığınız haftalık ve aylık trade deki hisseleri neden kaçırdığınızı tespit edin ve algoritmayı düzeltin",
"yükselmeye başladığı yerdeki göstergeler nelerdi ... bizim algoritmaya birleştiğinde sonuç ne oluyor"; ölçü: GitHub issue #22, denetim kolu + ChatGPT ile ortak).
Bu betik ham veriyi üretir, analiz kacan_sinama.py'de.
Kurulum değerlendirmesi ts_aday_sinama.hisse canlı havuzuyla AYNI fonksiyonlarla (ger_kirilim_sinama.hepsi / tepe_kirilim, kisa_sinama.beklenti, ts_formasyon.kama_ucgen),
ama her kapı ayrı bayrak olarak kaydedilir (canlıda sırayla eleniyor):
  ev = evren (ATR% ≥ 2 ve beta ≥ 1 ya da ATR% ≥ 3,5) · hac = hacim > 1,3 × 20 g ort. · htf = haftalık trend aşağı değil (TE.setup 'align') ·
  rr = H2/risk ≥ 2 ve H2 ≥ H1 · bek = beklenti zayıf/orta değil · h2p = 2. hedef ≥ %10.  canlı = hepsi doğru (formasyonda yalnız ev).
Günler: (a) SPY işlem günlerinin 0., 3., 6. ... günü (canli_havuz faz 0 ile aynı; portföy bununla), (b) kaçan/yakalanan tanısı için olay penceresindeki HER gün.
Olaylar (issue #22): 2 hafta = 10 işlem gününde kapanıştan kapanışa ≥ +%15 ve SPY'dan ≥ +10 puan; 2 ay = 60 günde ≥ +%30 ve ≥ +20 puan.
  Başlangıç s = koşulun tuttuğu ilk gün (hareket s kapanışından başlar); aynı hissede pencere bitmeden yeni olay yok. Tanı penceresi: 2h [s−4, s+3], 2a [s−4, s+10] her gün.
Göstergeler (her gün, vektörel): RSI, MACD histogramı ve yönü, hacim katı, 20/50/200 g ortalamaya konum ve eğim, ATR%, ATR daralması, Bollinger genişliği yüzdeliği,
  ADX(14), SPY'a göre 3/6 ay güç, hisse/SPY 52 h zirvesi, 52 h zirveye uzaklık, son 20 g getiri, 20 g zirveye uzaklık, açılış boşluğu, ertesi gün boşluğu.
Çıktılar (dala yazılmaz; .pkl): kacan_ara.pkl = dict(havuz, olay, oz_olay, oz_taban); taban = evren günlerinden %10 rastgele örnek + ileri 10/60 g getiri etiketi."""
import os, sys, time, concurrent.futures as cf, warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(HERE); sys.path.insert(0, ENG); sys.path.insert(0, HERE)
import ts_aday_sinama as TS                     # os.chdir(ENG) yan etkisi var
import ts_formasyon as F0
import kisa_sinama as K
from ger_kirilim_sinama import hepsi, tepe_kirilim, _hedef
from kirilim_sinama import ozellik
from tarihsel_sinama import veri
TE = K.TE
OLAY = {'2h': (10, 0.15, 0.10, 4, 3), '2a': (60, 0.30, 0.20, 4, 10)}    # ufuk, getiri eşiği, SPY'a göre eşik, pencere önce, pencere sonra
TABAN_PAY = 0.10


def gostergeler(dd, spy_c):
    """Her gün için göstergeler (yalnız o güne kadarki veriyle)."""
    C, H, L, O, V = dd.Close, dd.High, dd.Low, dd.Open, dd.Volume
    sp = spy_c.reindex(dd.index).ffill()
    s20, s50, s200 = C.rolling(20).mean(), C.rolling(50).mean(), C.rolling(200).mean()
    bbg = 4 * C.rolling(20).std() / s20
    up = H.diff(); dn = -L.diff(); pdm = up.where((up > dn) & (up > 0), 0.0); mdm = dn.where((dn > up) & (dn > 0), 0.0)
    tr = pd.concat([H - L, (H - C.shift()).abs(), (L - C.shift()).abs()], axis=1).max(axis=1); atr_w = tr.ewm(alpha=1 / 14, adjust=False).mean()
    pdi = 100 * pdm.ewm(alpha=1 / 14, adjust=False).mean() / atr_w; mdi = 100 * mdm.ewm(alpha=1 / 14, adjust=False).mean() / atr_w
    adx = (100 * (pdi - mdi).abs() / (pdi + mdi)).ewm(alpha=1 / 14, adjust=False).mean()
    rs = C / sp
    return pd.DataFrame(dict(
        rsi=dd.RSI, hist=dd.HIST, hist_yuk=(dd.HIST > dd.HIST.shift()).astype(float), hkat=V / V.rolling(20).mean().shift(1),
        c_s20=C / s20 - 1, c_s50=C / s50 - 1, c_s200=C / s200 - 1, s50_egim=s50 / s50.shift(10) - 1, s200_egim=s200 / s200.shift(20) - 1,
        atrp=dd.ATR / C * 100, atr_dar=dd.ATR / dd.ATR.rolling(60).mean(), bb_yuzde=bbg.rolling(120).rank(pct=True), adx=adx,
        rs63=C / C.shift(63) - sp / sp.shift(63), rs126=C / C.shift(126) - sp / sp.shift(126), rs_zirve=(rs >= rs.rolling(252).max()).astype(float),
        z52=C / H.rolling(252).max() - 1, m20=C / C.shift(20) - 1, hi20_atr=(C - H.shift(1).rolling(20).max()) / dd.ATR,
        bosluk=(O - C.shift()) / dd.ATR.shift(), ertesi_bosluk=(O.shift(-1) - C) / dd.ATR), index=dd.index)


def degerlendir(t, j, dd, A0, wk, x, V, vma, at, C, gor, kaydet_form=True):
    """j günü kurulumları, her kapı ayrı bayrakla. gor: formasyon tekrar kümesi (canlıdaki gibi aynı formasyon bir kez)."""
    g = dd.index[j]; out = []
    ev = TS.evren(dd, x, j)
    f = dd.iloc[max(0, j - 299):j + 1]; dprev = dd.iloc[:j + 1]; w_ = wk[wk.index < g]
    htf = TE.trend(w_) if len(w_) >= 60 else 0; atrp = float(at[j] / C[j] * 100)
    for s in [s for s in hepsi(f, 1, 0.0, 'g') if s['side'] == 'LONG' and s['type'] == 'Kırılım'] + [s for s in [tepe_kirilim(f)] if s]:
        e_, b = K.beklenti(s, dprev, dprev, atrp, True)
        k = dict(t=t, gun=g, kaynak='canlı:' + s['type'], entry=s['entry'], stop=s['stop'], t1=s['t1'], t2=s['t2'], ref=float(C[j]),
                 h2p=float(s['t2'] / s['entry'] - 1), hk=ozellik(dprev, s)['hacim'], rrv=float(s['rr']), ev=ev, hac='hacimli' in s['why'],
                 htf=(htf >= 0) if s['type'] == 'Kırılım' else True, rr=bool(s['rr'] >= 2.0 and s['t2'] >= s['t1']),
                 bek=b not in ('zayıf', 'orta'), h2=abs(s['t2'] / s['entry'] - 1) >= 0.10)
        k['canli'] = all(k[c] for c in ('ev', 'hac', 'htf', 'rr', 'bek', 'h2')); out.append(k)
    if kaydet_form:
        a = max(0, j - 429)
        try: R0 = F0.kama_ucgen(F0.dilim(A0, a, j + 1))
        except Exception: R0 = []
        for r in R0:
            if r['ad'] in TS.CANLI_F and r['yon'] > 0 and r['durum'] == 'kırılım' and r['gun'] >= j - a - 2 and ('c', r['ad'], a + r['gun']) not in gor:
                gor.add(('c', r['ad'], a + r['gun']))
                e = float(C[j]); stop = float(r['alt']) - 0.1 * at[j]; aa = float(f.ATR.iloc[-1])
                if not (aa > 0 and e > 0): continue
                risk = min(max(e - stop, aa), 3.5 * aa); st, t1, t2 = _hedef(f, e, e - risk)
                if r.get('yuk'): t2 = max(t2, e + float(r['yuk']))
                hv = V[j] / vma[j] if vma[j] and vma[j] > 0 else 0.0
                out.append(dict(t=t, gun=g, kaynak='canlı:formasyon', entry=e, stop=float(st), t1=float(t1), t2=float(t2), ref=e, h2p=float(t2 / e - 1), hk=float(hv),
                                rrv=float((t2 - e) / max(e - st, 1e-9)), ev=ev, hac=True, htf=True, rr=True, bek=True, h2=True, canli=ev, formasyon=r['ad']))
    return out


def hisse(args):
    t, d, spy, faz0, seed = args; havuz, olay, oz_o = [], [], []
    try:
        dd = TE.ind(d); n = len(dd); A0 = F0.diziler(d); C = A0['C']; V = A0['V']; at = A0['ATR']
        vma = pd.Series(V).rolling(20).mean().shift(1).to_numpy()
        wk = TE.ind(d.resample('W-FRI').agg({'Open': 'first', 'High': 'max', 'Low': 'min', 'Close': 'last', 'Volume': 'sum'}).dropna())
        x = pd.concat([d.Close.pct_change(), spy.Close.pct_change()], axis=1).dropna(); x.columns = ['h', 'm']
        G = gostergeler(dd, spy.Close); spc = spy.Close.reindex(dd.index).ffill().to_numpy(); ix = dd.index
        # olaylar
        pen = {}
        for ad, (h, esik, fark, once, sonra) in OLAY.items():
            r = np.full(n, np.nan); rs = np.full(n, np.nan); r[:n - h] = C[h:] / C[:n - h] - 1; rs[:n - h] = spc[h:] / spc[:n - h] - 1
            son = -1
            for s in range(n - h):
                if s <= son or ix[s] < pd.Timestamp('1993-01-01'): continue
                if r[s] >= esik and r[s] - rs[s] >= fark:
                    olay.append(dict(t=t, olay=ad, s=ix[s], si=s, r=float(r[s]), r_spy=float(rs[s]), c_s=float(C[s]), son_gun=ix[min(s + h, n - 1)],
                                     veri=bool(s >= 300), bos_ertesi=float((d.Open.iloc[s + 1] - C[s]) / at[s]) if s + 1 < n and at[s] > 0 else np.nan,
                                     alt200=bool(dd.SMA200.iloc[s] == dd.SMA200.iloc[s] and C[s] < dd.SMA200.iloc[s]),
                                     uzak20=float((dd.High.iloc[max(0, s - 20):s].max() - C[s]) / at[s]) if s > 0 and at[s] > 0 else np.nan))
                    for q in range(max(0, s - once), min(n, s + sonra + 1)): pen[q] = True
                    olay[-1]['ev_pen'] = int(sum(TS.evren(dd, x, q) for q in range(max(300, s - once), min(n - 1, s + sonra + 1))))
                    son = s + h - 1
        # değerlendirme günleri
        gor0, gorp = set(), set(); rng = np.random.default_rng(seed)
        for j in range(300, n - 1):
            g = ix[j]; f0 = g in faz0
            if not (f0 or j in pen): continue
            if f0 and not j in pen and not TS.evren(dd, x, j): continue          # canlıdaki gibi: evren dışı tarama günü atlanır
            for k in degerlendir(t, j, dd, A0, wk, x, V, vma, at, C, gor0 if f0 else gorp):
                k['faz0'] = f0; havuz.append(k)
        oz_o = [dict(t=t, gun=ix[o['si']], **G.iloc[o['si']].to_dict()) for o in olay]
        # taban: evren günlerinden rastgele örnek (1993+), ileri getiri etiketi
        oz_t = []
        for j in range(300, n - 61):
            if ix[j] < pd.Timestamp('1993-01-01') or rng.random() >= TABAN_PAY or not TS.evren(dd, x, j): continue
            r10 = C[j + 10] / C[j] - 1; r60 = C[j + 60] / C[j] - 1; s10 = spc[j + 10] / spc[j] - 1; s60 = spc[j + 60] / spc[j] - 1
            oz_t.append(dict(t=t, gun=ix[j], son10=ix[j + 10], son60=ix[j + 60], r10=r10, r60=r60, k2h=bool(r10 >= 0.15 and r10 - s10 >= 0.10), k2a=bool(r60 >= 0.30 and r60 - s60 >= 0.20), **G.iloc[j].to_dict()))
        return havuz, olay, oz_o, oz_t
    except Exception as ex:
        print('hata', t, type(ex).__name__, ex); return havuz, olay, oz_o, []


if __name__ == '__main__':
    t0 = time.time(); D = veri(); spy = D['SPY']; faz0 = set(spy.index[0::3])
    T = [t for t in D if t != 'SPY']
    H, O, OO, OT = [], [], [], []
    with cf.ProcessPoolExecutor() as ex:
        for i, (h, o, oo, ot) in enumerate(ex.map(hisse, [(t, D[t], spy, faz0, k) for k, t in enumerate(T)], chunksize=2)):
            H += h; O += o; OO += oo; OT += ot
            if i % 50 == 0: print(i, len(H), len(O), round(time.time() - t0), flush=True)
    H = pd.DataFrame(H); O = pd.DataFrame(O); OO = pd.DataFrame(OO); OT = pd.DataFrame(OT)
    sp = spy.Close; dur = pd.Series(np.where(sp > sp.rolling(200).mean(), 'normal', np.where(sp > sp.rolling(50).mean(), 'acik', 'kapali')), index=sp.index)
    tpi = {g: i for i, g in enumerate(spy.index)}
    H = H[H.gun >= '1993-01-01'].reset_index(drop=True); H['dur'] = H.gun.map(dur); H['tp'] = H.gun.map(tpi); H['hk'] = H.hk.fillna(0.0)
    pd.to_pickle(dict(havuz=H, olay=O, oz_olay=OO, oz_taban=OT), os.path.join(HERE, 'kacan_ara.pkl'))
    print('havuz', len(H), 'canlı faz0', int((H.canli & H.faz0).sum()), 'olay', O.olay.value_counts().to_dict(), 'taban', len(OT), 'sn', round(time.time() - t0))
