"""Gece 20 Ara 2026 — hipotez: wl_analyze sınıfları (SWING LONG/SHORT, ALIM BÖLGESİNDE, TEKNİK OLUMLU, İZLE, ZAYIF / BEKLE)
ve teknik puan (tscore) sonraki getiriyi ayırıyor mu?

  python algoritma/wl_sinif.py bist|abd            (tam çalışma)
  python algoritma/wl_sinif.py bist|abd --ozet [--eski]   (kayıttan yalnız özet; --eski: denetim #12 öncesi bölme)

Yöntem: motorun kendi wl_analyze.analyze() fonksiyonu değiştirilmeden, her tarihte yalnız o güne kadarki son 320 günlük OHLCV ile çağrılır
(ileriye bakış yok). Takvim: endeks işlem günlerinde 20 günde bir. Ölçü: 20 ve 60 işlem günü sonraki getiri, endekse göre fazla (puan).
Her tarihte sınıf ortalaması − o tarihteki tüm evren ortalaması; tarih başına ortalama alınıp tarihler arası t (20g adım, 20g ufuk: örtüşme yok).
Yarılar: BIST 2011-2018 / 2019-2026, ABD 2003-2013 / 2014-2026. Seçim şansı: 1. yarıda en iyi görünen sınıf 2. yarıda ne yaptı + aile ortalaması.
Uyarı: evren bugünün listesi (hayatta kalma yanlılığı). Motor dosyası değiştirilmez."""
import os, sys, time, warnings
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from multiprocessing import Pool
BURA = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(BURA); sys.path.insert(0, BURA); sys.path.insert(0, ENG)
import veri
from rs_puan import evren
SON = os.path.join(BURA, "sonuclar")
PENCERE, ADIM = 320, 20
_G = {}


def _hisse(t):
    from wl_analyze import analyze
    d = _G["HS"][t]; x3 = _G["x3"]; out = []
    d = d[d.Close > 0]
    for tar in _G["tarihler"]:
        w = d.loc[:tar]
        if len(w) < 270 or w.index[-1] < tar - pd.Timedelta(days=7): continue
        w = w.iloc[-PENCERE:]
        try:
            a = analyze(t, w, qqq3=float(x3.get(tar, 0.0)))
        except Exception:
            continue
        out.append((tar, t, a["cls"], a["tscore"]))
    return out


def ozet(D, bolme, eski=False):
    """Denetim #12 (21 Ara): 1. yarıya yalnız 20 günlük sonucu sınırdan önce biten kayıtlar girer (bit20 < bölme; endeksin gerçek
    20. seansı, ufuk_ekle.py); 60 günlük sonucu sınırı aşanların g60'ı 1. yarıda boş. Sınırı aşan kayıtlar hiçbir yarıya girmez.
    eski=True: eski bölme (yalnız sinyal tarihine göre)."""
    sat = []
    D = D.copy()
    D["g20"] = D.f20 - D.groupby("tarih").f20.transform("mean")
    D["g60"] = D.f60 - D.groupby("tarih").f60.transform("mean")
    if eski: D["yari"] = np.where(D.tarih < bolme, "1. yarı", "2. yarı")
    else:
        D["yari"] = np.where(D.bit20 < bolme, "1. yarı", np.where(D.tarih >= bolme, "2. yarı", "sınırda"))
    Z1 = D[D.yari == "1. yarı"].copy()
    if not eski: Z1.loc[~(Z1.bit60.fillna(pd.Timestamp.max) < bolme), "g60"] = np.nan    # yalnız 1. yarının kopyası; 'tümü' ve 2. yarı etkilenmez
    for donem, Z in (("tümü", D), ("1. yarı", Z1), ("2. yarı", D[D.yari == "2. yarı"])):
        for s, Y in Z.groupby("cls"):
            p = Y.groupby("tarih").g20.mean()
            se = p.std() / np.sqrt(len(p)) if len(p) > 2 else np.nan
            yil = Y.groupby(Y.tarih.dt.year).g20.mean()
            sat.append(dict(sinif=s, donem=donem, n=len(Y), pay=round(len(Y) / len(Z), 3), g20=round(100 * p.mean(), 2),
                            t20=round(p.mean() / se, 2) if se and se > 0 else np.nan, g60=round(100 * Y.groupby("tarih").g60.mean().mean(), 2),
                            arti_yil=f"{int((yil > 0).sum())}/{len(yil)}"))
        ic = Z.groupby("tarih").apply(lambda z: z.tscore.rank().corr(z.f20.rank()) if len(z) > 20 else np.nan)
        q = Z.groupby("tarih").tscore.rank(pct=True)
        u = (Z[q > 0.665].groupby("tarih").f20.mean() - Z[q <= 0.177].groupby("tarih").f20.mean()).dropna()
        sat.append(dict(sinif="tscore üst%33−alt%18", donem=donem, n=len(Z), g20=round(100 * u.mean(), 2),
                        t20=round(u.mean() / (u.std() / np.sqrt(len(u))), 2), ic20=round(ic.mean(), 3)))
    return pd.DataFrame(sat)


