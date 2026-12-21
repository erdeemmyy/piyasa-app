"""Hisse değerleme verisi (nokta-zamanlı): SEC EDGAR XBRL companyfacts çeyreklik hisse başı kâr (seyreltilmiş, yoksa temel),
HER ÇEYREĞİN İLK AÇIKLANDIĞI (filed) tarihle; Yahoo kapanış (yalnız bölünmeye göre düzeltilmiş) ve bölünmeler.

  python algoritma/deger/deger_hisse_veri.py

Evren: Motor ABD canlı kurulum havuzundaki hisseler (canli_havuz.csv.gz, kol/motor-abd) = BUGÜNKÜ evren → hayatta kalma yanlılığı.
Çıktılar: girdi/temel.csv.gz (gelir, seyreltilmiş ağırlıklı pay, raporlanan yıllık HBK, net kâr; ilk açıklanan; sure=365 = türetilmiş 4. çeyrek), girdi/hbk.csv.gz (t, bitis, acik_tarih, hbk, sure), girdi/bolunme.csv (t, tarih, oran); /tmp/deger/kapanis.pkl (depoya girmez).
Çeyrek: süresi 80-100 gün olan kayıt doğrudan; 4. çeyrek = yıllık (350-380 gün) − aynı mali yılın 3 çeyreği, açıklanma = yıllığın tarihi.
Sonradan düzeltilen (restated) değerler KULLANILMAZ: her dönem için ilk açıklanan değer."""
import os, sys, time, json, gzip, io, concurrent.futures as cf, urllib.request
import numpy as np, pandas as pd
BURA = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(os.path.dirname(BURA))
UA = {"User-Agent": "piyasa-app-arastirma/1.0 research-bot", "Accept-Encoding": "gzip"}
KAV = ["EarningsPerShareDiluted", "EarningsPerShareBasicAndDiluted", "EarningsPerShareBasic"]
TMP = "/tmp/deger"


def cik_tablosu():
    C = {}
    for l in open(os.path.join(ENG, "cik_map.txt")):
        p = l.split()
        if len(p) >= 2: C[p[0]] = int(p[1])
    try:
        for v in json.load(open(os.path.join(ENG, "cik_all.json"))).values(): C.setdefault(v["ticker"].upper().replace(".", "-"), int(v["cik_str"]))
    except Exception: pass
    return C


def getir(cik):
    url = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json"
    for i in range(4):
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60); b = r.read()
            if r.headers.get("Content-Encoding") == "gzip": b = gzip.decompress(b)
            return json.loads(b)
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            time.sleep(2 + 3 * i)
        except Exception: time.sleep(2 + 3 * i)
    return None


GELIR = ["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet", "RevenueFromContractWithCustomerIncludingAssessedTax", "SalesRevenueGoodsNet"]
NETKAR = ["NetIncomeLoss", "NetIncomeLossAvailableToCommonStockholdersDiluted", "ProfitLoss"]   # denetim #20: 4. çeyrek toplanabilir (hisse başı değil)
PAY = ["WeightedAverageNumberOfDilutedSharesOutstanding", "WeightedAverageNumberOfShareOutstandingBasicAndDiluted", "WeightedAverageNumberOfSharesOutstandingBasic"]


