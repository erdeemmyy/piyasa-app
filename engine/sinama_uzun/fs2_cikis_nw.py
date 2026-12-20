"""Ana liste kuralı 'fs2 < 40 → çıkar' sınaması, Newey-West t ile (denetim D04 sonrası, 19 Ara 2026).
Panel: sinama_abd/temel_panel.csv.gz (Motor ABD; 2019-06..2026-06 ay sonları, r6/r12 = sonraki 6/12 ay SPY'ye göre fazla getiri).
fs2 = (EV/satış ucuzluğu yüzdeliği + gelir büyümesi yüzdeliği)/2 ×100 (denetim-d04 ile aynı tanım).
Simülasyon (adet sınırı yok): fs2 ≥ 70 olunca tutulur, fs2 < 40 olunca çıkarılır. Her ay:
  çıkarılanlar = bu ay 40 altına düşen tutulanlar, kalanlar = tutulmaya devam edenler.
  fark = ort(çıkarılanların r_h) − ort(kalanların r_h). Fark < 0 → kural doğru hisseyi atıyor.
t: Newey-West (Bartlett, gecikme h−1) aylık fark serisi üstünde; ayrıca çakışmasız (her h ayda bir) ortalama.
Sınırlar: bugünün evreni (hayatta kalma yanlılığı), fs2 bu veriye bakılarak seçildi, aylık çıkış sayısı az.
Çalıştırma: python sinama_uzun/fs2_cikis_nw.py <temel_panel.csv.gz>"""
import sys, json
import numpy as np, pandas as pd

def nw_t(x, L):
    x = np.asarray(x, float); n = len(x); e = x - x.mean(); v = e @ e / n
    for l in range(1, L + 1): v += 2 * (1 - l / (L + 1)) * (e[l:] @ e[:-l]) / n
    return x.mean() / np.sqrt(v / n)

def main(fn, giris=70, cikis=40):
    X = pd.read_csv(fn); X['tarih'] = pd.to_datetime(X['tarih'])
    pr = lambda c, asc=True: X.groupby('tarih')[c].rank(pct=True, ascending=asc)
    X['fs2'] = (pr('evs', False) + pr('yoy')) / 2 * 100
    X = X.sort_values(['t', 'tarih'])
    # tutma durumu
    durum = []
    for t, g in X.groupby('t', sort=False):
        tut = False
        for i, r in g.iterrows():
            ev = None
            if np.isnan(r.fs2): durum.append((i, 'tut' if tut else None)); continue
            if tut and r.fs2 < cikis: ev = 'cik'; tut = False
            elif tut: ev = 'tut'
            elif r.fs2 >= giris: ev = 'gir'; tut = True
            durum.append((i, ev))
    X['ev'] = pd.Series(dict(durum))
    out = {}
    for h, L in (('r6', 5), ('r12', 11)):
        rows = []
        for d, g in X.groupby('tarih'):
            c = g.loc[g.ev == 'cik', h].dropna(); k = g.loc[g.ev == 'tut', h].dropna()
            if len(c) and len(k) >= 10: rows.append((d, c.mean() - k.mean(), c.mean(), k.mean(), len(c), len(k)))
        S = pd.DataFrame(rows, columns=['tarih', 'fark', 'cik', 'kal', 'n_cik', 'n_kal']).set_index('tarih')
        for ad, s in (('tümü', S), ('2019-2022', S[S.index.year <= 2022]), ('2023-2026', S[S.index.year >= 2023])):
            if len(s) < 6: continue
            step = int(h[1:]); nov = [s['fark'].iloc[o::step].mean() for o in range(step)]
            ci = s['cik'].values; ki = s['kal'].values
            out[f'{h} {ad}'] = dict(ay=len(s), cikis_olayi=int(s.n_cik.sum()), ort_kalan=round(s.n_kal.mean(), 1),
                cik_ort=round(ci.mean() * 100, 2), kal_ort=round(ki.mean() * 100, 2), fark=round(s.fark.mean() * 100, 2),
                t_nw=round(nw_t(s.fark, L), 2), t_iid=round(s.fark.mean() / s.fark.std() * np.sqrt(len(s)), 2),
                cakismasiz_fark=round(np.mean(nov) * 100, 2), fark_negatif_ay_payi=round((s.fark < 0).mean() * 100, 0))
    return out

if __name__ == '__main__':
    fn = sys.argv[1] if len(sys.argv) > 1 else 'sinama_abd/temel_panel.csv.gz'
    R = {f'giris{g}_cikis{c}': main(fn, g, c) for g, c in ((70, 40), (70, 30), (70, 50))}
    json.dump(R, open('sinama_uzun/fs2_cikis_nw.json', 'w'), ensure_ascii=False, indent=1)
    for k, v in R.items():
        print('==', k)
        for kk, vv in v.items(): print(f'{kk:16s}', vv)
