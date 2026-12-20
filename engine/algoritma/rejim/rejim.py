"""Üçüncü taraf "MARKET CONTEXT" rejim tablosu (Rebound / Risk-off / Caution) — açık karşılığın kurulması ve "üst üste 3 gün Rebound" sınaması.
Kaynak bulunamadı (açık tanım yok). Tablodaki 10 gün (7-18 Ara 2026) ile tutan basit kural ailesi kuruldu; sonuç tek kural değil,
tutan TÜM varyantlar üzerinden dağılım olarak verilir. Yalnız araştırma; hiçbir şey bağlanmaz.
Aile: d200 = kapanış/SMA200 − 1. Taban: d200 < −z2 → Risk-off; −z2 ≤ d200 < −z1 → Caution; aksi → Risk-on.
      Rebound: son 'bak' seans içinde Risk-off günü var VE günlük getiri ≥ 'yuk'.
  python algoritma/rejim/rejim.py"""
import os, sys, itertools, warnings
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
RJ = os.path.dirname(os.path.abspath(__file__)); BURA = os.path.dirname(RJ); ENG = os.path.dirname(BURA); sys.path[:0] = [BURA, ENG]
SON = os.path.join(RJ, "sonuc"); os.makedirs(SON, exist_ok=True)
TAB = {"2026-12-07": "C", "2026-12-08": "C", "2026-12-09": "C", "2026-12-10": "R", "2026-12-11": "R", "2026-12-14": "R", "2026-12-15": "R",
       "2026-12-16": "B", "2026-12-17": "B", "2026-12-18": "B"}
IZG = dict(z1=(0, 0.005, 0.01, 0.015), z2=(0.02, 0.025, 0.03, 0.035, 0.04), yuk=(0.005, 0.008, 0.01), bak=(1, 3, 5, 10))
HS = (5, 20, 60); MAL = 0.002          # gidiş-dönüş maliyet (10 bp + 10 bp)


def etiket(c, z1, z2, yuk, bak):
    r = c.pct_change().values; d = (c / c.rolling(200).mean() - 1).values; L = np.full(len(c), "", object); sonR = -10 ** 9
    for i in range(len(c)):
        if d[i] != d[i]: continue
        b = "R" if d[i] < -z2 else ("C" if d[i] < -z1 else "O")
        if b == "R": sonR = i
        L[i] = "B" if (r[i] >= yuk and i - sonR <= bak) else b
    return L


def olaylar(L, k=3, ara=20):
    """k gün üst üste Rebound'un ilk tamamlandığı gün; önceki olaydan ≥ ara seans sonra."""
    E = []; seri = 0; son = -10 ** 9
    for i, x in enumerate(L):
        seri = seri + 1 if x == "B" else 0
        if seri == k and i - son >= ara: E.append(i); son = i
    return E


def ileri(c, E, h):
    v = c.values; return np.array([v[i + 1 + h] / v[i + 1] - 1 - MAL for i in E if i + 1 + h < len(v)])


