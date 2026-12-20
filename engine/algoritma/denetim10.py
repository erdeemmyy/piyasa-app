"""Denetim #10 (GitHub issue #10) doğrulaması. Hiçbir kural değiştirilmez; motor dosyaları yalnızca okunur.

  python algoritma/denetim10.py

A. ABD — buyume_trend (v1) + dt_poz.politika (PAR['piyasa']):
   1. Denetçinin kurulumu: piyasa_yonu/data/yahoo.csv SPY + fred.csv UNRATE, 2001-01-02 … 2026-12-11.
   2. Uyarı günü sayısı, uyarı günlerinde w=1, "dip" koşulunun doğru olduğu gün payı.
   3. adim() içinde dönüş teyidinin risk tavanını geçersiz kıldığı günler.
   4. Canlı yol (yon.py: gün sayacı = np.busday_count, durum dosyası) ile sınama yolu (seans sırası) ağırlık farkı.
   5. GSPC sinyali + SPY ile işlem, 10/30 bp, kriz dönemlerine göre katkı.
   6. %10 ZigZag tepelerine göre: 20 seans önce uyarı (tahmin) / sonra uyarı (teyit) ayrımı.
B. ABD — denetçinin bant + RSI adayı (eşikler sabit, bizim yorumumuzla yeniden kuruldu).
C. BIST — oos_odip20 / oos_tepe sinyal sayıları ile dt_piyasa.csv farkı."""
import os, sys, warnings
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
BURA = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(BURA); sys.path[:0] = [BURA, ENG]
import tara2 as T2, buyume_trend as BT, dt_poz
sys.path.insert(0, os.path.join(ENG, "piyasa_yonu", "dip_tepe"))

P = dt_poz.PAR["piyasa"]; BAS, SON = "2001-01-02", "2026-12-11"


def metr(r, idx, a=BAS, b=None):
    return T2.donem(np.asarray(r), idx, a, b)


def getiri(px, w, bp=10):
    rg = np.r_[0.0, px[1:] / px[:-1] - 1]; ws = np.r_[1.0, 1.0, w[:-2]]; w1 = np.r_[1.0, w[:-1]]
    return ws * rg - np.abs(np.diff(np.r_[1.0, w1])) * bp / 1e4


def politika_iz(c, tepe, dip):
    """dt_poz.politika'nın aynısı + her gün dönüş teyidinin tavanı kaldırıp kaldırmadığı."""
    s = pd.Series(c); mu = s.rolling(50, min_periods=25).mean().values; mk = s.rolling(20, min_periods=10).mean().values
    d = dict(w=1.0, lt=-10 ** 9, ld=-10 ** 9, dmin=None, azalt=False); W, KOD, AS = [], [], []
    for i in range(len(c)):
        once = d["w"]; r = dt_poz.adim(d, i, float(c[i]), mu[i], mk[i], bool(tepe[i]), bool(dip[i]), P["a"], P["b"], P["c"], P["K"])
        ta = (i - d["lt"]) <= P["K"]
        W.append(r["w"]); KOD.append(r["kod"]); AS.append(bool(ta and r["kod"] == "donus" and r["w"] >= 1))
    return np.array(W), np.array(KOD), np.array(AS)


def canli_yol(c, idx, tepe, dip):
    """yon.py'nin canlı yolu: her gün bir kez, gun = busday_count('2000-01-03', tarih), ortalamalar son 50/20 kapanıştan."""
    d = {}; W = []
    for i in range(len(c)):
        g = int(np.busday_count("2000-01-03", str(idx[i].date())))
        lo = c[max(0, i - 49): i + 1]; lk = c[max(0, i - 19): i + 1]
        r = dt_poz.adim(d, g, float(c[i]), float(lo.mean()), float(lk.mean()), bool(tepe[i]), bool(dip[i]), P["a"], P["b"], P["c"], P["K"]); W.append(r["w"])
    return np.array(W)


def zigzag_tepeler(c, thr=0.10):
    hi = lo = 0; yon = 0; T = []
    for i in range(1, len(c)):
        if yon >= 0 and c[i] > c[hi]: hi = i
        if yon <= 0 and c[i] < c[lo]: lo = i
        if yon >= 0 and c[i] <= c[hi] * (1 - thr): T.append(hi); yon = -1; lo = i
        elif yon <= 0 and c[i] >= c[lo] * (1 + thr): yon = 1; hi = i
    return T