def ceyrekler(j, KAV=KAV, birim="USD/shares", toplanir=True, yillik=False):
    """Çeyreklik değerler, ilk açıklanan. toplanir=False (pay sayısı): 4. çeyrek = yıllık ortalama (çıkarma yok).
    sure=365 satırları TÜRETİLMİŞ 4. çeyrektir (yıllık − 3 çeyrek). yillik=True: yalnız raporlanan yıllık değerler (türetme yok)."""
    g = (j or {}).get("facts", {}).get("us-gaap", {}); rows = []
    for k in KAV:
        if k not in g or birim not in g[k]["units"]: continue
        for f in g[k]["units"][birim]:
            if not f.get("form", "").startswith(("10-Q", "10-K")) or "start" not in f: continue
            d = (pd.Timestamp(f["end"]) - pd.Timestamp(f["start"])).days
            rows.append(dict(kav=KAV.index(k), bas=f["start"], bitis=f["end"], acik=f["filed"], deger=f["val"], sure=d))
    if not rows: return pd.DataFrame()
    R = pd.DataFrame(rows)
    son = R.groupby("kav").bitis.max(); R = R[R.kav == (son[son == son.max()].index.min())]   # en güncel kaydı olan kavram (şirketler kavram değiştirir), eşitse öncelikli
    R = R.sort_values("acik").drop_duplicates(["bas", "bitis"], keep="first")   # ilk açıklanan değer
    Q = R[(R.sure >= 80) & (R.sure <= 100)].drop_duplicates("bitis", keep="first")[["bitis", "acik", "deger"]].assign(sure=90)
    Y = R[(R.sure >= 350) & (R.sure <= 380)]
    if yillik: return Y.drop_duplicates("bitis", keep="first")[["bitis", "acik", "deger"]].assign(sure=365).sort_values("bitis")
    ek = []
    for _, y in Y.iterrows():
        b, e = pd.Timestamp(y.bas), pd.Timestamp(y.bitis)
        if (Q.bitis == y.bitis).any(): continue
        q = Q[(pd.to_datetime(Q.bitis) > b) & (pd.to_datetime(Q.bitis) < e - pd.Timedelta(days=30))]
        if len(q) == 3: ek.append(dict(bitis=y.bitis, acik=max(y.acik, q.acik.max()), deger=(y.deger - q.deger.sum()) if toplanir else y.deger, sure=365))
    return pd.concat([Q, pd.DataFrame(ek)], ignore_index=True).sort_values("bitis")


def main():
    os.makedirs(TMP, exist_ok=True)
    hv = pd.read_csv(os.path.join(TMP, "ma", "canli_havuz.csv.gz"), usecols=["t"]); T = sorted(hv.t.unique())
    C = cik_tablosu(); eksik = [t for t in T if t not in C]
    print(f"havuz hissesi {len(T)}, CIK yok {len(eksik)}: {eksik[:20]}")
    out = []; bos = []; tem = []
    def is_(t):
        time.sleep(0.15); j = getir(C[t])
        return (t, ceyrekler(j), ceyrekler(j, GELIR, "USD"), ceyrekler(j, PAY, "shares", toplanir=False),
                ceyrekler(j, yillik=True), ceyrekler(j, NETKAR, "USD"))
    with cf.ThreadPoolExecutor(6) as ex:
        for t, q, gl, py, hy, nk in ex.map(is_, [t for t in T if t in C]):
            if len(q): out.append(q.assign(t=t))
            else: bos.append(t)
            for ad, x in (("gelir", gl), ("pay", py), ("hbk_yillik", hy), ("net_kar", nk)):
                if len(x): tem.append(x.assign(t=t, kalem=ad))
    TM = pd.concat(tem); TM[["t", "kalem", "bitis", "acik", "deger", "sure"]].to_csv(os.path.join(BURA, "girdi", "temel.csv.gz"), index=False)
    print(f"gelir {TM[TM.kalem=='gelir'].t.nunique()} hisse, pay {TM[TM.kalem=='pay'].t.nunique()} hisse")
    H = pd.concat(out); H.columns = ["bitis", "acik_tarih", "hbk", "sure", "t"]
    H[["t", "bitis", "acik_tarih", "hbk", "sure"]].to_csv(os.path.join(BURA, "girdi", "hbk.csv.gz"), index=False)
    print(f"HBK: {H.t.nunique()} hisse, {len(H)} çeyrek; XBRL kârı yok {len(bos)}: {bos[:30]}")
    import yfinance as yf
    K = {}; B = []
    for i in range(0, len(T), 50):
        ch = T[i:i + 50]
        for _ in range(3):
            try:
                x = yf.download(ch, start="2008-01-01", auto_adjust=False, actions=True, progress=False, threads=True, group_by="ticker"); break
            except Exception: time.sleep(5)
        for t in ch:
            try:
                d = x[t].dropna(subset=["Close"])
                if len(d) > 250:
                    K[t] = d.Close.astype(float)
                    s = d["Stock Splits"]; s = s[s > 0]
                    B += [dict(t=t, tarih=str(k.date()), oran=float(v)) for k, v in s.items()]
            except Exception: pass
    pd.to_pickle(K, os.path.join(TMP, "kapanis.pkl")); pd.DataFrame(B).to_csv(os.path.join(BURA, "girdi", "bolunme.csv"), index=False)
    print(f"kapanış {len(K)} hisse, bölünme {len(B)}")


if __name__ == "__main__":
    main()
