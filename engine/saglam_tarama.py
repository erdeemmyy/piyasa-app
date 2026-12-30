"""Sağlam oluşum taraması (erdem 30 Ara 2026: "sağlam oluşumlar bulalım", "baktığı aralıklara bakarak haftalık ya da aylığa ekle").
Tanım (sinama_abd/s60_adr_darbant.py'deki 'E tarama tanımı' ile birebir; o sınama bu modülün işlevlerini kullanır):
  güçlü: 126 g getirisi − SPY'ninki evrende üst %20; canlı oynaklık/beta kapısı; fiyat ≥5 $; 20 g işlem tutarı ≥20 M$;
  dar bant: son 5 mumun (en yüksek − en düşük) ≤ 2,5 ATR ve bant üstü ≥ 52 haftalık zirvenin %90'ı;
  E: EMA20 > EMA50 ve EMA20 5 mumda yükseliyor; bantta hacim önceki 20 mumdan az; günlük ADR %3-7.
Günlük mumda bulunan → 2 haftalık listeye (vade 'haftalik'); haftalık ve aylık mumda bulunan → 2 aylık listeye (vade 'aylik').
Aylık mum: wl_daily 2 yıllık olduğundan güçlü adaylar için Yahoo'dan 10 yıllık aylık mum indirilir (indirilemezse aylık atlanır).
AL DEĞİLDİR (Sınama 60'ta al-sat kuralı olarak mevcut kuraldan kötü çıktı, yalnız bilgi); takip, AL listesi ve sanal hesaba karışmaz (app_build yalnız summary['saglam_tarama'] yazar)."""
import pandas as pd

ADR_N, ADR_ALT, ADR_UST = 20, 3.0, 7.0
RS_N, RS_UST = 126, 0.80
BANT_N, BANT_ATR, ZIRVE = 5, 2.5, 0.90
EN_COK = 8          # vade başına en çok kayıt (göreli güce göre)
ETIKET = 'sınandı, mevcut kuraldan zayıf · bilgi'   # Sınama 60 (58162d67): al-sat kuralı olarak mevcuttan kötü


def adr(dd):
    """Günlük ortalama aralık %: 100·(ort(yüksek/düşük) − 1), son 20 mum."""
    return 100 * ((dd.High / dd.Low).rolling(ADR_N).mean() - 1)


def bant_hesap(dd, zirve_n=252):
    """Her mum için o mum dahil son 5 mumun bandı (kapanışta bilinir)."""
    ust = dd.High.rolling(BANT_N).max(); alt = dd.Low.rolling(BANT_N).min()
    z = dd.High.rolling(zirve_n, min_periods=int(zirve_n * 0.8)).max()
    dar = ((ust - alt) <= BANT_ATR * dd.ATR) & (ust >= ZIRVE * z)
    return ust, alt, dar.fillna(False)


def e_bayrak(dd, A):
    """EMA20>EMA50, EMA20 5 mumda yükseliyor, bantta hacim azalıyor, ADR (A: mumlarla hizalı günlük ADR) %3-7."""
    return ((dd.EMA20 > dd.EMA50) & (dd.EMA20 > dd.EMA20.shift(5)) & (dd.Volume.rolling(5).mean() < dd.Volume.shift(5).rolling(20).mean())
            & (A >= ADR_ALT) & (A <= ADR_UST)).fillna(False).to_numpy()


def kapi(dd, spy):
    """Canlı oynaklık/beta kapısı + fiyat/tutar (günlük mum)."""
    x = pd.concat([dd.Close.pct_change(), spy.Close.pct_change()], axis=1).dropna(); x.columns = ['h', 'm']
    bt = (x.h.rolling(252, min_periods=120).cov(x.m) / x.m.rolling(252, min_periods=120).var()).reindex(dd.index)
    atrp = dd.ATR / dd.Close * 100; tut = (dd.Volume * dd.Close).shift(1).rolling(20).mean()
    return ((atrp >= 2) & ((bt >= 1) | (atrp >= 3.5)) & (dd.Close >= 5) & (tut >= 20_000_000)).fillna(False)


def _haftalik(dd):
    return dd.resample('W-FRI').agg({'Open': 'first', 'High': 'max', 'Low': 'min', 'Close': 'last', 'Volume': 'sum'}).dropna()


KIRDI = {'günlük': 'bugün kırdı', 'haftalık': 'bu hafta kırdı', 'aylık': 'bu ay kırdı'}


