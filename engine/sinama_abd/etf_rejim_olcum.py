"""ETF kırılım / SPY koruması kısa ölçümü (1 Oca 2027, NVDD çelişkisi; GM isteği). Girdi: etf_islemler.csv.gz (etf_sinama 14 Ara, 2022-07..2026-12,
TE.setup LONG kurulumları, R_haftalik = 10 gün, R_aylik = 40 gün) + piyasa_durum.csv.gz (SPY 200/50 durumu). Hacim verisi yok: 'kırılım' = tür Kırılım (hacimli olup olmadığı bilinmiyor).
DİKKAT: hacim filtresi yok; yeni ETF kuralının (hacimli kırılım + SPY koruması) birebir testi DEĞİLDİR.
Sütunlar: islem_ort = işlem başına ortalama R; hafta_ort = haftalık ortalamaların ortalaması (her hafta eşit ağırlık);
t_NW = hafta_ort'un Newey-West t'si (Bartlett, gecikme: 10 seans → 2 hafta, 40 seans → 8 hafta; sonuç pencereleri haftalar arasında örtüşüyor).
Çıktı ekrana; kural değişmez."""
import os
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
GECIKME = {'R_haftalik': 2, 'R_aylik': 8}


def nw_t(w, L):
    """Haftalık ortalamaların ortalaması için Newey-West (Bartlett) t. Haftalar takvim sırasında; boş haftalar atlanır (yaklaşık)."""
    x = np.asarray(w, float); n = len(x)
    if n < 3: return float('nan')
    e = x - x.mean(); L = min(L, n - 1)
    v = e @ e / n + 2 * sum((1 - k / (L + 1)) * (e[k:] @ e[:-k]) / n for k in range(1, L + 1))
    return float(x.mean() / np.sqrt(v / n)) if v > 0 else float('nan')


def main():
    e = pd.read_csv(os.path.join(HERE, 'etf_islemler.csv.gz'), parse_dates=['gun'])
    p = pd.read_csv(os.path.join(HERE, 'piyasa_durum.csv.gz'), parse_dates=['Date']).set_index('Date')
    st = pd.Series(np.where(p.spy200, 'normal', np.where(p.spy50, 'acik', 'kapali')), index=p.index)
    e['dur'] = e.gun.map(st); e['yon'] = np.where(e.lev < 0, 'ters', 'uzun'); e['kir'] = np.where(e.tip == 'Kırılım', 'kırılım', 'diğer')

    def oz(g, c):
        x = g.dropna(subset=[c])
        if len(x) < 2: return f'n={len(x)}'
        w = x.groupby(x.gun.dt.to_period('W'))[c].mean().sort_index()
        return f'n={len(x)} islem_ort={x[c].mean():+.4f}R hafta_ort={w.mean():+.4f}R t_NW={nw_t(w, GECIKME[c]):+.2f} ({len(w)} hafta)'
    for c in ('R_haftalik', 'R_aylik'):
        print('==', c)
        for k in (['yon', 'dur'], ['yon', 'kir'], ['yon', 'dur', 'kir']):
            for key, g in e.groupby(k): print('  ', key, oz(g, c))


if __name__ == '__main__':
    main()
