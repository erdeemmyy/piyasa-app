"""Büyüme-trend piyasa tepe/dip uyarısı (ABD, S&P 500). Kaynak: algoritma kolu, docs/notlar/algoritma.md tur 4.
Kural (parametre ayarı yok):
  TEPE / ÇIK : S&P 500 kapanışı 200 günlük ortalamanın altında  VE  işsizlik oranı 12 aylık ortalamasının üstünde
  DİP / GİR  : kapanış 200 günlük ortalamanın üstüne döner      YA DA işsizlik ortalamanın altına iner
İşsizlik (FRED UNRATE) yayın gecikmesi için 45 gün kaydırılır. Pozisyon dt_poz.politika (PAR['piyasa']) ile kademelenir.
Sınama (2001-2026, görülmemiş yıllar): %8,3 yıllık, en büyük düşüş -%34, Sharpe 0,61 (motorun önceki kuralı %7,6 / -%49 / 0,50).
Çıktı: engine/buyume_trend.json (durum, son sinyaller, sınama, canlı izleme). Yatırım tavsiyesi değildir.

  python engine/buyume_trend.py"""
import os, json, datetime as dt
import numpy as np, pandas as pd

BURA = os.path.dirname(os.path.abspath(__file__))
CIKTI = os.path.join(BURA, "buyume_trend.json")
FRED_ONBELLEK = os.path.join(BURA, "piyasa_yonu", "data", "fred.csv")
SMA_N, ISS_M, GECIKME = 200, 252, 45
# SURUM 1 = etkin kural (işsizlik 12 aylık ortalamanın üstünde). SURUM 2 = Sahm tipi (işsizlik 12 ay dibinden >= 0,5 puan yukarıda):
# sınandı (algoritma/bt2*.py), erdem kararı bekliyor (15 Ara 2026: "1990'a kadar sınansın, sonra"). Onay gelmeden 2'ye çevirmeyin.
SURUM, SAHM = 1, 0.5
SINAMA = dict(donem="2001-2026, S&P 500, görülmemiş yıllar", kural=dict(getiri=8.3, dusus=-34, sharpe=0.61),
              onceki_kural=dict(getiri=7.6, dusus=-49, sharpe=0.50), altut=dict(getiri=6.7, dusus=-57, sharpe=0.43),
              yari1=dict(donem="2001-2013", kural=7.3, onceki=4.7), yari2=dict(donem="2014-2026", kural=9.3, onceki=10.3),
              notu="Düşüşü belirgin azaltır; 2014-2026'da getiri önceki kuraldan ~1 puan düşük; ani çöküşlerde (2020) gecikmeli. Nasdaq, Dow, Russell 2000 ve 1950-2000'de de doğrulandı.")


def unrate():
    try:
        import requests
        r = requests.get("https://fred.stlouisfed.org/graph/fredgraph.csv?id=UNRATE", timeout=30); r.raise_for_status()
        from io import StringIO
        s = pd.read_csv(StringIO(r.text), index_col=0, parse_dates=True).iloc[:, 0]
        s = pd.to_numeric(s, errors="coerce").dropna()
        if len(s) > 500: return s, "FRED"
    except Exception:
        pass
    f = pd.read_csv(FRED_ONBELLEK, index_col=0, parse_dates=True)
    return f.UNRATE.dropna(), "önbellek"


def spx():
    import yfinance as yf
    d = yf.download("^GSPC", start="1999-01-01", progress=False, auto_adjust=True)
    c = d["Close"]; c = c.iloc[:, 0] if isinstance(c, pd.DataFrame) else c
    return c.dropna()


def sinyaller(c, u, surum=None):
    surum = surum or SURUM
    u = u.copy(); u.index = u.index + pd.Timedelta(days=GECIKME)
    u = u.reindex(u.index.union(c.index)).ffill().reindex(c.index)
    sma = c.rolling(SMA_N, min_periods=SMA_N).mean(); um = u.rolling(ISS_M, min_periods=ISS_M // 2).mean()
    alt = c < sma; kotu = (u > um) if surum == 1 else ((u - u.rolling(ISS_M, min_periods=ISS_M // 2).min()) >= SAHM)
    tepe = (alt & kotu).fillna(False); dip = ((c > sma) | ~kotu).fillna(False) & ~tepe
    return tepe, dip, sma, u, um


def hesapla(c=None, u=None):
    import dt_poz
    if c is None: c = spx()
    kaynak = "verilen"
    if u is None: u, kaynak = unrate()
    tepe, dip, sma, uu, um = sinyaller(c, u)
    p = dt_poz.PAR["piyasa"]
    w = dt_poz.politika(c.values, tepe.values, dip.values, p["a"], p["b"], p["c"], p["K"])
    durum = pd.Series(np.where(tepe, "cik", "iceride"), index=c.index)
    deg = durum[durum != durum.shift()]
    son = c.index[-1]
    return dict(
        tarih=str(son.date()), kaynak_issizlik=kaynak,
        durum="ÇIK (tepe uyarısı)" if tepe.iloc[-1] else "İÇERİDE KAL",
        tepe=bool(tepe.iloc[-1]), dip=bool(dip.iloc[-1]), w=float(w[-1]),
        kapanis=round(float(c.iloc[-1]), 2), sma200=round(float(sma.iloc[-1]), 2), sma_uzaklik=round(100 * float(c.iloc[-1] / sma.iloc[-1] - 1), 2),
        issizlik=round(float(uu.iloc[-1]), 2), issizlik_ort12a=round(float(um.iloc[-1]), 2),
        son_azalt_tarih=(str(c.index[:-1][w[:-1] < 1][-1].date()) if (w[:-1] < 1).any() else None),   # ekran bayrağı (azalt60) için canlı durumu başlatır
        gecisler=[dict(tarih=str(t.date()), durum=v) for t, v in deg.iloc[-8:].items()],
        sinama=SINAMA, olusturma=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"))


if __name__ == "__main__":
    import sys
    sys.path.insert(0, BURA)
    o = hesapla()
    json.dump(o, open(CIKTI, "w"), ensure_ascii=False, indent=1)
    print(json.dumps({k: o[k] for k in ("tarih", "durum", "w", "sma_uzaklik", "issizlik", "issizlik_ort12a", "kaynak_issizlik")}, ensure_ascii=False))
