"""Swing/trade kurulumlarında "yeni long açılsın mı" kararını hangi piyasa filtresi yönetmeli? (koordinatör sorusu, 13 Ara 2026)

  python algoritma/swing_rejim.py bist
  python algoritma/swing_rejim.py abd

Kurulumlar motorun kendi kurulum motoruyla üretilir (trade_engine.setup, 'aylik' pencere: günlük mum, haftalık yön filtresi, min RR 2,0,
hedef en az %10, BIST'te pazar.PAZAR['bist'].get('cikar') türleri çıkarılır). Motor dosyaları yalnızca okunur.
Her gün, her hisse için kurulum varsa aday işlem: anlık giriş (kapanış) ya da bekleyen giriş (5 gün içinde tetiklenirse).
Çıkış: stop (−1R) ya da 2. hedef (t2) önce hangisi gelirse; 30 işlem gününde gelmezse kapanıştan. Aynı hisse için işlem açıkken yenisi açılmaz.
Aynı gün hem stop hem hedef aralıkta ise stop sayılır (temkinli).
Filtreler (o gün kapanışında bilinen bilgiyle):
  hepsi     filtre yok
  trend     endeks 200 günlük ortalamanın üstünde (swing_kural.rejim_pazar / rejim'in 200 gün kısmı)
  BIST: yon2 rozeti (AL/ZAYIF AL = olumlu, SAT = olumsuz; dinamik ağırlık yalnız geçmişle, yon2.agirlikli)
  ABD : büyüme-trend (motorun güncel piyasa kuralı) ve regime4 yerine kullanılabilir veri yoksa atlanır
  birleşimler: VE / VEYA, ve motorun bugünkü kuralı (trend VE rozet≠SAT)."""
import os, sys, time, warnings
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from multiprocessing import Pool
BURA = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(BURA); sys.path.insert(0, BURA); sys.path.insert(0, ENG)
import veri

SON = os.path.join(BURA, "sonuclar"); AG = {'Open': 'first', 'High': 'max', 'Low': 'min', 'Close': 'last', 'Volume': 'sum'}
SURE, BEKLE = 30, 5


def adaylar(arg):
    t, df, bas, cikar = arg
    import trade_engine as TE
    try:
        d = TE.ind(df); wk = TE.ind(df.resample('W-FRI').agg(AG).dropna())
    except Exception:
        return []
    out = []; idx = d.index; H = d.High.values; L = d.Low.values; C = d.Close.values; wix = wk.index
    i0 = max(200, int(np.searchsorted(idx, pd.Timestamp(bas))))
    for i in range(i0, len(d) - 1):
        sl = d.iloc[max(0, i - 260): i + 1]
        w = wk[wix <= idx[i]]
        if len(w) < 60: continue
        try: S = TE.setup(sl, TE.trend(w), 2.0, 'günlük')
        except Exception: continue
        for s in S:
            if s['side'] != 'LONG' or s.get('t2') is None or s['type'] in cikar: continue
            t2 = max(s['t1'], s['t2']); e = s['entry']; st = s['stop']
            if t2 / e - 1 < 0.10 or e <= st: continue
            j0 = i
            if s['pending']:
                hit = [k for k in range(i + 1, min(i + 1 + BEKLE, len(d))) if H[k] >= e]
                if not hit: continue
                j0 = hit[0]
            R = e - st; sonuc = None; cik = min(j0 + SURE, len(d) - 1); t1hit = False
            for k in range(j0 + 1, cik + 1):
                if H[k] >= s['t1']: t1hit = True
                if L[k] <= st: sonuc = (-1.0, k, 'stop'); break
                if H[k] >= t2: sonuc = ((t2 - e) / R, k, 'hedef'); break
            if sonuc is None:
                if cik - j0 < SURE and cik == len(d) - 1: continue          # henüz kapanmamış işlem
                sonuc = ((C[cik] - e) / R, cik, 'sure')
            out.append(dict(hisse=t, tarih=idx[i], giris=idx[j0], cikis=idx[sonuc[1]], R=float(sonuc[0]), nasil=sonuc[2], t1=t1hit, tur=s['type'], rr=s['rr']))
    return out


def sec(T, maske):
    """maske: tarih -> bool. Aynı hissede açık işlem varken yenisi alınmaz."""
    T = T[T.tarih.map(maske).fillna(False).astype(bool)].sort_values(["hisse", "tarih"]); al = []
    for h, g in T.groupby("hisse"):
        son = pd.Timestamp("1900-01-01")
        for r in g.itertuples():
            if r.tarih > son: al.append(r.Index); son = r.cikis
    return T.loc[al]


def ozet(X, ad, bolme):
    def m(x):
        if len(x) == 0: return dict(n=0)
        # portföy düşüşü: işlem başına 1R risk, çıkış tarihine göre kümülatif R eğrisi
        eq = x.sort_values("cikis").R.cumsum().values; dd = float((eq - np.maximum.accumulate(np.r_[0, eq])[1:]).min())
        return dict(n=len(x), R=round(x.R.mean(), 3), kazanan=round(100 * (x.R > 0).mean(), 1), stop=round(100 * (x.nasil == "stop").mean(), 1),
                    hedef=round(100 * (x.nasil == "hedef").mean(), 1), t1=round(100 * x.t1.mean(), 1), topR=round(x.R.sum(), 0), en_kotu_R_dusus=round(dd, 0))
    o = dict(filtre=ad)
    for k, v in m(X).items(): o[k] = v
    for nm, x in (("y1", X[X.tarih < bolme]), ("y2", X[X.tarih >= bolme])):
        for k, v in m(x).items():
            if k in ("n", "R", "kazanan", "en_kotu_R_dusus"): o[f"{nm}_{k}"] = v
    o["yil"] = " ".join(f"{y}:{g.R.mean():+.2f}" for y, g in X.groupby(X.tarih.dt.year))
    return o