def yalniz_ozet(piy, eski):
    """Kayıtlardan özet (analiz yeniden çalıştırılmaz): python algoritma/wl_sinif.py bist|abd --ozet [--eski]"""
    _, _, bolme, _, _ = evren(piy)
    D = pd.read_csv(os.path.join(SON, f"wl_sinif_{piy}_kayit.csv.gz"), parse_dates=["tarih", "bit20", "bit60"])
    O = ozet(D, bolme, eski=eski); O.to_csv(os.path.join(SON, f"wl_sinif_{piy}_ozet{'_eski' if eski else ''}.csv"), index=False)
    print(f"{piy}: sınırda (hiçbir yarıya girmeyen) kayıt {int(((D.tarih < bolme) & ~(D.bit20 < bolme)).sum()) if not eski else 0}")
    return O


def main():
    piy = sys.argv[1] if len(sys.argv) > 1 else "bist"; t0 = time.time()
    if "--ozet" in sys.argv: yalniz_ozet(piy, "--eski" in sys.argv); return
    ev, bas, bolme, end, ilk = evren(piy)
    os.makedirs(veri.VERI, exist_ok=True)
    fn = os.path.join(veri.VERI, f"swing_{piy}.pkl")
    if os.path.exists(fn): HS = pd.read_pickle(fn)
    else: HS = veri._yf(ev, ilk); pd.to_pickle(HS, fn)
    import yfinance as yf
    x = yf.download(end, start=ilk, auto_adjust=True, progress=False)["Close"].squeeze().dropna()
    HS = {t: d for t, d in HS.items() if d is not None and len(d) > 300}
    idx = x.index[x.index >= bas]; tarihler = list(idx[: len(idx) - 60: ADIM])
    _G.update(HS=HS, tarihler=tarihler, x3=(x / x.shift(63) - 1))
    print(f"  {piy}: {len(HS)} hisse, {len(tarihler)} tarih, veri {time.time()-t0:.0f} sn", flush=True)
    with Pool(4) as p: R = p.map(_hisse, list(HS), chunksize=2)
    D = pd.DataFrame([r for rr in R for r in rr], columns=["tarih", "t", "cls", "tscore"])
    # sonraki getiri, endekse göre fazla
    xe = {h: x.shift(-h) / x - 1 for h in (20, 60)}
    f20, f60 = [], []
    for t, Y in D.groupby("t"):
        c = HS[t].Close.reindex(x.index).ffill()
        for h, L in ((20, f20), (60, f60)):
            f = (c.shift(-h) / c - 1 - xe[h]).reindex(Y.tarih)
            L.append(pd.Series(f.values, index=Y.index))
    D["f20"] = pd.concat(f20); D["f60"] = pd.concat(f60)
    D = D.dropna(subset=["f20"]); D["f20"] = D.f20.clip(-1, 3); D["f60"] = D.f60.clip(-1, 5)
    pos = x.index.get_indexer(D.tarih)
    for h in (20, 60): D[f"bit{h}"] = [x.index[i + h] if i + h < len(x.index) else pd.NaT for i in pos]   # sonucun bittiği gerçek seans
    D.to_csv(os.path.join(SON, f"wl_sinif_{piy}_kayit.csv.gz"), index=False)
    O = ozet(D, bolme)
    b1 = O[(O.donem == "1. yarı") & O.sinif.str.isupper()].sort_values("g20", ascending=False)
    O.to_csv(os.path.join(SON, f"wl_sinif_{piy}_ozet.csv"), index=False)
    pd.set_option("display.width", 250); pd.set_option("display.max_rows", 200)
    print(O.to_string(index=False))
    print(f"\n  1. yarıda en iyi sınıf: {b1.sinif.iloc[0]} → 2. yarı: {O[(O.sinif == b1.sinif.iloc[0]) & (O.donem == '2. yarı')].g20.values}")
    print(f"  bitti {time.time()-t0:.0f} sn")


if __name__ == "__main__":
    main()
