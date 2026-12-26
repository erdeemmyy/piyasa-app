"""Uc vade icin swing stratejileri.

Her strateji, t gunu KAPANISINDA hesaplanan bir `skor` tablosu dondurur (yuksek = daha iyi aday,
NaN = uygun degil). Islem t+1 ACILISINDA yapilir. Parametreler literaturden alinmis ve
backtest'te AYARLANMAMISTIR (bkz. README: veri madenciligi notu).

Vadeler
  gunluk   : 1-2 gun  - kisa vadeli asiri tepki / donus (Lehmann 1990, Jegadeesh 1990,
                         Collin-Dufresne & Daniel 2014; pratisyen: Connors RSI(2))
  haftalik : ~5 gun   - artik (residual) getiri donusu (Avellaneda & Lee 2010,
                         Da, Liu & Schaumburg 2013)
  aylik    : ~21 gun  - momentum + 52 hafta zirvesine yakinlik + piyasa trend filtresi
                         (Jegadeesh & Titman 1993, George & Hwang 2004, Moskowitz-Ooi-Pedersen 2012)
Her vade icin bir de onceki raporda anlatilan klasik "teknik" kural karsilastirma icin vardir.
"""
import numpy as np
import pandas as pd
from . import gostergeler as g

MIN_FIYAT = 5.0
MIN_DOLAR_HACIM = 20e6      # 20 gunluk ortalama islem hacmi (USD)


def hazirla(px, faktor_kapanis, spy_kapanis, durum=None, sektor=None):
    """Tum stratejilerin ortak gostergeleri. px: veri.panel_yukle ciktisi.
    durum: piyasa yonu algoritmasinin gunluk durumu (NORMAL/AYI/FIRSAT), yoksa yalniz SPY 200g kullanilir.
    sektor: hisse -> sektor sozlugu (sektor siniri icin)."""
    O, H, L, C, V = (px[k] for k in ["Open", "High", "Low", "Close", "Volume"])
    B = dict(O=O, H=H, L=L, C=C, V=V)
    B["sma5"] = g.sma(C, 5); B["sma50"] = g.sma(C, 50); B["sma200"] = g.sma(C, 200)
    B["ema20"] = g.ema(C, 20); B["ema50"] = g.ema(C, 50)
    B["ema65"] = g.ema(C, 65)               # ~13 haftalik EMA (Elder ucuz ekran, gunluk veride)
    B["atr10"] = g.atr(H, L, C, 10); B["atr14"] = g.atr(H, L, C, 14); B["atr22"] = g.atr(H, L, C, 22)
    B["rsi2"] = g.rsi(C, 2); B["rsi14"] = g.rsi(C, 14)
    B["ibs"] = g.ibs(H, L, C)
    B["dv20"] = g.dolar_hacim(C, V)
    B["mom"] = g.momentum_12_1(C)
    B["z52"] = g.zirve52_orani(C)
    B["z5"], B["beta"] = g.artik_getiri_z(C, faktor_kapanis, k=5)
    B["z1"], _ = g.artik_getiri_z(C, faktor_kapanis, k=1)
    spy = spy_kapanis.reindex(C.index).ffill()
    spy_ok = spy > g.sma(spy, 200)
    B["spy_ok"] = pd.DataFrame(np.repeat(spy_ok.values[:, None], C.shape[1], axis=1), index=C.index, columns=C.columns)
    B["likit"] = (C >= MIN_FIYAT) & (B["dv20"] >= MIN_DOLAR_HACIM)
    # --- rapor kurallari icin ek gostergeler ---
    B["beta252"] = g.beta_piyasa(C, spy)
    B["max21"] = g.max_getiri(C, 21)
    B["ioz"] = g.ozgul_oynaklik(C, spy, B["beta252"], 60)
    lik = B["likit"]
    B["piyango"] = (B["max21"].where(lik).rank(axis=1, pct=True) >= 0.8) | (B["ioz"].where(lik).rank(axis=1, pct=True) >= 0.8)
    spy_ret10 = spy / spy.shift(10) - 1
    B["spy_ret10"] = _yay(spy_ret10, C)
    # rejim: FIRSAT (piyasa yonu FIRSAT), AYI (piyasa yonu AYI veya SPY < 200g), aksi halde NORMAL.
    # Piyasa yonu durumu bir gun gecikmeli kullanilir (temkinli).
    rj = pd.Series("NORMAL", index=C.index)
    rj[~spy_ok.fillna(False)] = "AYI"
    if durum is not None:
        d = durum.shift(1).reindex(C.index).ffill()
        rj[d == "AYI"] = "AYI"
        rj[d == "FIRSAT"] = "FIRSAT"
    B["rejim"] = rj
    B["sektor"] = pd.Series({t: (sektor or {}).get(t, "?") for t in C.columns})
    return B


