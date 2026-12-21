"""Denetim #10, 2. tur (ChatGPT yanıtı, 20 Ara 2026). Yalnız sınama; motor kuralı değişmez.
1. Etiket oranları, pencereler hizalı: "önceki 60 seans" = bugün HARİÇ son 60 seans (adim_oneri.py'de w60 60, t60 61 satırdı, ikisi de bugünü içeriyordu).
2. "Yeniden artırılıyor" (w<1 iken dip_al, ekranda "%w → alım") yalnız ağırlık bugün arttıysa gösterilsin önerisinin gün payı.
3. Bant+RSI adayı, ChatGPT tanımı: model ağırlığı önce bantla sınırlanır (kapanış < SMA200×0,98 → en çok 0,5; > ×1,02 → tavan kalkar; arada önceki durum),
   sonra son 20 seansta Wilder RSI14 < 30 olduysa, bant açık olsun olmasın w ← w + (1−w)/2. 1993'ten itibaren alt dönemler.
  python algoritma/denetim10b.py"""
import os, sys, warnings
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
BURA = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(BURA); sys.path[:0] = [BURA, ENG]
import tara2 as T2, buyume_trend as BT, dt_poz
from denetim10 import getiri, politika_iz, P
from adim_oneri import calis

SON = "2026-12-12"


def rsi_aday(c, w_model, rsi_kosul=True):
    s = pd.Series(c); sma = s.rolling(200).mean().values; d = s.diff()
    up = d.clip(lower=0).ewm(alpha=1 / 14, adjust=False).mean(); dn = (-d.clip(upper=0)).ewm(alpha=1 / 14, adjust=False).mean()
    rsi = (100 - 100 / (1 + up / dn)).values; r20 = pd.Series(rsi < 30).rolling(20, min_periods=1).max().astype(bool).values
    tavan = False; W = np.empty(len(c))
    for i in range(len(c)):
        if sma[i] == sma[i]:
            if c[i] < sma[i] * 0.98: tavan = True
            elif c[i] > sma[i] * 1.02: tavan = False
        w = min(w_model[i], 0.5) if tavan else w_model[i]
        if rsi_kosul and r20[i]: w = w + (1 - w) / 2
        W[i] = w
    return W


def satir(r, idx, a, b):
    m = T2.donem(np.asarray(r), idx, a, b); return f"{m['yillik']:.2f} / {m['mdd']:.1f} / {m['sharpe']:.2f}"


