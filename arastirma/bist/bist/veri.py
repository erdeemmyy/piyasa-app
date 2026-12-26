"""BIST verisi: Yahoo'dan indirme, temizleme, USD'ye cevirme.

- Hisseler: auto_adjust=True (temettu + bedelsiz/bolunme duzeltmeli). Yahoo .IS duzeltmeleri zaman zaman hatali:
  tek gunde |getiri| > %35 olan ve ertesi gunlerde geri donmeyen sicramalar bolunme hatasi sayilir ve onceki gecmis
  olceklenir (temizle()). BIST gunluk fiyat limiti cogu donemde %10-20 oldugundan bu esik gercek hareketi nadiren keser.
- USDTRY Yahoo'da 2005'ten basliyor; USD bazli tum testler 2005+ ile sinirli.
- Uygulamada lisansli veri (Matriks, Foreks, BIST datastore) ile degistirilmeli."""
import os, time
import numpy as np
import pandas as pd

BURA = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.environ.get("BIST_DATA", os.path.join(BURA, "data"))


def _indir(tickers, start="1997-01-01", auto_adjust=True):
    import yfinance as yf
    parca = {}
    for i in range(0, len(tickers), 30):
        ch = tickers[i:i + 30]
        for _ in range(4):
            try:
                df = yf.download(ch, start=start, progress=False, auto_adjust=auto_adjust, threads=True, group_by="ticker")
                if len(df):
                    break
            except Exception:
                pass
            time.sleep(5)
        for t in ch:
            try:
                d = df[t][["Open", "High", "Low", "Close", "Volume"]].dropna(subset=["Close"])
                if len(d) > 250:
                    parca[t] = d
            except Exception:
                pass
    pan = pd.concat(parca, axis=1)
    pan.index = pd.to_datetime(pan.index).tz_localize(None)
    return pan


def temizle(pan, esik=0.35):
    """Bolunme hatasi duzeltmesi. Doner: temiz panel, duzeltme kaydi."""
    out, kayit = {}, []
    for t in pan.columns.get_level_values(0).unique():
        d = pan[t].copy().astype(float)
        d = d[d["Close"] > 0]
        # sifir/eksik acilis-yuksek-dusuk -> kapanis
        for k in ["Open", "High", "Low"]:
            d[k] = d[k].where(d[k] > 0, d["Close"])
        r = d["Close"].pct_change()
        for dt in r.index[(r.abs() > esik)]:
            j = d.index.get_loc(dt)
            sonra = d["Close"].iloc[j:j + 6]
            once = d["Close"].iloc[j - 1]
            # 5 gun icinde geri donduyse gercek/gecici hareket kabul et (veya tek gunluk kotu tik: duzelt)
            if len(sonra) > 1 and abs(sonra.iloc[1:].median() / once - 1) < esik / 2:
                d.iloc[j, :4] = np.nan  # tek gunluk kotu tik
                kayit.append((t, dt, "tik", float(r[dt])))
                continue
            oran = d["Close"].iloc[j] / once
            d.iloc[:j, :4] = d.iloc[:j, :4] * oran
            d.iloc[:j, 4] = d.iloc[:j, 4] / oran
            kayit.append((t, dt, "olcek", float(r[dt])))
        d.iloc[:, :4] = d.iloc[:, :4].ffill()
        out[t] = d
    return pd.concat(out, axis=1), pd.DataFrame(kayit, columns=["hisse", "tarih", "tur", "getiri"])


def kur_temizle(s, esik=0.08):
    """USDTRY'deki kotu tikleri (tek gunluk >%8 sicrayip geri donen) temizler."""
    s = s[s > 0].copy()
    r = s.pct_change()
    for dt in r.index[r.abs() > esik]:
        j = s.index.get_loc(dt)
        if j + 1 < len(s) and abs(s.iloc[j + 1] / s.iloc[j - 1] - 1) < esik / 2:
            s.iloc[j] = np.nan
    return s.ffill()


def indir_hepsi():
    from .evren import SEKTOR, ENDEKSLER, DIS
    os.makedirs(DATA, exist_ok=True)
    ham = os.path.join(DATA, "hisse_ham.pkl")
    if os.path.exists(ham):
        hisse = pd.read_pickle(ham)
    else:
        hisse = _indir([t + ".IS" for t in SEKTOR])
        hisse.to_pickle(ham)
    hisse.columns = pd.MultiIndex.from_tuples([(a.replace(".IS", ""), b) for a, b in hisse.columns])
    temiz, kayit = temizle(hisse)
    temiz.to_pickle(os.path.join(DATA, "hisse_tl.pkl"))
    kayit.to_csv(os.path.join(DATA, "temizlik_kaydi.csv"), index=False)
    end = _indir(ENDEKSLER + DIS, auto_adjust=False)
    end.to_pickle(os.path.join(DATA, "endeks_dis.pkl"))
    return temiz, end, kayit


def yukle(usd=True, bas="2005-01-03"):
    """Doner: px {'Open','High','Low','Close','Volume'} genis tablolar (USD veya TL), endeks/dis kapanislar (DataFrame), usdtry."""
    pan = pd.read_pickle(os.path.join(DATA, "hisse_tl.pkl"))
    end = pd.read_pickle(os.path.join(DATA, "endeks_dis.pkl"))
    ek = end.xs("Close", axis=1, level=1)
    kur = kur_temizle(ek["USDTRY=X"].dropna())
    px = {k: pan.xs(k, axis=1, level=1).sort_index() for k in ["Open", "High", "Low", "Close", "Volume"]}
    idx = px["Close"].index
    if bas:
        idx = idx[idx >= pd.Timestamp(bas)]
    px = {k: v.reindex(idx) for k, v in px.items()}
    k = kur.reindex(idx).ffill()
    if usd:
        for a in ["Open", "High", "Low", "Close"]:
            px[a] = px[a].div(k, axis=0)
        px["Volume"] = px["Volume"]  # adet; TL/USD hacmi Close*Volume ile
    ek = ek.reindex(idx).ffill()
    return px, ek, k