def _yay(seri, C):
    return pd.DataFrame(np.repeat(seri.reindex(C.index).values[:, None], C.shape[1], axis=1), index=C.index, columns=C.columns)


# Rejime gore long beta araligi (rapor: "Beta ne olmali" tablosu)
LONG_BETA = {"NORMAL": (0.5, 1.2), "AYI": (-np.inf, 0.5), "FIRSAT": (1.2, 1.8)}


def long_kurallari(B):
    """Rapordaki long kurallari: likidite, piyango elemesi (MAX ve ozgul oynaklik en ust %20 disarida),
    rejime gore beta araligi, NORMAL/AYI'da hisse 200 gunluk ortalamanin ustunde."""
    rj = B["rejim"]
    alt = _yay(rj.map(lambda x: LONG_BETA[x][0]), B["C"])
    ust = _yay(rj.map(lambda x: LONG_BETA[x][1]), B["C"])
    beta_ok = (B["beta252"] >= alt) & (B["beta252"] <= ust)
    trend_ok = (B["C"] > B["sma200"]) | _yay(rj == "FIRSAT", B["C"])
    return B["likit"] & ~B["piyango"] & beta_ok & trend_ok


def kurallarla(fn):
    """Bir long stratejiyi rapor kurallariyla sarar."""
    def sar(B):
        skor, p = fn(B)
        # rapor kurallari zaten dusuk betali hisse sectigi icin oynaklik olceklemesi burada dususu azaltmadi
        # (2019-2026'da iki evrende de artti) -> kurallar surumunde kapali
        p = {k: v for k, v in p.items() if k != "oynaklik_hedef"}
        return skor.where(long_kurallari(B)), dict(p, sektor_siniri=3)
    sar.__doc__ = (fn.__doc__ or "") + "\n    + rapor kurallari (long_kurallari), sektor basina en fazla 3 pozisyon."
    return sar


# ---------------------------------------------------------------- SHORT (~5 gun)
def short_tepki(B):
    """Rapordaki tek hisse short kurali: rejim AYI (FIRSAT degil) ve piyasa son 10 gunde %5'ten fazla
    dusmemis (cokus sonrasi toparlanmaya yakalanmamak icin); hisse 12-1 momentumu en alt %20, kapanis
    SMA200 alti, MAX en ust %40, RSI(2) > 90 (dusus trendinde tepki yukselisi), beta 1,0-1,5.
    Skor: en zayif momentum once. Risk long'un yarisi, stop 2 ATR, 5 gun."""
    lik = B["likit"]
    mom_r = B["mom"].where(lik).rank(axis=1, pct=True)
    max_r = B["max21"].where(lik).rank(axis=1, pct=True)
    rejim_ok = _yay(B["rejim"] == "AYI", B["C"]) & (B["spy_ret10"] > -0.05)
    ok = (lik & rejim_ok & (mom_r <= 0.2) & (B["C"] < B["sma200"]) & (max_r >= 0.6) & (B["rsi2"] > 90)
          & (B["beta252"] >= 1.0) & (B["beta252"] <= 1.5))
    return (-mom_r).where(ok), dict(tut=5, stop_atr=2.0, atr="atr14", hedef_R=None, yon=-1, risk_carpani=0.5, sektor_siniri=3)


# ---------------------------------------------------------------- GUNLUK (1-2 gun)
def gunluk_donus(B):
    """Uzun vadeli yukselis trendindeki hissede 1-3 gunluk asiri satis.
    Uygun: likit, kapanis > SMA200, RSI(2) < 10, IBS < 0,25 (gunun dibine yakin kapanis).
    Skor: en negatif 1 gunluk artik getiri (en asiri tepki) once."""
    ok = B["likit"] & (B["C"] > B["sma200"]) & (B["rsi2"] < 10) & (B["ibs"] < 0.25)
    return (-B["z1"]).where(ok), dict(tut=2, stop_atr=2.5, atr="atr10", hedef_R=None)