def aday_bant_rsi(c, w_model, rsi_kosul=True):
    """Denetçinin adayı (bizim yorumumuz): kapanış < SMA200×0,98 → tavan %50; > SMA200×1,02 → tavan kalkar; arada önceki durum.
    Tavan etkinken son 20 seansta RSI14 < 30 olduysa, tavanla model hedefi arasındaki farkın yarısı eklenir (bir kez, günlük bileşik değil)."""
    s = pd.Series(c); sma = s.rolling(200).mean().values; d = s.diff()
    up = d.clip(lower=0).ewm(alpha=1 / 14, adjust=False).mean(); dn = (-d.clip(upper=0)).ewm(alpha=1 / 14, adjust=False).mean()
    rsi = (100 - 100 / (1 + up / dn)).values; rsi20 = pd.Series(rsi < 30).rolling(20, min_periods=1).max().astype(bool).values
    tavan = False; W = np.empty(len(c))
    for i in range(len(c)):
        if sma[i] == sma[i]:
            if c[i] < sma[i] * 0.98: tavan = True
            elif c[i] > sma[i] * 1.02: tavan = False
        w = w_model[i]
        if tavan:
            wc = min(w, 0.5); w = wc + (0.5 * (w - wc) if (rsi_kosul and rsi20[i]) else 0.0)
        W[i] = w
    return W


