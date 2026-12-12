"""Hisse-gun paneli: tum ozellikler t kapanisinda bilinen veriden; etiket t+1 kapanisindan baslar."""
import sys, numpy as np, pandas as pd
sys.path.insert(0, "hisse"); sys.path.insert(0, ".")
from evren import SEKTOR
from phantom_direction import data, context as C, regime4 as R4
KW = dict(gate=True, quality_exit=True, early_exit=False, min_puan=3)

def rsi(c, n=14):
    d = c.diff(); u = d.clip(lower=0).ewm(alpha=1/n, adjust=False).mean(); dn = (-d.clip(upper=0)).ewm(alpha=1/n, adjust=False).mean()
    return 100 - 100/(1 + u/dn)

def adx(h, l, c, n=14):
    up = h.diff(); dn = -l.diff()
    pdm = np.where((up > dn) & (up > 0), up, 0.0); ndm = np.where((dn > up) & (dn > 0), dn, 0.0)
    tr = pd.concat([h-l, (h-c.shift()).abs(), (l-c.shift()).abs()], axis=1).max(axis=1)
    atr = tr.ewm(alpha=1/n, adjust=False).mean()
    pdi = 100*pd.Series(pdm, c.index).ewm(alpha=1/n, adjust=False).mean()/atr
    ndi = 100*pd.Series(ndm, c.index).ewm(alpha=1/n, adjust=False).mean()/atr
    dx = 100*(pdi-ndi).abs()/(pdi+ndi)
    return dx.ewm(alpha=1/n, adjust=False).mean(), pdi, ndi, atr

def since(flag):
    """Son bayraktan beri gecen islem gunu (bayrak yoksa 999)."""
    idx = np.arange(len(flag)); last = pd.Series(np.where(flag.values, idx, np.nan), flag.index).ffill()
    return (idx - last).fillna(999).clip(upper=999)

def market_frame():
    d = data.load("data"); y, fred, op = d["yahoo"], d["fred"], d["options"]
    ctx = C.context(y, fred, d["news_sffed"]); puan = C.firsat_puani(ctx)
    def run(p):
        return R4.run(p, op["^VIX"].reindex(p.index, method="ffill"), fred.BAA10Y, fred.T10Y3M, ctx, puan, op["^VVIX"], op["^VIX9D"], **KW)
    spy = y.SPY.dropna(); o = run(spy)
    m = pd.DataFrame(index=spy.index)
    m["p_ayi"] = (o.durum == "AYI").astype(int); m["p_firsat"] = (o.durum == "FIRSAT").astype(int)
    m["p_puan"] = puan.reindex(spy.index).ffill()
    m["p_firsat_gun"] = since(o.firsat_bayrak); m["p_erken_gun"] = since(o.erken_firsat_bayrak); m["p_sok_gun"] = since(o.sok_bayrak)
    fp = o.puan.where(o.firsat_bayrak).ffill(); m["p_son_firsat_puan"] = fp.fillna(-1)
    m["p_dd252"] = spy/spy.rolling(252).max()-1; m["p_dd60"] = spy/spy.rolling(60).max()-1
    m["p_ma200"] = spy/spy.rolling(200).mean()-1; m["p_ma50"] = spy/spy.rolling(50).mean()-1
    m["p_r20"] = spy.pct_change(20); m["p_r120"] = spy.pct_change(120); m["p_rsi"] = rsi(spy)
    for c in ["vix", "vix_zirve_30g", "vix_zirve_120g", "kredi_farki", "kredi_z", "kredi_degisim_60g", "kredi_zirveden_daralma", "enflasyon_yillik",
              "tbill_degisim_250g", "egri_10y3a", "egri_ters_18ay", "reel_kisa_faiz", "issizlik_12ay_dipten_fark", "petrol_degisim_120g", "dolar_degisim_120g", "enflasyon_degisim_6ay", "kredi_degisim_20g", "tbill_degisim_120g"]:
        m["m_"+c] = ctx[c].reindex(spy.index).ffill()
    m["m_vix_oran"] = m.m_vix/m.m_vix_zirve_120g
    rsp = y.RSP.reindex(spy.index); m["p_genislik60"] = rsp.pct_change(60)-spy.pct_change(60)
    sek = {}
    for s in sorted(set(SEKTOR.values())):
        p = y[s].dropna()
        if len(p) < 300: continue
        os_ = run(p); f = pd.DataFrame(index=p.index)
        f["s_ayi"] = (os_.durum == "AYI").astype(int); f["s_ma200"] = p/p.rolling(200).mean()-1
        f["s_dd252"] = p/p.rolling(252).max()-1; f["s_r120"] = p.pct_change(120); f["s_rel120"] = p.pct_change(120)-spy.reindex(p.index).pct_change(120)
        sek[s] = f
    return m, sek, spy, run