def main():
    import veri, buyume_trend as BT, dt_poz
    d = veri._yf(["^GSPC", "SPY", "QQQ", "^NDX", "^VIX", "^VIX3M"], "1950-01-01")
    seri = {"SPY": d["SPY"].Close, "QQQ": d["QQQ"].Close, "^GSPC": d["^GSPC"].Close, "^NDX": d["^NDX"].Close}
    for k in seri: seri[k] = seri[k][seri[k].index <= "2026-12-18"]
    sp = seri["SPY"].copy(); sp.loc["2026-12-18"] = sp.loc["2026-12-17"] * 1.0105            # tablo 18 Ara'yı gün içi (+%1,05) gösteriyor
    # 1. tablo eşleşmesi
    tut = []
    for z1, z2, yuk, bak in itertools.product(*IZG.values()):
        if z1 >= z2: continue
        L = pd.Series(etiket(sp, z1, z2, yuk, bak), sp.index)
        if all(L[pd.Timestamp(k)] == v for k, v in TAB.items()): tut.append((z1, z2, yuk, bak))
    n_top = sum(1 for z1, z2, *_ in itertools.product(*IZG.values()) if z1 < z2)
    out = [f"Tabloyla 10/10 tutan varyant: {len(tut)} / {n_top} (10 gün tanımı belirlemeye yetmiyor; sonuçlar bu {len(tut)} varyantın dağılımı)",
           f"Not: tablo 18 Ara'yı SPY +%1,05 gösteriyor, kapanış +%1,48 → tablo gün içinde alınmış; 7-17 Ara günlük yüzdeleri kapanışla aynı."]
    u = pd.read_csv(os.path.join(ENG, "piyasa_yonu", "data", "fred.csv"), index_col=0, parse_dates=True).UNRATE.dropna()
    G = seri["^GSPC"]; tg, dg, *_ = BT.sinyaller(G, u, surum=1); P = dt_poz.PAR["piyasa"]
    wm = pd.Series(dt_poz.politika(G.values, tg.values, dg.values, P["a"], P["b"], P["c"], P["K"]), G.index)
    DON = {"^GSPC": [("1962-1989", "1962-01-01", "1990-01-01"), ("1990-2007", "1990-01-01", "2008-01-01"), ("2008-2026", "2008-01-01", "2027-01-01")],
           "SPY": [("1994-2007", "1994-01-01", "2008-01-01"), ("2008-2026", "2008-01-01", "2027-01-01")],
           "QQQ": [("2000-2026", "2000-01-01", "2027-01-01")], "^NDX": [("1986-2007", "1986-01-01", "2008-01-01"), ("2008-2026", "2008-01-01", "2027-01-01")]}
    satir = []
    for ad, c in seri.items():
        idx = c.index; d200 = c / c.rolling(200).mean() - 1
        for z1, z2, yuk, bak in tut:
            L = etiket(c, z1, z2, yuk, bak); E = olaylar(L)
            # aynı koşul tabanı: son 'bak' seansta Risk-off olan günler (Rebound şartı olmadan)
            Rg = pd.Series(L == "R").rolling(bak + 1, min_periods=1).max().astype(bool).values
            for dn, a, b in DON[ad]:
                m = (idx >= a) & (idx < b); Ed = [i for i in E if m[i]]
                for h in HS:
                    x = ileri(c, Ed, h); tum = (c.shift(-h) / c - 1).values[m]; kos = (c.shift(-h) / c - 1).values[m & Rg]
                    wme = [float(wm.reindex(idx).ffill().iloc[i]) for i in Ed] if ad in ("^GSPC", "SPY") else []
                    satir.append(dict(seri=ad, donem=dn, z1=z1, z2=z2, yuk=yuk, bak=bak, h=h, olay=len(x), ort=np.mean(x) if len(x) else np.nan,
                                      medyan=np.median(x) if len(x) else np.nan, arti=np.mean(x > 0) if len(x) else np.nan,
                                      tum_ort=np.nanmean(tum), tum_arti=np.nanmean(tum[~np.isnan(tum)] > 0), kos_ort=np.nanmean(kos) if len(kos) else np.nan,
                                      wm_olayda=np.mean(wme) if wme else np.nan))
    S = pd.DataFrame(satir); S.to_csv(os.path.join(SON, "uc_rebound.csv"), index=False)
    ozet = S.groupby(["seri", "donem", "h"]).agg(varyant=("olay", "size"), olay_med=("olay", "median"), olay_min=("olay", "min"), olay_max=("olay", "max"),
                                               ort_med=("ort", "median"), ort_min=("ort", "min"), ort_max=("ort", "max"), arti_med=("arti", "median"),
                                               tum_ort=("tum_ort", "first"), tum_arti=("tum_arti", "first"), kos_ort_med=("kos_ort", "median"), wm=("wm_olayda", "median")).reset_index()
    for k in ("ort_med", "ort_min", "ort_max", "tum_ort", "kos_ort_med"): ozet[k] = (100 * ozet[k]).round(2)
    for k in ("arti_med", "tum_arti"): ozet[k] = (100 * ozet[k]).round(0)
    pd.set_option("display.width", 250)
    out.append("\n'Üst üste 3 gün Rebound' sonrası (ertesi kapanışta giriş, gidiş-dönüş %0,2 maliyet), tutan varyantlar üzerinden: olay sayısı, ortalama getiri % (medyan varyant, en düşük-en yüksek), artıda kapanma %; "
               "karşılaştırma: tüm günler, aynı koşul (son 'bak' seansta Risk-off) günleri; wm = mevcut piyasa kuralının olay günündeki ağırlığı\n" + ozet.to_string(index=False))
    # bugünkü durum
    L = etiket(sp, *tut[0]); out.append(f"\nBugün (18 Ara gün içi, ilk tutan varyant {tut[0]}): son 5 etiket {list(L[-5:])}; mevcut kural w = {wm.iloc[-1]:.2f}")
    # kendi adaylarımız (GSPC 1962+, SPY 1994+): olay sonrası 20/60 gün, aynı çerçeve
    out.append("\nKendi adaylarımız (olay = ilk gün, 20 seans ayrım; ertesi kapanış giriş, %0,2 maliyet):")
    for ad in ("^GSPC", "SPY", "QQQ"):
        c = seri[ad]; r = c.pct_change(); d200 = c / c.rolling(200).mean() - 1; dd = c / c.rolling(252).max() - 1; idx = c.index
        vx = d["^VIX"].Close.reindex(idx); v3 = d["^VIX3M"].Close.reindex(idx); vr = vx / v3
        A = {"A1 üç gün üst üste ≥ +%1 (koşulsuz)": (r >= 0.01).rolling(3).sum() == 3,
             "A2 10 günde ≥ +%8 itki, SMA200 altında": (c.pct_change(10) >= 0.08) & (d200 < 0),
             "A3 SMA200 üstüne dönüş (60 gün içinde %5+ altındaydı)": (d200 > 0) & (d200.shift(1) <= 0) & ((d200 < -0.05).rolling(60).max() == 1),
             "A4 VIX/VIX3M 1'in üstünden 0,9 altına (10 gün içinde)": (vr < 0.9) & ((vr > 1).rolling(10).max() == 1),
             "A5 %10+ düşüşte 3 günün 2'sinde ≥ +%1": ((r >= 0.01).rolling(3).sum() >= 2) & (dd <= -0.10)}
        for an, sg in A.items():
            sg = sg.fillna(False).values; E = []; son = -10 ** 9
            for i in np.flatnonzero(sg):
                if i - son >= 20: E.append(i)
                son = i if i - son >= 20 else son
            for dn, a, b in DON[ad]:
                m = (idx >= a) & (idx < b); Ed = [i for i in E if m[i]]
                if not Ed: continue
                h20, h60 = ileri(c, Ed, 20), ileri(c, Ed, 60); t20 = np.nanmean((c.shift(-20) / c - 1).values[m]); t60 = np.nanmean((c.shift(-60) / c - 1).values[m])
                out.append(f"  {ad} {dn} {an}: olay {len(Ed)}; 20g ort %{100*np.mean(h20):.2f} (tüm günler %{100*t20:.2f}), artı %{100*np.mean(h20>0):.0f}; "
                           f"60g ort %{100*np.mean(h60):.2f} (tüm %{100*t60:.2f}), artı %{100*np.mean(h60>0):.0f}")
    txt = "\n".join(out); print(txt); open(os.path.join(SON, "rejim.txt"), "w").write(txt + "\n")


if __name__ == "__main__":
    main()