def aylik_indir(T):
    """Aylık mumlar (10 yıl), Yahoo; hata olursa boş sözlük. Son mum içinde bulunulan ay (kısmi)."""
    out = {}
    try:
        import yfinance as yf
        for i in range(0, len(T), 50):
            part = T[i:i + 50]
            x = yf.download([t.replace('.', '-') for t in part], period='10y', interval='1mo', auto_adjust=True, group_by='ticker', progress=False, threads=True)
            for t in part:
                try:
                    d = x[t.replace('.', '-')][['Open', 'High', 'Low', 'Close', 'Volume']].dropna() if len(part) > 1 else x[['Open', 'High', 'Low', 'Close', 'Volume']].dropna()
                    if len(d) >= 60: out[t] = d
                except Exception: pass
    except Exception as ex:
        print('aylık mum indirilemedi', type(ex).__name__)
    return out


def _durum(bars, A, zirve_n, aralik='günlük'):
    """Son mum: ('kırılmadı', üst, alt, atr) / (KIRDI[aralik], önceki mumun üstü, altı, atr) / None."""
    if len(bars) < 60: return None
    ust, alt, dar = bant_hesap(bars, zirve_n); E = e_bayrak(bars, A)
    if dar.iloc[-1] and E[-1]: return 'kırılmadı', float(ust.iloc[-1]), float(alt.iloc[-1]), float(bars.ATR.iloc[-1])
    if dar.iloc[-2] and E[-2] and bars.Close.iloc[-1] > ust.iloc[-2] >= bars.Close.iloc[-2]:
        return KIRDI[aralik], float(ust.iloc[-2]), float(alt.iloc[-2]), float(bars.ATR.iloc[-2])
    return None


def tara(D, hisseler, CUT, ind, aylik=None):
    """D: sembol → günlük OHLCV (SPY dahil); hisseler: taranacak semboller; CUT: bu tarihten önceki mumlar; ind: trade_engine.ind.
    aylik: sembol → aylık OHLCV; None ise güçlü adaylar için aylik_indir ile indirilir ({} verilirse aylık mum atlanır).
    Döner: dict(gun, etiket, haftalik=[...], aylik=[...]). Hata olursa o hisse atlanır."""
    if 'SPY' not in D: return dict(gun=None, etiket=ETIKET, haftalik=[], aylik=[], hata='SPY verisi yok')
    spy = ind(D['SPY'][D['SPY'].index < CUT].copy()); son = spy.index[-1]
    rs = {}
    for t in hisseler:
        d = D.get(t)
        if d is None: continue
        d = d[d.index < CUT]
        if len(d) > RS_N and d.index[-1] == son: rs[t] = float(d.Close.iloc[-1] / d.Close.iloc[-1 - RS_N] - 1)
    if not rs: return dict(gun=str(son.date()), etiket=ETIKET, haftalik=[], aylik=[])
    sp = float(spy.Close.iloc[-1] / spy.Close.iloc[-1 - RS_N] - 1)
    RK = (pd.Series(rs) - sp).rank(pct=True)
    out = {'haftalik': [], 'aylik': []}
    if aylik is None: aylik = aylik_indir([t for t, rk in RK.items() if rk >= RS_UST])
    for t, rk in RK.items():
        if rk < RS_UST: continue
        try:
            dd = ind(D[t][D[t].index < CUT][['Open', 'High', 'Low', 'Close', 'Volume']].copy())
            if len(dd) < 260 or not bool(kapi(dd, spy).iloc[-1]): continue
            A = adr(dd)
            wk = ind(_haftalik(dd[['Open', 'High', 'Low', 'Close', 'Volume']]))
            Aw = A.reindex(wk.index, method='ffill')
            ser = [('haftalik', dd, A, 252, 'günlük'), ('aylik', wk, Aw, 52, 'haftalık')]
            if t in aylik:
                mo = ind(aylik[t][aylik[t].index < CUT].copy()); ser.append(('aylik', mo, pd.Series(float(A.iloc[-1]), index=mo.index), 12, 'aylık'))
            for vade, bars, AA, zn, aralik in ser:
                r = _durum(bars, AA, zn, aralik)
                if not r: continue
                du, u_, a_, at = r
                out[vade].append(dict(t=t, vade=vade, aralik=aralik, durum=du, direnc=round(u_, 4), bant_alti=round(a_, 4), fiyat=round(float(dd.Close.iloc[-1]), 4),
                                      adr=round(float(A.iloc[-1]), 2), rs_dilim=round(float(rk), 3), genislik_atr=round((u_ - a_) / at, 2) if at > 0 else None,
                                      etiket=ETIKET))
        except Exception as ex:
            print('sağlam tarama hatası', t, type(ex).__name__)
    sira = {'aylık': 0, 'haftalık': 1, 'günlük': 2}
    for v in out:
        tek = {}
        for r in sorted(out[v], key=lambda r: sira[r['aralik']]): tek.setdefault(r['t'], r)   # aynı hisse iki aralıkta: büyük aralık kalır
        out[v] = sorted(tek.values(), key=lambda r: -r['rs_dilim'])[:EN_COK]
    return dict(gun=str(son.date()), etiket=ETIKET, tanim=__doc__.split('\n')[1], **out)