def stock_features(df, spy, run):
    c, h, l, v = df.Close, df.High, df.Low, df.Volume
    f = pd.DataFrame(index=c.index)
    for n in (20, 50, 200): f[f"ma{n}"] = c/c.rolling(n).mean()-1
    f["ma50_200"] = c.rolling(50).mean()/c.rolling(200).mean()-1
    f["dd252"] = c/c.rolling(252).max()-1; f["dd60"] = c/c.rolling(60).max()-1; f["dip252"] = c/c.rolling(252).min()-1
    f["dd_max"] = c/c.cummax()-1
    for n in (5, 20, 60, 120, 250): f[f"r{n}"] = c.pct_change(n)
    f["mom12_1"] = c.shift(21)/c.shift(252)-1
    f["rsi14"] = rsi(c); f["rsi5"] = rsi(c, 5); f["rsi_min20"] = f.rsi14.rolling(20).min()
    e12, e26 = c.ewm(span=12, adjust=False).mean(), c.ewm(span=26, adjust=False).mean(); macd = e12-e26; sig = macd.ewm(span=9, adjust=False).mean()
    f["macd_h"] = (macd-sig)/c; f["macd"] = macd/c; f["macd_cross_gun"] = since((macd > sig) & (macd.shift() <= sig.shift()))
    a, pdi, ndi, atr = adx(h, l, c); f["adx"] = a; f["di_fark"] = pdi-ndi; f["atr"] = atr/c
    f["ema5_21"] = c.ewm(span=5, adjust=False).mean()/c.ewm(span=21, adjust=False).mean()-1
    f["hacim20_120"] = v.rolling(20).mean()/v.rolling(120).mean(); f["hacim5_60"] = v.rolling(5).mean()/v.rolling(60).mean()
    r = c.pct_change(); f["vol20"] = r.rolling(20).std()*252**.5; f["vol120"] = r.rolling(120).std()*252**.5; f["vol_oran"] = f.vol20/f.vol120
    sp = spy.reindex(c.index).ffill()
    for n in (20, 120, 250): f[f"rel{n}"] = c.pct_change(n)-sp.pct_change(n)
    f["beta120"] = r.rolling(120).cov(sp.pct_change())/sp.pct_change().rolling(120).var()
    f["yas"] = np.arange(len(c))
    o = run(c)                                                    # hissenin kendi durum makinesi
    f["h_ayi"] = (o.durum == "AYI").astype(int); f["h_firsat"] = (o.durum == "FIRSAT").astype(int)
    f["h_firsat_gun"] = since(o.firsat_bayrak); f["h_erken_gun"] = since(o.erken_firsat_bayrak)
    # etiketler: t+1 kapanisinda alim
    for H in (60, 120, 250):
        f[f"y{H}"] = c.shift(-(H+1))/c.shift(-1)-1
        f[f"ys{H}"] = (sp.shift(-(H+1))/sp.shift(-1)-1)
        f[f"mdd{H}"] = (c[::-1].rolling(H).min()[::-1].shift(-2)/c.shift(-1)-1)
    f["fiyat"] = c
    return f

if __name__ == "__main__":
    ev = sys.argv[1] if len(sys.argv) > 1 else "1"
    if ev == "2":
        from evren2 import SEKTOR2 as SEKTOR
    pan = pd.read_pickle("data/hisse_ohlcv.pkl" if ev == "1" else "data/hisse2_ohlcv.pkl"); m, sek, spy, run = market_frame()
    rows = []
    for t in pan.columns.get_level_values(0).unique():
        df = pan[t].dropna(subset=["Close"])
        f = stock_features(df, spy, run).iloc[260:]
        f = f.join(m, how="left"); s = SEKTOR[t]
        if s in sek: f = f.join(sek[s], how="left")
        f["ticker"] = t; f["sektor"] = s
        rows.append(f)
    P = pd.concat(rows).reset_index(names="tarih")
    P = P[P.tarih >= ("2001-06-01" if ev == "1" else "1994-03-01")]
    P.to_pickle("data/hisse_panel.pkl" if ev == "1" else "data/hisse2_panel.pkl"); print(P.shape, P.tarih.min(), P.tarih.max(), P.ticker.nunique())
