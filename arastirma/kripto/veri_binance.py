"""Binance spot 1 saatlik mumlar (resmi toplu veri, data.binance.vision S3 kovası).
Yahoo'nun gün içi kripto hacmi bozuk (saatlik mumların ~%50'si sıfır hacim), bu
yüzden hacim analizi için borsa verisi kullanılır. 4s ve 1g saatlikten (UTC) üretilir.
Evren: bugünün büyük coinleri + sağkalım yanlılığını azaltmak için çöken/geride
kalan eski büyükler (LUNA, FTT, EOS, ...). Kotasyon USDT."""
import io, sys, zipfile, re, concurrent.futures as cf
import pandas as pd, requests

S3 = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
BUYUK = "BTC ETH BNB SOL XRP ADA DOGE TRX AVAX LINK DOT LTC BCH XLM ATOM ETC XMR FIL ALGO NEAR UNI AAVE ICP HBAR VET".split()
ESKI = "LUNA FTT EOS XEM IOTA DASH ZEC WAVES NEO BCHSV QTUM OMG ZIL ICX BAT".split()
COINS = BUYUK + ESKI
COL = ["ot", "Open", "High", "Low", "Close", "Volume", "ct", "QuoteVolume", "n", "tbb", "tbq", "x"]
ses = requests.Session()
# Aynı sembolde iki farklı varlık: eski LUNA (Terra) Mayıs 2022'de çöktü, LUNAUSDT
# 31.05.2022'den itibaren yeni zincirin coini. Yalnız eski LUNA tutulur.
KES = {"LUNA": "2022-05-20"}


def _liste(prefix):
    keys, marker = [], ""
    while True:
        from urllib.parse import urlencode
        r = _al(S3 + "?" + urlencode(dict(delimiter="/", prefix=prefix, marker=marker))).decode()
        k = re.findall(r"<Key>([^<]+\.zip)</Key>", r)
        keys += k
        if "<IsTruncated>true" not in r or not k: return keys
        marker = k[-1]


def _al(url, n=6):
    import time
    for i in range(n):
        try:
            r = ses.get(url, timeout=60); r.raise_for_status(); return r.content
        except Exception:
            if i == n - 1: raise
            time.sleep(2 * (i + 1))


def _oku(key):
    b = _al(f"{S3}/{key}")
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        d = pd.read_csv(z.open(z.namelist()[0]), header=None)
    if not str(d.iloc[0, 0]).isdigit():
        d = d.iloc[1:]
    d = d.iloc[:, :12]; d.columns = COL
    ot = d["ot"].astype("int64")
    unit = "us" if ot.iloc[0] > 1e14 else "ms"
    d.index = pd.to_datetime(ot, unit=unit)
    return d[["Open", "High", "Low", "Close", "Volume", "QuoteVolume"]].astype(float)


ONBELLEK = "/tmp/binance_1h"


def coin(c):
    import os
    os.makedirs(ONBELLEK, exist_ok=True)
    f = f"{ONBELLEK}/{c}.pkl"
    if os.path.exists(f): return c, pd.read_pickle(f)
    s = f"{c}USDT"
    keys = _liste(f"data/spot/monthly/klines/{s}/1h/") + _liste(f"data/spot/daily/klines/{s}/1h/")
    if not keys: return c, None
    with cf.ThreadPoolExecutor(8) as ex:
        parts = list(ex.map(_oku, keys))
    d = pd.concat(parts).sort_index()
    d = d[~d.index.duplicated()]
    d.to_pickle(f)
    return c, d


def ornekle(h, kural):
    kw = dict(origin="epoch") if kural != "1D" else {}
    return h.resample(kural, **kw).agg(dict(Open="first", High="max", Low="min", Close="last",
                                                     Volume="sum", QuoteVolume="sum")).dropna()


def indir(out="data"):
    saat = {}
    with cf.ThreadPoolExecutor(4) as ex:
        for c, d in ex.map(coin, COINS):
            print(c, None if d is None else (len(d), d.index[0].date(), d.index[-1].date()), flush=True)
            if d is not None and c in KES: d = d.loc[:KES[c]]
            if d is not None and len(d) > 24 * 200: saat[c] = d
    pd.to_pickle(saat, f"{out}/saatlik.pkl")
    pd.to_pickle({c: ornekle(h, "4h") for c, h in saat.items()}, f"{out}/dortsaat.pkl")
    pd.to_pickle({c: ornekle(h, "1D") for c, h in saat.items()}, f"{out}/gunluk.pkl")


def yukle(tf, yol=None):
    import os
    yol = yol or os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
    return pd.read_pickle(f"{yol}/{ {'1d': 'gunluk', '4h': 'dortsaat', '1h': 'saatlik'}[tf] }.pkl")




def guncelle(yol=None):
    """Kayıtlı saatlik veriye yalnızca eksik günlük dosyaları ekler (her gün çalıştırılabilir).
    Binance toplu verisi bir gün gecikmeli yayımlanır: son kapanmış gün dünkü gündür."""
    import os
    yol = yol or os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
    saat = yukle("1h", yol)
    for c, d in saat.items():
        if c in KES: continue
        keys = _liste(f"data/spot/daily/klines/{c}USDT/1h/")
        son = d.index[-1].normalize()
        yeni = [k for k in keys if pd.Timestamp(k[-14:-4]) > son]
        if not yeni: continue
        ek = pd.concat([_oku(k) for k in yeni])
        d = pd.concat([d, ek]).sort_index()
        saat[c] = d[~d.index.duplicated()]
        print(c, "+", len(ek), "mum", flush=True)
    pd.to_pickle(saat, f"{yol}/saatlik.pkl")
    pd.to_pickle({c: ornekle(h, "4h") for c, h in saat.items()}, f"{yol}/dortsaat.pkl")
    pd.to_pickle({c: ornekle(h, "1D") for c, h in saat.items()}, f"{yol}/gunluk.pkl")


if __name__ == "__main__":
    # python veri_binance.py            -> tüm geçmişi indir (~25 dk)
    # python veri_binance.py guncelle   -> yalnız eksik günleri ekle
    if len(sys.argv) > 1 and sys.argv[1] == "guncelle":
        guncelle()
    else:
        indir(sys.argv[1] if len(sys.argv) > 1 else "data")
