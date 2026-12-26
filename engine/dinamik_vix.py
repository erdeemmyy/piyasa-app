"""Dinamik VIX (bilgi göstergesi, AL-SAT'a ve pozisyon kesmeye BAĞLI DEĞİL). Algoritma kolu, issue #21 araştırması.
Girdi: piyasa_yonu/data/yahoo.csv (yon.py her gece yeniler). Çıktı: yon.json 'dvix' alanı (yon.py çağırır).

Ne hesaplar:
  p      = önümüzdeki 20 seansta S&P 500 (SPY) kapanışının bugünkü kapanışın %5 altına inme olasılığı.
           Model: log(VIX) ile lojistik regresyon; her takvim yılı başında yeniden kurulur, eğitimde yalnız sonucu o yıl
           başlamadan bilinen günler (t+20 < yıl başı) kullanılır. Örneklem 2006- (araştırmadaki dagilim_kontrol ile aynı tanım).
  yuksek = p, önceki 252 seansın p değerlerinin %80'lik diliminin üstünde ("dinamik VIX yüksek").
Araştırma kodu: algoritma/dusus20/denetim/dagilim_kontrol.py (p_vix) ve ayristirma_kontrol.py (sıra bayrağı); bu dosya aynı sayıları verir
(denetim: engine/test_dinamik_vix.py, araştırmayla karşılaştırma algoritma/dusus20/denetim/dinamik_vix_arastirma_kontrol.py). Sınama özeti SINAMA sabitinde; rakamlar 500 $ Decimal defterinden (kesirli pay 6 hane, 1,50 $ + %0,1 emir).
"""
import pathlib, sys
import numpy as np, pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
VERI = HERE / 'piyasa_yonu' / 'data' / 'yahoo.csv'
SEK = 'XLK XLF XLE XLV XLI XLY XLP XLU XLB'.split()
UFUK, ESIK_DUSUS, PENCERE, DILIM = 20, 0.95, 252, 0.8

# Sınama sonucu (kol/algoritma RAPOR.md, commit 1801fb2 / efb8908; üçüncü taraf ile birebir aynı). 2016-2025, 20 farklı başlangıç günü.
SINAMA = dict(
    donem='2016-2025', baslangic=20,
    kural='Dinamik VIX yüksekken 20 seanslığına %50 yatırım, değilse %100 (500 $, işlem maliyetiyle)',
    kural_son=1577.02, kural_dusus=-26.55, altut_son=2101.29, altut_dusus=-33.72,
    kacan=505.82, onlenen=98.43,
    ozet='Pozisyon kesmeye bağlanınca S&P 500 al-tut’un gerisinde kaldı: kaçan yükseliş ortalama 506 $, önlenen kayıp 98 $. '
         'En büyük düşüşü azalttı (−%33,7 → −%26,6). Olasılık tahmini VIX’in kendisinden iyi değil; günler arasında değil, sakin ve gergin dönemler arasında ayrım yapıyor.')


def _olcekle(a, b):
    m, s = a.mean(0), a.std(0)
    if not np.all(s > 0):
        raise ValueError('sabit özellik')
    return (a - m) / s, (b - m) / s


def ozellikler(d):
    """Araştırmadaki örneklem tanımı: VIX, RV20, sektör dağılımı ve yardımcı özelliklerin hepsi dolu satırlar."""
    g = d.index
    sek = d[SEK]
    r21 = sek / sek.shift(21) - 1
    ort50 = sek / sek.rolling(50).mean()
    F = pd.DataFrame(index=g)
    F['vix'] = np.log(d['^VIX'])
    F['rv'] = np.log(d.SPY.pct_change().rolling(20).std())
    F['disp'] = np.log(r21.std(axis=1, ddof=1, skipna=False))
    F['term'] = np.log(d['^VIX'] / d['^VIX3M'])
    F['credit'] = np.log(d.HYG / d.IEF).diff(20)
    F['breadth'] = (ort50 > 1).mean(axis=1).where(ort50.notna().all(axis=1))
    F = F.replace([np.inf, -np.inf], np.nan)
    c = d.SPY.to_numpy(); n = len(c)
    y = np.full(n, np.nan); bit = np.full(n, np.datetime64('NaT', 'ns'))
    for t in range(n - UFUK):
        y[t] = float(c[t + 1:t + UFUK + 1].min() <= ESIK_DUSUS * c[t])
        bit[t] = g[t + UFUK]
    F['y'], F['bit'] = y, bit
    return F[F[['vix', 'rv', 'disp', 'term', 'credit', 'breadth']].notna().all(axis=1)]


def olasiliklar(F, ilk_yil=2013):
    """Her yıl için o yıl başından önce sonucu bilinen günlerle kurulan modelin o yılki tahminleri."""
    from sklearn.linear_model import LogisticRegression
    P = []
    for yil in range(ilk_yil, F.index[-1].year + 1):
        te = F[F.index.year == yil]
        tr = F[(F.bit < te.index.min()) & F.y.notna()]
        if len(tr) < 800 or tr.bit.max() >= te.index.min() or tr.y.nunique() < 2:
            raise RuntimeError(f'{yil}: eğitim/sınama ayrımı')
        a, b = _olcekle(tr[['vix']].to_numpy(), te[['vix']].to_numpy())
        P.append(pd.Series(LogisticRegression().fit(a, tr.y).predict_proba(b)[:, 1], index=te.index))
    p = pd.concat(P)
    if not (np.isfinite(p).all() and ((p >= 0) & (p <= 1)).all()):
        raise RuntimeError('olasılık geçersiz')
    return p


def sira_bayragi(p):
    v = p.to_numpy(); o = np.full(len(v), np.nan); esik = np.full(len(v), np.nan)
    for i in range(PENCERE, len(v)):
        esik[i] = np.quantile(v[i - PENCERE:i], DILIM); o[i] = float(v[i] >= esik[i])
    return pd.Series(o, index=p.index), pd.Series(esik, index=p.index)


def oku(yol=VERI):
    d = pd.read_csv(yol, index_col=0, parse_dates=True).sort_index().loc['2006':].dropna(subset=['SPY']).round(6)
    if not (d.index.is_unique and d.index.is_monotonic_increasing):
        raise ValueError('takvim')
    return d


def hesapla(yol=VERI):
    F = ozellikler(oku(yol))
    p = olasiliklar(F)
    bay, esik = sira_bayragi(p)
    son = p.index[-1]
    tr = F[(F.bit < pd.Timestamp(son.year, 1, 1)) & F.y.notna()]
    g60 = [[str(t.date()), round(float(p[t]), 4), int(bay[t])] for t in p.index[-60:]]
    return dict(tarih=str(son.date()), p=round(float(p[son]), 4), esik=round(float(esik[son]), 4), yuksek=bool(bay[son] == 1),
                vix=round(float(np.exp(F.vix[son])), 2), baz=round(float(tr.y.mean()), 4), son60=g60,
                yuksek_gun_252=int(bay.iloc[-252:].sum()), sinama=SINAMA, bagli=False)


if __name__ == '__main__':
    import json
    o = hesapla(sys.argv[1] if len(sys.argv) > 1 else VERI)
    print(json.dumps({k: v for k, v in o.items() if k not in ('son60', 'sinama')}, ensure_ascii=False))