def main():
    piy = sys.argv[1]; os.makedirs(SON, exist_ok=True); t0 = time.time()
    import yfinance as yf
    if piy == "bist":
        import pazar
        P = pazar.PAZAR["bist"]; ev = [t for t in P["evren"] if t not in (P["endeks"], "XU030.IS", "XBANK.IS")]; cikar = tuple(P.get("cikar", ()))
        bas, bolme = "2011-01-01", pd.Timestamp("2019-01-01")
    else:
        sys.path.insert(0, os.path.join(ENG, "piyasa_yonu", "hisse")); from evren import TICKERS; from wl_list import WL
        ETF = {"DRAM", "NASA", "ARKK", "ARKG", "GLD", "CBRS", "TSAT"}
        ev = [t for t in dict.fromkeys(list(TICKERS) + list(WL)) if t not in ETF]; cikar = (); bas, bolme = "2003-01-01", pd.Timestamp("2014-01-01")
    fn = os.path.join(veri.VERI, f"swing_{piy}.pkl")
    if os.path.exists(fn): HS = pd.read_pickle(fn)
    else: HS = veri._yf(ev, "2008-01-01" if piy == "bist" else "2000-01-01"); pd.to_pickle(HS, fn)
    print(f"  {piy}: {len(HS)} hisse, veri {time.time()-t0:.0f} sn")
    afn = os.path.join(SON, f"swing_{piy}_adaylar.pkl")
    if os.path.exists(afn): T = pd.read_pickle(afn)
    else:
        with Pool(4) as p: R = p.map(adaylar, [(t, d, bas, cikar) for t, d in HS.items()], chunksize=1)
        T = pd.DataFrame([x for r in R for x in r]); T.to_pickle(afn)
    print(f"  aday işlem: {len(T)}, {time.time()-t0:.0f} sn")
    # filtreler
    F = {}
    if piy == "bist":
        import yon2
        D = yf.download(yon2.SEMBOL["bist"], start="2005-01-01", auto_adjust=True, group_by="ticker", progress=False)
        D = {t: D[t]["Close"].dropna() for t in yon2.SEMBOL["bist"]}
        x, S, AD, ek = yon2.sinyaller("bist", D); Pn, _ = yon2.agirlikli(x, S); roz = Pn.map(lambda v: yon2.rozet(v) if v == v else None)
        trend = (x > x.rolling(200).mean())
        F["hepsi"] = lambda d: True
        F["trend (endeks > SMA200)"] = lambda d, s=trend: bool(s.asof(d))
        F["yon2 olumlu (AL/ZAYIF AL)"] = lambda d, s=roz: s.asof(d) in ("AL", "ZAYIF AL")
        F["yon2 SAT değil"] = lambda d, s=roz: s.asof(d) not in ("SAT", None)
        F["trend VE yon2 olumlu"] = lambda d: F["trend (endeks > SMA200)"](d) and F["yon2 olumlu (AL/ZAYIF AL)"](d)
        F["trend VEYA yon2 olumlu"] = lambda d: F["trend (endeks > SMA200)"](d) or F["yon2 olumlu (AL/ZAYIF AL)"](d)
        F["MOTORUN BUGÜNKÜ KURALI: trend VE yon2≠SAT"] = lambda d: F["trend (endeks > SMA200)"](d) and F["yon2 SAT değil"](d)
        ilk = roz.first_valid_index(); T = T[T.tarih >= ilk]
        print("  yon2 rozet geçmişi başlangıcı:", ilk.date(), "| rozet dağılımı:", roz.value_counts().to_dict())
    else:
        import buyume_trend as BT, makro as MK
        spy = yf.download("SPY", start="1995-01-01", auto_adjust=True, progress=False)["Close"].iloc[:, 0]
        trend = spy > spy.rolling(200).mean()
        G = yf.download("^GSPC", start="1995-01-01", auto_adjust=True, progress=False)["Close"].iloc[:, 0]
        u, _ = BT.unrate(); tepe, dip, *_ = BT.sinyaller(G, u)
        F["hepsi"] = lambda d: True
        F["trend (SPY > SMA200)"] = lambda d, s=trend: bool(s.asof(d))
        F["büyüme-trend 'içeride'"] = lambda d, s=tepe: not bool(s.asof(d))
        F["trend VE büyüme-trend"] = lambda d: F["trend (SPY > SMA200)"](d) and F["büyüme-trend 'içeride'"](d)
        F["trend VEYA büyüme-trend"] = lambda d: F["trend (SPY > SMA200)"](d) or F["büyüme-trend 'içeride'"](d)
    tarihler = sorted(T.tarih.unique()); satir = []
    for ad, f in F.items():
        mk = {d: f(d) for d in tarihler}; X = sec(T, mk); o = ozet(X, ad, bolme); o["gun_payi"] = round(100 * np.mean(list(mk.values())), 1); satir.append(o)
        X.to_csv(os.path.join(SON, f"swing_{piy}_{ad.split(' ')[0]}_islemler.csv.gz"), index=False) if ad == "hepsi" else None
    Y = pd.DataFrame(satir); Y.to_csv(os.path.join(SON, f"swing_{piy}_ozet.csv"), index=False)
    pd.set_option("display.width", 300); pd.set_option("display.max_colwidth", 200)
    print(Y.drop(columns=["yil"]).to_string()); print(Y[["filtre", "yil"]].to_string())


if __name__ == "__main__":
    main()
