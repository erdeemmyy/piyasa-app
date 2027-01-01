"""ETF kırılım / SPY koruması kısa ölçümü (1 Oca 2027, NVDD çelişkisi; GM isteği). Girdi: etf_islemler.csv.gz (etf_sinama 14 Ara, 2022-07..2026-12,
TE.setup LONG kurulumları, R_haftalik = 10 gün, R_aylik = 40 gün) + piyasa_durum.csv.gz (SPY 200/50 durumu). Hacim verisi yok: 'kırılım' = tür Kırılım (hacimli olup olmadığı bilinmiyor).
t = haftalık ortalamalar üzerinden (aynı haftadaki kurulumlar bağımsız değil). Çıktı ekrana; kural değişmez."""
import os
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    e = pd.read_csv(os.path.join(HERE, 'etf_islemler.csv.gz'), parse_dates=['gun'])
    p = pd.read_csv(os.path.join(HERE, 'piyasa_durum.csv.gz'), parse_dates=['Date']).set_index('Date')
    st = pd.Series(np.where(p.spy200, 'normal', np.where(p.spy50, 'acik', 'kapali')), index=p.index)
    e['dur'] = e.gun.map(st); e['yon'] = np.where(e.lev < 0, 'ters', 'uzun'); e['kir'] = np.where(e.tip == 'Kırılım', 'kırılım', 'diğer')

    def oz(g, c):
        x = g.dropna(subset=[c])
        if len(x) < 2: return f'n={len(x)}'
        w = x.groupby(x.gun.dt.to_period('W'))[c].mean()
        t = w.mean() / (w.std(ddof=1) / np.sqrt(len(w))) if len(w) > 1 and w.std(ddof=1) > 0 else float('nan')
        return f'n={len(x)} ort={x[c].mean():+.3f}R t_hafta={t:+.2f} ({len(w)} hafta)'
    for c in ('R_haftalik', 'R_aylik'):
        print('==', c)
        for k in (['yon', 'dur'], ['yon', 'kir'], ['yon', 'dur', 'kir']):
            for key, g in e.groupby(k): print('  ', key, oz(g, c))


if __name__ == '__main__':
    main()
