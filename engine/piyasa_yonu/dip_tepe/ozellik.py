"""Ozellikler: hepsi t gunu kapanisinda bilinen veriden (geriye donuk pencereler, yayin gecikmeleri)."""
import sys, numpy as np, pandas as pd
sys.path.insert(0, "."); sys.path.insert(0, "hisse")
from phantom_direction import data, context as C

def rsi(c, n=14):
    d = c.diff(); u = d.clip(lower=0).ewm(alpha=1/n, adjust=False).mean(); dn = (-d.clip(upper=0)).ewm(alpha=1/n, adjust=False).mean()
    return 100 - 100/(1 + u/dn)

def teknik(df: pd.DataFrame, pre="") -> pd.DataFrame:
    """Fiyat/hacim teknik gostergeleri (endeks veya hisse)."""
    c, h, l, v = df.Close, df.High, df.Low, df.Volume.replace(0, np.nan); r = c.pct_change(); f = pd.DataFrame(index=c.index)
    for n in (20, 50, 200): f[f"ma{n}"] = c/c.rolling(n).mean()-1
    f["ma50_200"] = c.rolling(50).mean()/c.rolling(200).mean()-1
    f["dd252"] = c/c.rolling(252).max()-1; f["dd60"] = c/c.rolling(60).max()-1; f["dd20"] = c/c.rolling(20).max()-1
    f["yuk252"] = c/c.rolling(252).min()-1; f["yuk60"] = c/c.rolling(60).min()-1; f["yuk20"] = c/c.rolling(20).min()-1
    f["konum252"] = (c-c.rolling(252).min())/(c.rolling(252).max()-c.rolling(252).min())
    for n in (5, 20, 60, 120, 250): f[f"r{n}"] = c.pct_change(n)
    f["rsi14"] = rsi(c); f["rsi5"] = rsi(c, 5); f["rsi_min20"] = f.rsi14.rolling(20).min(); f["rsi_max20"] = f.rsi14.rolling(20).max()
    e12, e26 = c.ewm(span=12, adjust=False).mean(), c.ewm(span=26, adjust=False).mean(); macd = (e12-e26)/c; sig = macd.ewm(span=9, adjust=False).mean()
    f["macd"] = macd; f["macd_h"] = macd-sig; f["macd_h_deg5"] = f.macd_h.diff(5)
    sd = c.rolling(20).std(); f["boll_b"] = (c-(c.rolling(20).mean()-2*sd))/(4*sd)
    tr = pd.concat([h-l, (h-c.shift()).abs(), (l-c.shift()).abs()], axis=1).max(axis=1); atr = tr.ewm(alpha=1/14, adjust=False).mean(); f["atr"] = atr/c
    up = h.diff(); dn = -l.diff(); pdm = pd.Series(np.where((up > dn) & (up > 0), up, 0.0), c.index); ndm = pd.Series(np.where((dn > up) & (dn > 0), dn, 0.0), c.index)
    pdi = 100*pdm.ewm(alpha=1/14, adjust=False).mean()/atr; ndi = 100*ndm.ewm(alpha=1/14, adjust=False).mean()/atr
    f["adx"] = (100*(pdi-ndi).abs()/(pdi+ndi)).ewm(alpha=1/14, adjust=False).mean(); f["di_fark"] = pdi-ndi
    f["vol20"] = r.rolling(20).std()*252**.5; f["vol_oran"] = f.vol20/(r.rolling(120).std()*252**.5)
    f["dusus_gun10"] = (r < 0).rolling(10).sum(); f["en_kotu_gun20"] = r.rolling(20).min(); f["en_iyi_gun20"] = r.rolling(20).max()
    f["kapanis_konum"] = ((c-l)/(h-l).replace(0, np.nan)).rolling(5).mean()                 # gun ici toparlanma
    # hacim
    f["hacim5_60"] = v.rolling(5).mean()/v.rolling(60).mean(); f["hacim20_120"] = v.rolling(20).mean()/v.rolling(120).mean(); f["hacim_zirve20"] = v.rolling(20).max()/v.rolling(120).mean()
    uv = (v*(r > 0)).rolling(20).sum(); dv = (v*(r < 0)).rolling(20).sum(); f["yukari_asagi_hacim"] = np.log(uv/dv)
    obv = (np.sign(r).fillna(0)*v.fillna(0)).cumsum(); f["obv_egim20"] = (obv-obv.shift(20))/v.rolling(120).mean()/20
    f.columns = [pre+k for k in f.columns]
    return f

