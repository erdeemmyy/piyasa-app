"""Büyüme-trend piyasa tepe/dip uyarısı (ABD, S&P 500). Kaynak: algoritma kolu, docs/notlar/algoritma.md tur 4.
Kural (parametre ayarı yok):
  TEPE / ÇIK : S&P 500 kapanışı 200 günlük ortalamanın altında  VE  işsizlik oranı son 12 ayın en düşüğünden en az 0,5 puan yukarıda
               (Sahm tipi resesyon eşiği; 15 Ara 2026'dan önce "12 aylık ortalamanın üstünde" idi, küçük kıpırdamalarda dipte sattırıyordu)
  DİP / GİR  : kapanış 200 günlük ortalamanın üstüne döner      YA DA işsizlik koşulu ortadan kalkar
İşsizlik (FRED UNRATE) yayın gecikmesi için 45 gün kaydırılır. Pozisyon dt_poz.politika (PAR['piyasa']) ile kademelenir.
Sınama (S&P 500, 2001-2026): %8,5 yıllık, en büyük düşüş -%34, Sharpe 0,60 (al-tut %6,6 / -%57 / 0,43). Alt dönemler al-tuta göre:
1963-89 %6,7/%6,6 · 1990-2000 %11,3/%12,7 · 2001-13 %6,5/%2,6 · 2014-26 %10,7/%10,8 · son 3 yıl %14,6/%14,1 (bkz. algoritma/bt2*.py).
Çıktı: engine/buyume_trend.json (durum, son sinyaller, sınama, canlı izleme). Yatırım tavsiyesi değildir.

  python engine/buyume_trend.py"""
import os, json, datetime as dt
import numpy as np, pandas as pd

BURA = os.path.dirname(os.path.abspath(__file__))
CIKTI = os.path.join(BURA, "buyume_trend.json")
FRED_ONBELLEK = os.path.join(BURA, "piyasa_yonu", "data", "fred.csv")
SMA_N, ISS_M, GECIKME, SAHM = 200, 252, 45, 0.5
SINAMA = dict(donem="2001-2026, S&P 500", kural=dict(getiri=8.5, dusus=-34, sharpe=0.60),
              onceki_kural=dict(getiri=8.3, dusus=-34, sharpe=0.61), altut=dict(getiri=6.6, dusus=-57, sharpe=0.43),
              yari1=dict(donem="2001-2013", kural=6.5, onceki=7.3), yari2=dict(donem="2014-2026", kural=10.7, onceki=9.2),
              son3=dict(kural=14.6, altut=14.1, onceki=9.8), d1990_2000=dict(kural=11.3, altut=12.7),
              notu="Yalnız gerçek resesyon işaretinde (işsizlik 12 ay dibinden 0,5 puan yukarıda) ve fiyat 200 günlük ortalamanın altındayken çıkar. 2014-2026'da al-tutla neredeyse eşit, son 3 yılda önde; 2008'de düşüşün çoğundan kaçar. 1990-2000'de ve ani çöküşlerde (2020) gecikmeli. Nasdaq, Dow, Russell 2000'de de sınandı.")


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


def sinyaller(c, u):
    u = u.copy(); u.index = u.index + pd.Timedelta(days=GECIKME)
    u = u.reindex(u.index.union(c.index)).ffill().reindex(c.index)
    sma = c.rolling(SMA_N, min_periods=SMA_N).mean(); um = u.rolling(ISS_M, min_periods=ISS_M // 2).mean()
    alt = c < sma; kotu = (u - u.rolling(ISS_M, min_periods=ISS_M // 2).min()) >= SAHM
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
        gecisler=[dict(tarih=str(t.date()), durum=v) for t, v in deg.iloc[-8:].items()],
        sinama=SINAMA, olusturma=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"))


if __name__ == "__main__":
    import sys
    sys.path.insert(0, BURA)
    o = hesapla()
    json.dump(o, open(CIKTI, "w"), ensure_ascii=False, indent=1)
    print(json.dumps({k: o[k] for k in ("tarih", "durum", "w", "sma_uzaklik", "issizlik", "issizlik_ort12a", "kaynak_issizlik")}, ensure_ascii=False))