def gunluk_teknik(B):
    """Onceki rapordaki 1 gunluk kurulum (gunluk veriyle yaklasik): EMA20 > EMA50, fiyat 20 EMA'ya
    geri cekilmis (en fazla 1 ATR uzakta), RSI(14) 40-50 bandinda. Skor: -RSI14."""
    yakin = (B["C"] - B["ema20"]).abs() <= B["atr14"]
    ok = B["likit"] & (B["ema20"] > B["ema50"]) & yakin & (B["rsi14"] >= 40) & (B["rsi14"] <= 50)
    return (-B["rsi14"]).where(ok), dict(tut=2, stop_atr=1.5, atr="atr14", hedef_R=2.0)


# ---------------------------------------------------------------- HAFTALIK (~5 gun)
def haftalik_artik_donus(B):
    """Sektorune gore 5 gunde asiri dusmus (artik z < -1,5) ve uzun vadede yukselis trendindeki hisse.
    Skor: -z5 (en asiri artik dusus once)."""
    ok = B["likit"] & (B["C"] > B["sma200"]) & (B["z5"] < -1.5)
    return (-B["z5"]).where(ok), dict(tut=5, stop_atr=2.0, atr="atr14", hedef_R=None)


def haftalik_teknik(B):
    """Elder Uclu Ekran yaklasimi: 13 haftalik EMA (~65 gun) yukari egimli, EMA20 > EMA50,
    gunluk RSI(14) 30-45 (geri cekilme). Skor: -RSI14. Stop 2 ATR, hedef 2R."""
    trend = (B["ema65"] > B["ema65"].shift(5)) & (B["ema20"] > B["ema50"])
    ok = B["likit"] & trend & (B["rsi14"] >= 30) & (B["rsi14"] <= 45)
    return (-B["rsi14"]).where(ok), dict(tut=5, stop_atr=2.0, atr="atr14", hedef_R=2.0)


# ---------------------------------------------------------------- AYLIK (~21 gun)
def aylik_momentum(B):
    """Piyasa (SPY) 200 gunluk ortalamanin ustunde, hissenin 12-1 ay getirisi pozitif ve
    52 hafta zirvesine %10 icinde. Skor: momentum ve zirve oraninin kesitsel sira ortalamasi."""
    ok = B["likit"] & B["spy_ok"] & (B["mom"] > 0) & (B["z52"] >= 0.90)
    skor = 0.5 * B["mom"].rank(axis=1, pct=True) + 0.5 * B["z52"].rank(axis=1, pct=True)
    # oynaklik_hedef: Barroso & Santa-Clara (2015) oynaklik olcekleme, kaldiracsiz. Yalniz dususu sinirlamak icin
    # (2011-2026 testinde azami dusus 4/4 hucrede azaldi, getiri 1-4,5 puan dustu, Sharpe degismedi).
    return skor.where(ok), dict(tut=21, stop_atr=3.0, atr="atr22", hedef_R=None, oynaklik_hedef=0.12)


def aylik_teknik(B):
    """Klasik trend + geri cekilme: kapanis > SMA50 > SMA200, fiyat SMA50'nin en fazla %3 ustunde,
    RSI(14) < 50. Skor: -RSI14. Stop 3 ATR(22), hedef 3R."""
    ok = B["likit"] & (B["C"] > B["sma50"]) & (B["sma50"] > B["sma200"]) & (B["C"] <= B["sma50"] * 1.03) & (B["rsi14"] < 50)
    return (-B["rsi14"]).where(ok), dict(tut=21, stop_atr=3.0, atr="atr22", hedef_R=3.0)


STRATEJILER = {
    "gunluk_donus": gunluk_donus,
    "gunluk_teknik": gunluk_teknik,
    "haftalik_artik_donus": haftalik_artik_donus,
    "haftalik_teknik": haftalik_teknik,
    "aylik_momentum": aylik_momentum,
    "aylik_teknik": aylik_teknik,
    "gunluk_donus_kurallar": kurallarla(gunluk_donus),
    "haftalik_artik_donus_kurallar": kurallarla(haftalik_artik_donus),
    "aylik_momentum_kurallar": kurallarla(aylik_momentum),
    "short_tepki": short_tepki,
}
VADE = {"gunluk_donus": "1 gun", "gunluk_teknik": "1 gun", "haftalik_artik_donus": "1 hafta",
        "haftalik_teknik": "1 hafta", "aylik_momentum": "1 ay", "aylik_teknik": "1 ay",
        "gunluk_donus_kurallar": "1 gun", "haftalik_artik_donus_kurallar": "1 hafta",
        "aylik_momentum_kurallar": "1 ay", "short_tepki": "1 hafta (short)"}
