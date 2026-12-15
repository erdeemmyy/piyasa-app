"""Kişiye özel portföy aracı: dağılım yöntemi sınaması (kol/portfoy-araci, 15 Ara 2026).
Veri: Yahoo (fon ve endeks günlük kapanışı, temettü dahil), işsizlik FRED önbelleği (piyasa_yonu/data/fred.csv).
1) Varlık karışımları (hisse/tahvil/nakit) 1990-2026: yıllık getiri, en büyük düşüş, en kötü 1/3/5/10 yıl.
   + ABD piyasa kuralı (buyume_trend v1) hisse payına uygulanınca.
2) Hisse payının içi: eşit ağırlık vs oynaklığa ters ağırlık vs tek endeks fonu (Fidelity sektör fonları, 1990-2026).
3) 2x kaldıraçlı erime (günlük 2x S&P benzetimi).
4) Altın eklemek (2000-2026).
Çalıştır: cd engine && python portfoy_araci/sinama.py  -> portfoy_araci/sonuc.json"""
import json, os, sys, numpy as np, pandas as pd, yfinance as yf
ENG = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ENG)
OUT = os.path.join(ENG, 'portfoy_araci', 'sonuc.json')
BAS = '1990-01-01'

def px(t):
    d = yf.download(t, period='max', auto_adjust=True, progress=False)['Close']
    return (d.iloc[:, 0] if isinstance(d, pd.DataFrame) else d).dropna()

def ozet(v):
    v = v.dropna(); r = v.pct_change().dropna(); yil = (v.index[-1] - v.index[0]).days / 365.25
    dd = (v / v.cummax() - 1).min()
    m = v.resample('ME').last()
    def enkotu(n):
        x = (m / m.shift(12 * n)) ** (1 / n) - 1
        return round(100 * x.min(), 1) if x.notna().any() else None
    def neg(n):
        x = (m / m.shift(12 * n) - 1).dropna(); return round(100 * (x < 0).mean(), 1)
    return dict(yillik=round(100 * ((v.iloc[-1] / v.iloc[0]) ** (1 / yil) - 1), 2), en_buyuk_dusus=round(100 * dd, 1),
                oynaklik=round(100 * r.std() * np.sqrt(252), 1),
                en_kotu_1y=enkotu(1), en_kotu_3y_yillik=enkotu(3), en_kotu_5y_yillik=enkotu(5), en_kotu_10y_yillik=enkotu(10),
                zarar_olasiligi_1y=neg(1), zarar_olasiligi_3y=neg(3), zarar_olasiligi_5y=neg(5))

def karisim(R, w, reb='YE'):
    """R: günlük getiri DataFrame, w: dict ya da DataFrame (tarih x varlık hedef ağırlık). reb dönemlerinde hedefe döner."""
    R = R.dropna(); idx = R.index
    W = pd.DataFrame([w] * len(idx), index=idx) if isinstance(w, dict) else w.reindex(idx).ffill()
    W = W[R.columns]
    bos = W.isna().all(axis=1) | (W.fillna(0).sum(axis=1) == 0)
    W = W.fillna(0); W[bos] = 1 / W.shape[1]  # hedef yoksa eşit
    dates = set(pd.Series(idx, index=idx).resample(reb).last().dropna())
    v = 1.0; cur = W.iloc[0].values.copy(); out = []
    sig = W.ne(W.shift()).any(axis=1)  # hedef ağırlık değişince de dön
    for i, d in enumerate(idx):
        g = cur * (1 + R.iloc[i].values); k = g.sum(); v *= k; out.append(v); cur = g / k
        if d in dates or (i + 1 < len(idx) and sig.iloc[i + 1]): cur = W.iloc[min(i + 1, len(idx) - 1)].values.copy()
    return pd.Series(out, index=idx)