GRUP = {}   # ozellik -> grup (ekleme/cikarma karsilastirmasi icin)
def piyasa_ozellik(endeks: pd.DataFrame, genislik: pd.DataFrame | None = None) -> pd.DataFrame:
    d = data.load("data"); y, fred, op = d["yahoo"], d["fred"], d["options"]; ix = endeks.index
    ctx = C.context(y, fred, d["news_sffed"]).reindex(ix, method="ffill")
    F = teknik(endeks, "p_")
    for k in F.columns: GRUP[k] = "hacim" if ("hacim" in k or "obv" in k) else "teknik"
    vix = op["^VIX"].reindex(ix).ffill(); V = pd.DataFrame(index=ix)
    V["vix"] = vix; V["vix_ort60"] = vix/vix.rolling(60).mean(); V["vix_deg5"] = vix.pct_change(5); V["vix_zirve20_oran"] = vix/vix.rolling(20).max(); V["vix_zirve120_oran"] = vix/vix.rolling(120).max()
    V["vix_zirve120"] = vix.rolling(120).max(); V["vix_dip60_oran"] = vix/vix.rolling(60).min(); V["vix_yuzdelik252"] = vix.rolling(252).rank(pct=True)
    V["vix_gercek_fark"] = vix - F.p_vol20*100                                            # ima edilen - gerceklesen oynaklik
    for k in V.columns: GRUP[k] = "vix"
    O = pd.DataFrame(index=ix); g = lambda s: op[s].reindex(ix).ffill(limit=5) if s in op.columns else pd.Series(np.nan, ix)   # kaynak bir seriyi vermezse bos birakilir
    O["vix3m_vix"] = g("^VIX3M")/vix; O["vix9d_vix"] = g("^VIX9D")/vix; O["vvix"] = g("^VVIX"); O["vvix_zirve20_oran"] = O.vvix/O.vvix.rolling(20).max()
    O["skew"] = g("^SKEW"); O["skew_deg20"] = O["skew"].diff(20); O["move"] = g("^MOVE"); O["vxn_vix"] = g("^VXN")/vix
    try:
        pc = pd.read_csv("data/putcall_cboe.csv", index_col=0, parse_dates=True).reindex(ix)
        O["putcall_hisse10"] = pc.pc_equity.rolling(10).mean(); O["putcall_toplam10"] = pc.pc_total.rolling(10).mean(); O["putcall_z"] = (O.putcall_toplam10-O.putcall_toplam10.rolling(252).mean())/O.putcall_toplam10.rolling(252).std()
    except Exception: pass
    for k in O.columns: GRUP[k] = "opsiyon"
    M = pd.DataFrame(index=ix)
    for k in ["kredi_farki", "kredi_z", "kredi_degisim_20g", "kredi_degisim_60g", "kredi_zirveden_daralma", "egri_10y3a", "tbill_degisim_250g", "enflasyon_yillik", "enflasyon_degisim_6ay", "issizlik_12ay_dipten_fark",
              "petrol_degisim_120g", "dolar_degisim_120g", "faiz10y_degisim_120g", "reel_kisa_faiz", "bakir_altin_60g"]: M["m_"+k] = ctx[k]
    hy = (y.HYG/y.IEF).reindex(ix).ffill(limit=5); M["m_hyg_ief_20g"] = hy.pct_change(20); M["m_hyg_ief_dd"] = hy/hy.rolling(120).max()-1
    for k in M.columns: GRUP[k] = "makro_kredi"
    N = pd.DataFrame(index=ix); N["haber_seviye_z"] = ctx.haber_seviye_z; N["haber_bozucu"] = ctx.haber_bozucu
    fg = pd.Series(d["fg"].squeeze()).reindex(ix).ffill(limit=5); N["korku_acgozluluk"] = fg; N["korku_acgozluluk_deg20"] = fg.diff(20)
    for k in N.columns: GRUP[k] = "haber_duygu"
    parts = [F, V, O, M, N]
    if genislik is not None:
        G = genislik.reindex(ix); [GRUP.__setitem__(k, "genislik") for k in G.columns]; parts.append(G)
    return pd.concat(parts, axis=1)

def genislik(closes: pd.DataFrame) -> pd.DataFrame:
    """Hisse evreninden piyasa genisligi (o gun islem goren hisseler uzerinden)."""
    c = closes; n = c.notna().sum(axis=1).replace(0, np.nan); G = pd.DataFrame(index=c.index)
    G["g_ma50_ustu"] = (c > c.rolling(50).mean()).sum(axis=1)/n; G["g_ma200_ustu"] = (c > c.rolling(200).mean()).sum(axis=1)/n
    G["g_20g_dip"] = (c <= c.rolling(20).min()).sum(axis=1)/n; G["g_252g_dip"] = (c <= c.rolling(252).min()*1.02).sum(axis=1)/n; G["g_252g_zirve"] = (c >= c.rolling(252).max()*0.98).sum(axis=1)/n
    r = c.pct_change(); adv = ((r > 0).sum(axis=1)-(r < 0).sum(axis=1))/n; G["g_ad10"] = adv.rolling(10).mean(); G["g_ad_itki"] = adv.rolling(10).mean()-adv.rolling(60).mean()
    rs = c.apply(rsi); G["g_rsi30_alti"] = (rs < 30).sum(axis=1)/n; G["g_rsi70_ustu"] = (rs > 70).sum(axis=1)/n
    G["g_ma50_ustu_deg10"] = G.g_ma50_ustu.diff(10); G["g_dip_zirve10"] = G.g_20g_dip.rolling(10).max()
    return G
