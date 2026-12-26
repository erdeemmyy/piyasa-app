"""Portföy modları sınaması (erdem 15 Ara 2026: "Sağlam / agresif gibi modlar; Türkiye faizinden yılda daha fazla getiri").
Her şey TL cinsinden, 2005-02 – 2026-12. Çıta: TL mevduat (1 aya kadar vadeli, yeni işlemler, TCMB EVDS yıllık ortalaması,
ortakalan.io tablosu, brüt; stopaj düşülmedi → çıta gerçek net mevduattan yüksek). Varlıklar: BIST 100 (fiyat endeksi),
gram altın TL, ABD hisse (S&P 500 fonu VFINX × USD/TRY; ABD piyasa kuralı v1 "çık"ta ABD tahvil fonuna geçer), ABD tahvil (VFITX × USD/TRY), TL mevduat.
Yıllık dengeleme. o["usd"]: aynı portföyün dolar cinsinden sonucu (erdem 18 Ara: getiriler dolar cinsinden). Çalıştır: cd engine && python portfoy_araci/modlar.py -> portfoy_araci/modlar.json"""
import json, os, sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sinama import px, karisim, ENG
import buyume_trend as bt
OUT = os.path.join(ENG, 'portfoy_araci', 'modlar.json')
# TL mevduat, 1 aya kadar vadeli, yıllık ortalama (TCMB EVDS yeni işlemler; ortakalan.io/veri/faiz-oranlari-yillara-gore, 12 Ara 2026)
MEVDUAT = {2004: 21.8, 2005: 16.3, 2006: 16.0, 2007: 17.4, 2008: 16.7, 2009: 10.1, 2010: 7.5, 2011: 7.1, 2012: 8.2, 2013: 6.2, 2014: 8.6,
           2015: 9.1, 2016: 9.4, 2017: 10.2, 2018: 15.9, 2019: 17.6, 2020: 9.4, 2021: 16.6, 2022: 15.5, 2023: 25.7, 2024: 52.5, 2025: 50.7, 2026: 44.7}
MODLAR = {
    'saglam':  dict(mevduat=.40, altin=.30, abd=.15, bist=.15),
    'dengeli': dict(mevduat=.20, altin=.30, abd=.25, bist=.25),
    'agresif': dict(mevduat=0, altin=.30, abd=.35, bist=.35),
    'doviz_altin': dict(mevduat=0, altin=.50, abd=.50, bist=0),
    'bist_altin': dict(mevduat=0, altin=.60, abd=0, bist=.40),   # bugünkü BIST kuralı (erdem kararı)
    'agresif_abd':  dict(mevduat=0, altin=.30, abd=.50, bist=.20),
    'abd60_altin40': dict(mevduat=0, altin=.40, abd=.60, bist=0),
    'bist_saglam': dict(mevduat=.40, altin=.30, abd=0, bist=.30),
    'bist_dengeli': dict(mevduat=.20, altin=.40, abd=0, bist=.40),
    'yalniz_bist': dict(mevduat=0, altin=0, abd=0, bist=1),
    'yalniz_altin': dict(mevduat=0, altin=1, abd=0, bist=0),
    'yalniz_abd': dict(mevduat=0, altin=0, abd=1, bist=0),
}

def ozet(v, dep):
    v = v.dropna(); yil = (v.index[-1] - v.index[0]).days / 365.25
    m = v.resample('ME').last(); d = dep.reindex(v.index).ffill().resample('ME').last()
    def gecme(n):
        a = m / m.shift(12 * n); b = d / d.shift(12 * n); x = (a > b)[a.notna()]
        return round(100 * x.mean(), 1)
    def fark(n):
        a = (m / m.shift(12 * n)) ** (1 / n); b = (d / d.shift(12 * n)) ** (1 / n); return round(100 * (a - b).min(), 1)
    return dict(yillik=round(100 * ((v.iloc[-1] / v.iloc[0]) ** (1 / yil) - 1), 1), en_buyuk_dusus=round(100 * (v / v.cummax() - 1).min(), 1),
                en_kotu_1y=round(100 * (m / m.shift(12) - 1).min(), 1),
                mevduati_gecti_1y=gecme(1), mevduati_gecti_3y=gecme(3), mevduati_gecti_5y=gecme(5), en_kotu_fark_5y=fark(5))

def veri():
    usd = px('TRY=X'); g = px('GC=F'); x = px('XU100.IS'); sp = px('VFINX'); it = px('VFITX'); spx = px('^GSPC')
    idx = x.loc['2005-01-03':].index
    u = usd.reindex(idx, method='ffill')
    altin = (g.reindex(idx, method='ffill') * u)
    f = pd.read_csv(os.path.join(ENG, 'piyasa_yonu', 'data', 'fred.csv'), index_col=0, parse_dates=True)
    un = f.UNRATE.dropna(); un.index = un.index + pd.Timedelta(days=45); un = un.reindex(spx.index, method='ffill')
    tepe, dip, *_ = bt.sinyaller(spx, un)
    s = pd.Series(np.nan, index=spx.index); s[tepe] = 0; s[dip] = 1; s = s.ffill().fillna(1).shift(1).fillna(1).reindex(idx, method='ffill')
    ra = sp.reindex(idx, method='ffill').pct_change(); rt = it.reindex(idx, method='ffill').pct_change()
    abd_tl = (1 + (s * ra + (1 - s) * rt).fillna(0)).cumprod() * u / u.iloc[0]
    gun = pd.Series(idx.year, index=idx).map(MEVDUAT) / 100
    dt_ = pd.Series(idx, index=idx).diff().dt.days.fillna(0)
    dep = (1 + gun * dt_ / 365).cumprod()
    R = pd.DataFrame(dict(bist=x.pct_change(), altin=altin.pct_change(), abd=abd_tl.pct_change(), mevduat=dep.pct_change())).loc['2005-02-01':].dropna()
    dep = dep.loc[R.index[0]:]
    return R, dep, u.loc[R.index[0]:]

def main():
    R, dep, u = veri()
    du = dep / u  # TL mevduatın dolar karşılığı
    out = dict(donem=f"{R.index[0].date()} - {R.index[-1].date()}", mevduat=ozet(dep, dep), mevduat_usd=ozet(du, du), modlar={})
    for k, w in MODLAR.items():
        v = karisim(R, w); o = ozet(v, dep); o['agirlik'] = w
        o['alt'] = {f'{a}-{b}': round(100 * ((v.loc[f'{b}'].iloc[-1] / v.loc[f'{a}'].iloc[0]) ** (1 / (b - a + 1)) - 1), 1) for a, b in ((2005, 2012), (2013, 2019), (2020, 2026))}
        uo = ozet(v / u, du); o['usd'] = {a: uo[a] for a in ('yillik', 'en_buyuk_dusus', 'en_kotu_1y', 'mevduati_gecti_1y', 'mevduati_gecti_5y')}
        out['modlar'][k] = o
    out['mevduat']['alt'] = {f'{a}-{b}': round(100 * ((dep.loc[f'{b}'].iloc[-1] / dep.loc[f'{a}'].iloc[0]) ** (1 / (b - a + 1)) - 1), 1) for a, b in ((2005, 2012), (2013, 2019), (2020, 2026))}
    json.dump(out, open(OUT, 'w'), ensure_ascii=False, indent=1)
    print(out['donem']); print('mevduat', out['mevduat'])
    for k, o in out['modlar'].items(): print(f"{k:13}", {a: o[a] for a in o if a != 'agirlik'})

if __name__ == '__main__':
    main()