def main():
    S = {}
    hisse, tahvil, nakit_y = px('VFINX'), px('VFITX'), px('^IRX')
    btah = px('VBMFX')
    nakit = (1 + (nakit_y / 100) / 252).reindex(hisse.index).ffill().cumprod()
    R = pd.DataFrame(dict(hisse=hisse.pct_change(), tahvil=tahvil.pct_change(), nakit=nakit.pct_change())).loc['1991-11-01':].dropna()
    # piyasa kuralı v1 (canlı): tepe -> hisse payı tahvile
    import buyume_trend as bt
    f = pd.read_csv(os.path.join(ENG, 'piyasa_yonu', 'data', 'fred.csv'), index_col=0, parse_dates=True)
    u = f.UNRATE.dropna(); u.index = u.index + pd.Timedelta(days=45)
    spx = px('^GSPC'); u = u.reindex(spx.index, method='ffill')
    tepe, dip, *_ = bt.sinyaller(spx, u)
    st = pd.Series(np.nan, index=spx.index); st[tepe] = 0; st[dip] = 1; st = st.ffill().fillna(1).shift(1).fillna(1)  # ertesi gün uygulanır
    S['donem'] = f"{R.index[0].date()} - {R.index[-1].date()}"
    K = {}
    for h in (0, 20, 40, 60, 80, 100):
        w = dict(hisse=h / 100, tahvil=(100 - h) / 100 * 0.9, nakit=(100 - h) / 100 * 0.1) if h < 100 else dict(hisse=1, tahvil=0, nakit=0)
        K[f'hisse_{h}'] = ozet(karisim(R, w))
        wk = pd.DataFrame(index=R.index); s = st.reindex(R.index).ffill()
        wk['hisse'] = w['hisse'] * s; wk['tahvil'] = w['tahvil'] + w['hisse'] * (1 - s); wk['nakit'] = w['nakit']
        K[f'hisse_{h}_kural'] = ozet(karisim(R, wk))
    S['karisim_1991'] = K
    # alt dönemler
    AD = {}
    for a, b in (('1991-11-01', '1999-12-31'), ('2000-01-01', '2009-12-31'), ('2010-01-01', '2019-12-31'), ('2020-01-01', '2026-12-31')):
        Rx = R.loc[a:b]; sx = st.reindex(Rx.index).ffill(); row = {}
        for h in (40, 60, 80, 100):
            w = dict(hisse=h / 100, tahvil=(100 - h) / 100 * 0.9, nakit=(100 - h) / 100 * 0.1) if h < 100 else dict(hisse=1, tahvil=0, nakit=0)
            wk = pd.DataFrame(index=Rx.index); wk['hisse'] = w['hisse'] * sx; wk['tahvil'] = w['tahvil'] + w['hisse'] * (1 - sx); wk['nakit'] = w['nakit']
            o1, o2 = ozet(karisim(Rx, w)), ozet(karisim(Rx, wk))
            row[f'hisse_{h}'] = [o1['yillik'], o1['en_buyuk_dusus']]; row[f'hisse_{h}_kural'] = [o2['yillik'], o2['en_buyuk_dusus']]
        AD[f'{a[:4]}-{b[:4]}'] = row
    S['alt_donem'] = AD
    # 2) hisse payının içi: sektör fonları
    fon = ['FSPTX', 'FSPHX', 'FSENX', 'FSRBX', 'FSUTX', 'FDFAX', 'FSDAX', 'FSCHX', 'FSRFX', 'FSCSX', 'FSCPX']
    P = pd.DataFrame({t: px(t) for t in fon}).loc['1990-07-01':].dropna()
    RS = P.pct_change().dropna()
    ay = RS.resample('ME').last().index
    vol = RS.rolling(126).std()
    iv = (1 / vol).div((1 / vol).sum(axis=1), axis=0)
    ivm = iv.reindex(ay, method='ffill').shift(1).dropna()   # ay sonu hesap, ertesi ay uygulanır
    mom = (P / P.shift(252) - 1).resample('ME').last()
    top = mom.rank(axis=1, ascending=False) <= 5
    mw = top.div(top.sum(axis=1), axis=0).shift(1).dropna()
    bas = ivm.index[0]; RS2 = RS.loc[bas:]
    eq = {t: 1 / len(fon) for t in fon}
    S['hisse_ici_1991'] = dict(
        donem=f"{RS2.index[0].date()} - {RS2.index[-1].date()}",
        esit_agirlik_aylik=ozet(karisim(RS2, eq, 'ME')),
        esit_agirlik_yillik=ozet(karisim(RS2, eq, 'YE')),
        oynakliga_ters_aylik=ozet(karisim(RS2, ivm.reindex(RS2.index, method='ffill'), 'ME')),
        momentum_ilk5_aylik=ozet(karisim(RS2, mw.reindex(RS2.index, method='ffill'), 'ME')),
        sp500_fonu=ozet(hisse.loc[RS2.index[0]:]))
    HA = {}
    for a, b in (('1991-01-01', '1999-12-31'), ('2000-01-01', '2009-12-31'), ('2010-01-01', '2019-12-31'), ('2020-01-01', '2026-12-31')):
        Rx = RS2.loc[a:b]
        HA[f'{a[:4]}-{b[:4]}'] = dict(esit=ozet(karisim(Rx, eq, 'ME'))['yillik'],
                                     ters_oyn=ozet(karisim(Rx, ivm.reindex(Rx.index, method='ffill'), 'ME'))['yillik'],
                                     momentum=ozet(karisim(Rx, mw.reindex(Rx.index, method='ffill'), 'ME'))['yillik'],
                                     sp500=ozet(hisse.loc[a:b])['yillik'])
    S['hisse_ici_alt_donem'] = HA
    # 3) 2x kaldıraç erimesi
    r1 = spx.loc[BAS:].pct_change().dropna(); ucret = 0.0095 / 252
    x2 = (1 + 2 * r1 - ucret).cumprod(); x1 = (1 + r1).cumprod()
    S['kaldirac_2x_1990'] = dict(sp500_1x=ozet(x1), sp500_2x_gunluk=ozet(x2), not_='temettüsüz fiyat endeksi; 2x: günlük 2 kat + yıllık %0,95 gider')
    # 4) altın (2000-)
    g = px('GC=F'); R4 = pd.DataFrame(dict(hisse=hisse.pct_change(), tahvil=tahvil.pct_change(), altin=g.pct_change())).loc['2000-09-01':].dropna()
    S['altin_2000'] = {k: ozet(karisim(R4, w)) for k, w in dict(
        h60_t40=dict(hisse=.6, tahvil=.4, altin=0), h60_t30_a10=dict(hisse=.6, tahvil=.3, altin=.1),
        h40_t60=dict(hisse=.4, tahvil=.6, altin=0), h40_t45_a15=dict(hisse=.4, tahvil=.45, altin=.15),
        h80_t20=dict(hisse=.8, tahvil=.2, altin=0), h80_t10_a10=dict(hisse=.8, tahvil=.1, altin=.1)).items()}
    json.dump(S, open(OUT, 'w'), ensure_ascii=False, indent=1)
    print(json.dumps(S, ensure_ascii=False, indent=1))