def main():
    out = []
    G = T2.uzun_abd().Close; G = G[G.index <= "2026-12-11"]; u, _ = BT.unrate()
    tg, dg, *_ = BT.sinyaller(G, u, surum=1); gi = G.index
    # ---- 1-2 etiketler (GSPC, 1990+, mevcut kural)
    W, KOD = calis(G.values, tg.values, dg.values, "mevcut"); m = gi >= "1990-01-01"
    once60 = lambda x: pd.Series(x).shift(1).rolling(60, min_periods=1).max().fillna(0).astype(bool).values
    dipk = np.isin(KOD, ["dip_al", "dip_bekle", "donus"]); w60 = once60(W < 1); t60 = once60(tg.values)
    out.append(f"ETİKET (GSPC 1990-01-02…{gi[-1].date()}, {m.sum()} seans, mevcut kural)")
    out.append(f"  dip/dönüş kodu (şimdi): %{100*dipk[m].mean():.1f}  [dip_al %{100*(KOD=='dip_al')[m].mean():.1f}, donus %{100*(KOD=='donus')[m].mean():.1f}, dip_bekle %{100*(KOD=='dip_bekle')[m].mean():.1f}]")
    for ad, k in (("önceki 60 seansta w<1 (bugün hariç)", w60), ("önceki 60 seansta tepe uyarısı (bugün hariç)", t60)):
        g = dipk & k
        out.append(f"  gösterim '{ad}': %{100*g[m].mean():.1f}  [dip_al %{100*(g&(KOD=='dip_al'))[m].mean():.1f}, donus %{100*(g&(KOD=='donus'))[m].mean():.1f}]")
    artir = (KOD == "dip_al") & (W < 1); bugun = np.r_[False, W[1:] > W[:-1]]
    out.append(f"  'yeniden artırılıyor' (w<1 iken dip_al): şimdi %{100*artir[m].mean():.2f} ({int(artir[m].sum())} gün); yalnız w bugün arttıysa %{100*(artir&bugun)[m].mean():.2f} ({int((artir&bugun)[m].sum())} gün)")
    son = dipk & w60
    oneri = son & ~(artir & ~bugun)
    out.append(f"  birleşik öneri (dip/dönüş yalnız önceki 60 seansta w<1 olduysa; 'yeniden artırılıyor' yalnız w bugün arttıysa): %{100*oneri[m].mean():.1f}")
    f60 = pd.Series(G.values).shift(-60).values / G.values - 1
    for ad, g in (("tüm günler", np.ones(len(G), bool)), ("dip/dönüş (şimdi)", dipk), ("önceki 60 seansta w<1", dipk & w60), ("birleşik öneri", oneri)):
        k = g & m & ~np.isnan(f60)
        out.append(f"  sonraki 60 seans S&P: {ad}: ort %{100*f60[k].mean():.2f}, artı %{100*(f60[k]>0).mean():.0f}, n={k.sum()}")
    out.append(f"  son gün {gi[-1].date()}: w={W[-1]}, kod={KOD[-1]}, önceki 60 seansta w<1={bool(w60[-1])} → öneriyle {'aynı' if oneri[-1] else 'Tam pozisyon'}")
    # ---- 3 RSI adayı
    y = pd.read_csv(os.path.join(ENG, "piyasa_yonu", "data", "yahoo.csv"), index_col=0, parse_dates=True); spy = y.SPY.dropna(); si = spy.index; c = spy.values
    son3 = (si[-1] - pd.Timedelta(days=365 * 3)).strftime("%Y-%m-%d")
    DON = [("1993-2000", "1993-01-01", "2001-01-01"), ("2001-13", "2001-01-01", "2014-01-01"), ("2014-26", "2014-01-01", SON), ("son 3 yıl", son3, SON),
           ("1993-2026", "1993-01-01", SON), ("2001-2026", "2001-01-02", SON)]
    # A: GSPC sinyali (1961'den ısınmış), SPY ile işlem, 1993-02+  B: SPY kendi sinyali (denetçi kurulumu; SMA200 1993-11'de dolar)
    wg = dt_poz.politika(G.values, tg.values, dg.values, P["a"], P["b"], P["c"], P["K"]); wgs = pd.Series(wg, gi).reindex(si).ffill().fillna(1).values
    ts, ds, *_ = BT.sinyaller(spy, u, surum=1); ws, _, _ = politika_iz(c, ts.values, ds.values)
    for ad, wm, px in (("A: GSPC sinyali + SPY işlem", wgs, c), ("B: SPY kendi sinyali (denetçi kurulumu)", ws, c)):
        for bp in (10, 30):
            out.append(f"\nRSI ADAYI · {ad} · {bp} bp · yıllık % / azami düşüş % / Sharpe (SPY {si[0].date()}…{si[-1].date()}, nakit 0)")
            seri = {"al-tut": getiri(px, np.ones(len(px)), 0), "mevcut": getiri(px, wm, bp), "bant (RSI'sız)": getiri(px, rsi_aday(px, wm, False), bp),
                    "bant+RSI (ChatGPT)": getiri(px, rsi_aday(px, wm, True), bp)}
            out.append("  dönem | " + " | ".join(seri))
            for dn, a, b in DON:
                out.append(f"  {dn} | " + " | ".join(satir(r, si, a, b) for r in seri.values()))
    # GSPC üzerinde (sinyal + işlem endeks), 1963+ ek kontrol
    wr = rsi_aday(G.values, wg, True); rg = np.r_[0.0, G.values[1:] / G.values[:-1] - 1]
    out.append("\nRSI ADAYI · C: GSPC sinyal + GSPC işlem (fiyat endeksi), 10 bp")
    out.append("  dönem | mevcut | bant+RSI")
    for dn, a, b in (("1963-72", "1963-01-01", "1973-01-01"), ("1973-82", "1973-01-01", "1983-01-01"), ("1983-92", "1983-01-01", "1993-01-01"),
                     ("1993-2000", "1993-01-01", "2001-01-01"), ("2001-13", "2001-01-01", "2014-01-01"), ("2014-26", "2014-01-01", SON), ("1963-2026", "1963-01-01", SON)):
        out.append(f"  {dn} | {satir(getiri(G.values, wg, 10), gi, a, b)} | {satir(getiri(G.values, wr, 10), gi, a, b)}")
    print("\n".join(out)); open(os.path.join(T2.SON, "denetim10b.txt"), "w").write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