def main():
    out = []
    y = pd.read_csv(os.path.join(ENG, "piyasa_yonu", "data", "yahoo.csv"), index_col=0, parse_dates=True)
    u = pd.read_csv(os.path.join(ENG, "piyasa_yonu", "data", "fred.csv"), index_col=0, parse_dates=True).UNRATE.dropna()
    spy = y.SPY.dropna()
    # sinyal geçmişi için 2001 öncesi de gerekir; denetçi aralığı 2001-01-02…2026-12-11
    tepe, dip, *_ = BT.sinyaller(spy, u); c = spy.values; idx = spy.index; m = (idx >= BAS) & (idx <= SON)
    W, KOD, AS = politika_iz(c, tepe.values, dip.values)
    w0 = dt_poz.politika(c, tepe.values, dip.values, P["a"], P["b"], P["c"], P["K"])
    out.append(f"A1 seans {m.sum()} ({idx[m][0].date()}…{idx[m][-1].date()}); politika_iz == dt_poz.politika: {np.allclose(W, w0)}")
    t = tepe.values & m
    out.append(f"A2 tepe (risk uyarısı) günü {t.sum()}; bunların w=1 olanı {(t & (W >= 1)).sum()}; dip koşulu doğru gün payı %{100*dip.values[m].mean():.2f}")
    out.append(f"A2b uyarı etkin (son K=10 günde tepe) gün {sum(1 for i in np.flatnonzero(m) if tepe.values[max(0,i-10):i+1].any())}")
    out.append(f"A3 dönüş teyidinin tavanı kaldırdığı gün (uyarı etkinken w=1'e dönüş) {(AS & m).sum()}; ekranda 'dip_al' kodlu gün payı %{100*np.mean(KOD[m]=='dip_al'):.1f}, 'donus' %{100*np.mean(KOD[m]=='donus'):.1f}")
    r = getiri(c, W); mm = metr(r, idx, BAS, "2026-12-12")
    out.append(f"A1b SPY sınaması (10 bp, nakit 0): %{mm['yillik']:.2f} / %{mm['mdd']:.2f} / Sharpe {mm['sharpe']:.2f}  (denetçi: %9,88 / −%33,72)")
    WL = canli_yol(c, idx, tepe.values, dip.values); fark = np.abs(WL - W) > 1e-9
    out.append(f"A4 canlı yol (iş günü sayacı) ile sınama yolu farklı ağırlık verdiği gün {(fark & m).sum()} / {m.sum()}; bu günlerde ortalama |fark| {np.abs(WL-W)[fark & m].mean() if (fark & m).any() else 0:.3f}")
    rl = getiri(c, WL); ml = metr(rl, idx, BAS, "2026-12-12"); out.append(f"A4b canlı yolla sınama: %{ml['yillik']:.2f} / %{ml['mdd']:.2f} / {ml['sharpe']:.2f}")
    # A5 GSPC sinyali, SPY ile işlem; 10/30 bp; krizler
    import veri
    G = veri._yf(["^GSPC"], "1999-01-01")["^GSPC"].Close; G = G[G.index <= SON]
    tg, dg, *_ = BT.sinyaller(G, u); wg = dt_poz.politika(G.values, tg.values, dg.values, P["a"], P["b"], P["c"], P["K"])
    wgs = pd.Series(wg, G.index).reindex(idx).ffill().fillna(1).values
    for bp in (10, 30):
        a = metr(getiri(c, wgs, bp), idx, BAS, "2026-12-12"); b = metr(getiri(c, np.ones(len(c)), 0), idx, BAS, "2026-12-12")
        out.append(f"A5 GSPC sinyali + SPY işlem, {bp} bp: %{a['yillik']:.2f} / %{a['mdd']:.2f} / {a['sharpe']:.2f}   (al-tut SPY %{b['yillik']:.2f} / %{b['mdd']:.2f} / {b['sharpe']:.2f})")
    rs = pd.Series(getiri(c, wgs, 10), idx); ra = pd.Series(getiri(c, np.ones(len(c)), 0), idx)
    KRIZ = [("2001-02 dot-com", "2001-01-02", "2003-03-31"), ("2007-09 kriz", "2007-10-01", "2009-06-30"), ("2011 borç", "2011-07-01", "2011-12-31"),
            ("2015-16", "2015-08-01", "2016-03-31"), ("2018 Q4", "2018-10-01", "2019-03-31"), ("2020 Covid", "2020-02-19", "2020-08-31"),
            ("2022", "2022-01-01", "2022-12-31"), ("2025 Nisan", "2025-02-19", "2025-07-31")]
    top = 0
    for ad, a, b in KRIZ:
        k = (rs.index >= a) & (rs.index <= b); f = 100 * ((1 + rs[k]).prod() - (1 + ra[k]).prod()); top += f
        out.append(f"A5b {ad}: kural %{100*((1+rs[k]).prod()-1):+.1f}, al-tut %{100*((1+ra[k]).prod()-1):+.1f}, fark {f:+.1f} puan")
    dis = ~np.zeros(len(rs), bool)
    for ad, a, b in KRIZ: dis &= ~((rs.index >= a) & (rs.index <= b))
    dis &= (rs.index >= BAS)
    out.append(f"A5c kriz dışı günler: kural yıllık %{100*((1+rs[dis]).prod()**(252/dis.sum())-1):.2f}, al-tut %{100*((1+ra[dis]).prod()**(252/dis.sum())-1):.2f}")
    # A6 zigzag tepeleri: tahmin (tepeden önceki 20 seans) / teyit (sonraki 20 seans)
    gi = G.index; Tz = [i for i in zigzag_tepeler(G.values) if gi[i] >= pd.Timestamp(BAS)]; tv = tg.values
    once = sum(tv[max(0, i - 20): i + 1].any() for i in Tz); sonra = sum((not tv[max(0, i - 20): i + 1].any()) and tv[i + 1: i + 21].any() for i in Tz)
    out.append(f"A6 GSPC %10 ZigZag tepesi {len(Tz)}: tepeden önceki 20 seansta uyarı {once}, yalnız sonraki 20 seansta (teyit) {sonra}, hiç (±20) {len(Tz)-once-sonra}")
    # B aday
    for ad, rk in (("bant+RSI", True), ("bant (RSI'sız)", False)):
        Wa = aday_bant_rsi(c, W, rk); ma_ = metr(getiri(c, Wa), idx, BAS, "2026-12-12")
        out.append(f"B {ad} (SPY, 10 bp): %{ma_['yillik']:.2f} / %{ma_['mdd']:.2f} / {ma_['sharpe']:.2f}")
        for a, b in (("2001-01-02", "2014-01-01"), ("2014-01-01", "2026-12-12")):
            x = metr(getiri(c, Wa), idx, a, b); z = metr(r, idx, a, b); out.append(f"   {a[:4]}-{b[:4]}: aday %{x['yillik']:.2f}/%{x['mdd']:.1f}/{x['sharpe']:.2f}  mevcut %{z['yillik']:.2f}/%{z['mdd']:.1f}/{z['sharpe']:.2f}")
    # C BIST
    from fit import esik_genisleyen
    D = os.path.join(ENG, "bist_kod", "sonuclar"); dtp = pd.read_csv(os.path.join(D, "dt_piyasa.csv"))
    for h in ("odip20", "tepe"):
        o = pd.read_csv(os.path.join(D, f"oos_{h}.csv"), parse_dates=["tarih"]); th = esik_genisleyen(o, 0.95, 500); sg = (o.p >= th) & th.notna()
        th2 = o.p.expanding().quantile(0.95).shift(1); th2[o.p.expanding().count() <= 500] = np.nan; sg2 = (o.p >= th2) & th2.notna()
        g = dtp[(dtp.model == "gbm") & (dtp.hedef == h)].sinyal_gun.iloc[0]
        canli = float(np.quantile(o.p.values, 0.95))
        out.append(f"C {h}: CSV {len(o)} satır {o.tarih.min().date()}…{o.tarih.max().date()}, eşik sonrası gün {th.notna().sum()}, sinyal (esik_genisleyen) {sg.sum()}, "
                   f"(algoritma kolu tabanı) {sg2.sum()}; dt_piyasa.csv gbm {g}; p eşsiz değer {o.p.nunique()}, bist_dt.py canlı eşik (tüm örnek %95) {canli:.4f}")
    print("\n".join(out)); open(os.path.join(T2.SON, "denetim10.txt"), "w").write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