if __name__ == '__main__' and '--bist' not in sys.argv:
    main()

def bist():
    """BIST karışımları (TL, 2005-): XU100 / altın TL / dolar. TL mevduat faizi Yahoo'da yok: nakit TL getirisi bu sınamada yok."""
    sys.path.insert(0, os.path.join(ENG, 'portfoy_araci'))
    x = px('XU100.IS'); usd = px('TRY=X'); g = px('GC=F')
    gt = (g * usd.reindex(g.index, method='ffill')).dropna()
    R = pd.DataFrame(dict(bist=x.pct_change(), altin=gt.pct_change(), dolar=usd.pct_change())).loc['2005-02-01':].dropna()
    out = dict(donem=f"{R.index[0].date()} - {R.index[-1].date()}")
    for k, w in dict(b100=dict(bist=1, altin=0, dolar=0), b80_a20=dict(bist=.8, altin=.2, dolar=0), b60_a40=dict(bist=.6, altin=.4, dolar=0), b40_a60=dict(bist=.4, altin=.6, dolar=0),
                     b60_a20_d20=dict(bist=.6, altin=.2, dolar=.2), b40_a30_d30=dict(bist=.4, altin=.3, dolar=.3), a100=dict(bist=0, altin=1, dolar=0),
                     d100=dict(bist=0, altin=0, dolar=1)).items():
        o = ozet(karisim(R, w)); out[k] = o
        # dolar cinsinden
        vu = karisim(R, w) / usd.reindex(R.index, method='ffill') * usd.reindex(R.index, method='ffill').iloc[0]
        out[k + '_usd'] = ozet(vu)
    return out

if __name__ == '__main__' and '--bist' in sys.argv:
    S = json.load(open(OUT)); S['bist_2005'] = bist(); json.dump(S, open(OUT, 'w'), ensure_ascii=False, indent=1)
    for k, v in S['bist_2005'].items(): print(k, v if isinstance(v, str) else (v['yillik'], v['en_buyuk_dusus'], v['en_kotu_1y'], v['en_kotu_3y_yillik']))
