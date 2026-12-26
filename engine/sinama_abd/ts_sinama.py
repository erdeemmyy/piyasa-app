"""Motor-ABD sınaması: TrendSpider tarzı formasyon taraması (ts_formasyon.py) geçmişte ne verdi? (erdem 18 Ara: "her gece tarasın, ayrı liste").
Zamanında bilinen veri: her 5 işlem gününde son 430 mumla ts_formasyon.tara(); olay = son 5 mumda kırılım / temas / yeni boşluk.
Ölçü: olay günü kapanışından 10/20/40 işlem günü sonraki getiri; aynı hisselerin her 5. gününden alınan temel oranla fark.
Dönemler: 1990-99, 2000-09, 2010-19, 2020-26 ve SPY 200 üstü/altı. Evren bugünkü izleme+tarama listesi (hayatta kalma yanlılığı; fark ölçüsü bunu kısmen dengeler).
Çıktı: sinama_abd/sonuc_ts.json, ts_olay.csv.gz (sürüm 6: fincan yayı + yuvarlak dip, son kırılım, kama/üçgen aday çizgi seçimi, ortalama teması yükselen trendde)"""
import os, sys, json, time, datetime as dt, concurrent.futures as cf, warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(HERE); sys.path.insert(0, ENG); sys.path.insert(0, HERE); os.chdir(ENG)
import ts_formasyon as T
from tarihsel_sinama import veri

ADIM = 5; PEN = 430; UFUK = (10, 20, 40)


def hisse(args):
    t, d, spy = args; olay = []; temel = []
    try:
        d = d[d.index >= '1989-01-01']
        if len(d) < 400: return olay, temel
        A = T.diziler(d); C = A['C']; n = len(d)
        s = spy.Close.reindex(d.index).ffill().to_numpy(float); s200 = spy.Close.rolling(200).mean().reindex(d.index).ffill().to_numpy(float)
        ileri = lambda k, h: (C[k + h] / C[k] - 1) * 100 if k + h < n else np.nan
        fazla = lambda k, h: ((C[k + h] / C[k]) - (s[k + h] / s[k])) * 100 if k + h < n and s[k] > 0 else np.nan
        for i in range(300, n - 1, ADIM):
            temel.append(dict(t=t, yil=d.index[i].year, spy200=bool(s[i] > s200[i]), **{f'r{h}': ileri(i, h) for h in UFUK}, **{f'f{h}': fazla(i, h) for h in UFUK}))
        gor = set()
        for i in range(300, n, ADIM):
            a = max(0, i - PEN + 1); w = d.iloc[a:i + 1]
            for r in T.tara(w, T.dilim(A, a, i + 1), cizimli=False):
                if r['durum'] == 'oluşuyor' or r['gun'] < len(w) - ADIM: continue
                k = a + r['gun']; ad = r['ad'] + (' (yukarı)' if r['yon'] > 0 else ' (aşağı)' if r['yon'] < 0 else '')
                if any((ad, k - q) in gor for q in range(0, 11)): continue      # aynı olay ya da 10 mum içinde tekrar
                gor.add((ad, k))
                olay.append(dict(t=t, ad=ad, tur=r['tur'], yon=r['yon'], gun=str(d.index[k].date()), yil=d.index[k].year, spy200=bool(s[k] > s200[k]),
                                 **{f'r{h}': ileri(k, h) for h in UFUK}, **{f'f{h}': fazla(k, h) for h in UFUK}))
    except Exception as ex: print('hata', t, type(ex).__name__, ex)
    return olay, temel


def ozet(x, b):
    """x: olaylar, b: temel. Getiriler yüzde; fark = olay ort. − temel ort."""
    o = dict(n=int(len(x)))
    if len(x) < 10: return o
    for h in UFUK:
        r = x[f'r{h}'].dropna(); f = x[f'f{h}'].dropna()
        o[f'r{h}'] = round(float(r.mean()), 2); o[f'fark{h}'] = round(float(r.mean() - b[f'r{h}'].mean()), 2)
        o[f'spy{h}'] = round(float(f.mean()), 2); o[f'kazan{h}'] = round(float((r > 0).mean()), 3)
    o['se20'] = round(float(x['r20'].std() / np.sqrt(max(1, x['r20'].notna().sum()))), 2)
    return o


def main():
    t0 = time.time(); D = veri(); spy = D['SPY']
    args = [(t, d, spy) for t, d in D.items() if t != 'SPY']
    O = []; B = []
    with cf.ProcessPoolExecutor(max_workers=os.cpu_count() or 2) as ex:
        for o, b in ex.map(hisse, args, chunksize=4): O += o; B += b
    O = pd.DataFrame(O); B = pd.DataFrame(B)
    O.to_csv(os.path.join(HERE, 'ts_olay.csv.gz'), index=False)
    on = lambda df, a, b_: df[(df.yil >= a) & (df.yil <= b_)]
    DON = [('1990-99', 1990, 1999), ('2000-09', 2000, 2009), ('2010-19', 2010, 2019), ('2020-26', 2020, 2026)]
    res = dict(tarih=str(dt.date.today()), hisse=len(args), olay=len(O), sure_sn=int(time.time() - t0),
               temel={**ozet(B, B), **{nm: {f'r{h}': round(float(on(B, a, b_)[f'r{h}'].mean()), 2) for h in UFUK} for nm, a, b_ in DON}}, ad={})
    for ad, x in O.groupby('ad'):
        z = ozet(x, B)
        z['donem'] = {nm: ozet(on(x, a, b_), on(B, a, b_)) for nm, a, b_ in DON}
        z['spy200_ustu'] = ozet(x[x.spy200], B[B.spy200]); z['spy200_alti'] = ozet(x[~x.spy200], B[~B.spy200])
        f = [z['donem'][nm].get('fark20') for nm, _, _ in DON if z['donem'][nm].get('fark20') is not None]
        z['tutarli'] = bool(len(f) >= 3 and all(v > 0 for v in f)) if x.yon.iloc[0] >= 0 else bool(len(f) >= 3 and all(v < 0 for v in f))
        res['ad'][ad] = z
    json.dump(res, open(os.path.join(HERE, 'sonuc_ts.json'), 'w'), ensure_ascii=False, indent=1)
    for ad, z in res['ad'].items():
        print(ad, z['n'], 'r20', z.get('r20'), 'fark20', z.get('fark20'), 'tutarlı', z['tutarli'], {k: v.get('fark20') for k, v in z['donem'].items()})


if __name__ == '__main__':
    main()
