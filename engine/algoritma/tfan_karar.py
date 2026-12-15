"""Gece 15 Ara 2026 — hipotez (1): tf_an AL/BEKLE/ALMA kararı (puan ±15 eşiği) sonraki getiriyi ayrıştırıyor mu?

  python algoritma/tfan_karar.py abd|bist

Motor dosyası tf_an.py yalnız okunur. Her hisse için günlük mumda her 10 işlem gününde, haftalık mumda her 2 haftada bir
o güne kadarki veriyle tf_an.analiz çalıştırılır (ileriye bakış yok: dilim o güne kadar kesilir).
Sonraki getiri: günlük karar için 20 ve 60 işlem günü, haftalık karar için 13 ve 52 hafta. Endekse göre fazla getiri de raporlanır
(piyasa yükselirken her şey kazanır; asıl soru AL'ın ALMA'dan iyi olup olmadığı).
İki yarı: ABD 2003-2013 / 2014-2026, BIST 2011-2018 / 2019-2026. Eşik ailesi (±5, ±10, ±15, ±20, ±25) şans ölçüsü olarak.
Evren swing_rejim.py ile aynı (ABD evren+WL, BIST pazar evreni); hayatta kalma yanlılığı var, getiriler mutlak değil göreli okunmalı."""
import os, sys, time, warnings
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from multiprocessing import Pool
BURA = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(BURA); sys.path.insert(0, BURA); sys.path.insert(0, ENG)
import veri
SON = os.path.join(BURA, "sonuclar"); AG = {'Open': 'first', 'High': 'max', 'Low': 'min', 'Close': 'last', 'Volume': 'sum'}


def tara(arg):
    t, df, bas = arg
    import tf_an
    out = []
    df = df.dropna(subset=['Close'])
    if len(df) < 300: return out
    C = df.Close.values; idx = df.index
    i0 = max(260, int(np.searchsorted(idx, pd.Timestamp(bas))))
    for i in range(i0, len(df) - 20, 10):
        try: a = tf_an.analiz(df.iloc[max(0, i - 400): i + 1], 'd')
        except Exception: a = None
        if not a: continue
        f20 = C[i + 20] / C[i] - 1; f60 = C[i + 60] / C[i] - 1 if i + 60 < len(df) else np.nan
        out.append(('d', t, idx[i], a['karar']['puan'], f20, f60))
    w = df.resample('W-FRI').agg(AG).dropna(); W = w.Close.values; wi = w.index
    j0 = max(80, int(np.searchsorted(wi, pd.Timestamp(bas))))
    for j in range(j0, len(w) - 13, 2):
        try: a = tf_an.analiz(w.iloc[max(0, j - 300): j + 1], 'w')
        except Exception: a = None
        if not a: continue
        f13 = W[j + 13] / W[j] - 1; f52 = W[j + 52] / W[j] - 1 if j + 52 < len(w) else np.nan
        out.append(('w', t, wi[j], a['karar']['puan'], f13, f52))
    return out


def main():
    piy = sys.argv[1]; t0 = time.time()
    import yfinance as yf
    if piy == "bist":
        import pazar
        P = pazar.PAZAR["bist"]; ev = [t for t in P["evren"] if t not in (P["endeks"], "XU030.IS", "XBANK.IS")]
        bas, bolme, end = "2011-01-01", pd.Timestamp("2019-01-01"), P["endeks"]
    else:
        sys.path.insert(0, os.path.join(ENG, "piyasa_yonu", "hisse")); from evren import TICKERS; from wl_list import WL
        ETF = {"DRAM", "NASA", "ARKK", "ARKG", "GLD", "CBRS", "TSAT"}
        ev = [t for t in dict.fromkeys(list(TICKERS) + list(WL)) if t not in ETF]; bas, bolme, end = "2003-01-01", pd.Timestamp("2014-01-01"), "SPY"
    fn = os.path.join(veri.VERI, f"swing_{piy}.pkl")
    if os.path.exists(fn): HS = pd.read_pickle(fn)
    else: HS = veri._yf(ev, "2008-01-01" if piy == "bist" else "2000-01-01"); pd.to_pickle(HS, fn)
    print(f"  {piy}: {len(HS)} hisse, veri {time.time()-t0:.0f} sn", flush=True)
    rfn = os.path.join(SON, f"tfan_{piy}_kayit.csv.gz")
    if os.path.exists(rfn): T = pd.read_csv(rfn, parse_dates=['tarih'])
    else:
        with Pool(4) as p: R = p.map(tara, [(t, d, bas) for t, d in HS.items()], chunksize=1)
        T = pd.DataFrame([x for r in R for x in r], columns=['tf', 'hisse', 'tarih', 'puan', 'k', 'u']); T.to_csv(rfn, index=False)
    print(f"  kayıt {len(T)}, {time.time()-t0:.0f} sn", flush=True)
    x = yf.download(end, start="1999-01-01", auto_adjust=True, progress=False)["Close"].squeeze().dropna()
    xw = x.resample('W-FRI').last().dropna()
    def ileri(s, n): return (s.shift(-n) / s - 1)
    E = {('d', 'k'): ileri(x, 20), ('d', 'u'): ileri(x, 60), ('w', 'k'): ileri(xw, 13), ('w', 'u'): ileri(xw, 52)}
    for tf in ('d', 'w'):
        m = T.tf == tf
        for h in ('k', 'u'):
            e = E[(tf, h)]; T.loc[m, 'x' + h] = T.loc[m, h].values - e.reindex(T.loc[m, 'tarih'], method='ffill').values
    satir = []
    ad = {'d': ('günlük', '20g', '60g'), 'w': ('haftalık', '13h', '52h')}
    for tf in ('d', 'w'):
        for esik in (5, 10, 15, 20, 25):
            for donem, mm in (('tümü', T.tarih >= bas), ('1. yarı', T.tarih < bolme), ('2. yarı', T.tarih >= bolme)):
                S = T[(T.tf == tf) & mm]
                for k, f in (('AL', S.puan >= esik), ('BEKLE', (S.puan > -esik) & (S.puan < esik)), ('ALMA', S.puan <= -esik)):
                    Z = S[f]
                    satir.append(dict(tf=ad[tf][0], esik=esik, donem=donem, karar=k, n=len(Z), pay=round(100 * len(Z) / max(1, len(S)), 1),
                                      kisa=round(100 * Z.k.mean(), 2), kisa_fazla=round(100 * Z.xk.mean(), 2), kisa_isabet=round(100 * (Z.k > 0).mean(), 1),
                                      uzun=round(100 * Z.u.mean(), 2), uzun_fazla=round(100 * Z.xu.mean(), 2)))
    O = pd.DataFrame(satir); O.to_csv(os.path.join(SON, f"tfan_{piy}_ozet.csv"), index=False)
    # puan ile sonraki fazla getiri arasında sıra korelasyonu (yıl yıl), puan dilimleri
    for tf in ('d', 'w'):
        S = T[T.tf == tf].copy(); S['yil'] = S.tarih.dt.year
        ic = S.groupby('yil').apply(lambda z: z.puan.rank().corr(z.xk.rank()))
        print(f"\n== {piy} {ad[tf][0]}: yıllık sıra korelasyonu (puan vs {ad[tf][1]} fazla) ort {ic.mean():.3f}, pozitif yıl {int((ic>0).sum())}/{len(ic)}")
        print('  ', ' '.join(f"{y}:{v:+.2f}" for y, v in ic.items()))
        S['dilim'] = pd.cut(S.puan, [-99, -25, -15, -5, 5, 15, 25, 99])
        print(S.groupby('dilim').agg(n=('k', 'size'), kisa_fazla=('xk', lambda v: round(100 * v.mean(), 2)), uzun_fazla=('xu', lambda v: round(100 * v.mean(), 2))).to_string())
    pd.set_option("display.width", 250); pd.set_option("display.max_rows", 200)
    print(O[O.esik == 15].to_string(index=False))
    # aile: AL - ALMA farkı tüm eşiklerde
    F = O.pivot_table(index=['tf', 'esik', 'donem'], columns='karar', values='kisa_fazla'); F['AL-ALMA'] = F.AL - F.ALMA
    print(F.round(2).to_string())
    print(f"  bitti {time.time()-t0:.0f} sn")


if __name__ == "__main__":
    main()
