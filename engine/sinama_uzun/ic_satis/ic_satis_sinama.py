"""İçeriden satış cezası sınaması (26 Ara 2026). Sonuç: RAPOR.md.
Girdi (.cache): panel_birlesik.csv.gz, px_daily.pkl; Form 4 SEC toplu verisinden indirilir (form4_trans.csv.gz).
Çalıştır: python ic_satis_sinama.py <cache_klasoru>
"""
import io, json, sys, time, zipfile
import numpy as np, pandas as pd, requests

C = sys.argv[1] if len(sys.argv) > 1 else '.cache/'
UA = {'User-Agent': 'Mozilla/5.0 research-bot admin@example.com'}


def indir(U, cik2t, fn):
    out = []
    for y in range(2010, 2027):
        for q in range(1, 5):
            u = f'https://www.sec.gov/files/structureddata/data/insider-transactions-data-sets/{y}q{q}_form345.zip'
            r = requests.get(u, headers=UA, timeout=120)
            if r.status_code != 200:
                continue
            z = zipfile.ZipFile(io.BytesIO(r.content))
            S = pd.read_csv(z.open('SUBMISSION.tsv'), sep='\t', dtype=str,
                            usecols=['ACCESSION_NUMBER', 'FILING_DATE', 'ISSUERCIK', 'DOCUMENT_TYPE'])
            S = S[S.DOCUMENT_TYPE.isin(['4', '4/A'])]
            S['cik'] = pd.to_numeric(S.ISSUERCIK, errors='coerce')
            S = S[S.cik.isin(cik2t)]
            N = pd.read_csv(z.open('NONDERIV_TRANS.tsv'), sep='\t', dtype=str,
                            usecols=['ACCESSION_NUMBER', 'TRANS_DATE', 'TRANS_CODE', 'TRANS_SHARES', 'TRANS_PRICEPERSHARE'])
            N = N[N.TRANS_CODE.isin(['P', 'S'])].merge(S, on='ACCESSION_NUMBER')
            N['t'] = N.cik.map(cik2t)
            out.append(N)
            time.sleep(0.5)
    F = pd.concat(out)
    F.to_csv(fn, index=False)
    return F


def nw(s, lag):
    s = pd.Series(s).dropna().values
    n = len(s); m = s.mean(); e = s - m; v = e @ e / n
    for k in range(1, lag + 1):
        v += 2 * (1 - k / (lag + 1)) * (e[k:] @ e[:-k]) / n
    return m, m / np.sqrt(v / n), n


def isaretler(X, F, dates):
    rows = []
    for t, d in F.groupby('t'):
        d = d.sort_values('fd')
        S = d[d.TRANS_CODE == 'S']; P = d[d.TRANS_CODE == 'P']
        sf, pf = S.fd.values, P.fd.values
        sv = np.cumsum(S.val.fillna(0).values)
        for dt in dates:
            d64 = np.datetime64(dt); lo = d64 - np.timedelta64(180, 'D')
            a, b = np.searchsorted(sf, lo, 'right'), np.searchsorted(sf, d64, 'right')
            pa, pb = np.searchsorted(pf, lo, 'right'), np.searchsorted(pf, d64, 'right')
            v = (sv[b - 1] if b else 0) - (sv[a - 1] if a else 0)
            rows.append((t, dt, b - a, pb - pa, v))
    I = pd.DataFrame(rows, columns=['t', 'tarih', 's_n', 'p_n', 's_val'])
    Z = X.merge(I, on=['t', 'tarih'], how='left').fillna({'s_n': 0, 'p_n': 0, 's_val': 0})
    Z['ceza25'] = ((Z.s_n >= 25) & (Z.p_n == 0)).astype(int)
    Z['ceza10'] = ((Z.s_n >= 10) & (Z.p_n == 0)).astype(int)
    Z['cezaMC'] = ((Z.s_val / Z.mcap >= 0.005) & (Z.p_n == 0)).astype(int)
    return Z


def main():
    X = pd.read_csv(C + 'panel_birlesik.csv.gz'); X['tarih'] = pd.to_datetime(X.tarih)
    px = pd.read_pickle(C + 'px_daily.pkl')
    try:
        F = pd.read_csv(C + 'form4_trans.csv.gz', dtype=str)
    except FileNotFoundError:
        ca = json.load(open('engine/cik_all.json'))
        U = set(X.t)
        F = indir(U, {int(v['cik_str']): v['ticker'] for v in ca.values() if v['ticker'] in U}, C + 'form4_trans.csv.gz')
    F['fd'] = pd.to_datetime(F.FILING_DATE, format='%d-%b-%Y', errors='coerce')
    F['val'] = (pd.to_numeric(F.TRANS_SHARES, errors='coerce') * pd.to_numeric(F.TRANS_PRICEPERSHARE, errors='coerce')).clip(upper=5e9)
    F = F.dropna(subset=['fd']).drop_duplicates(['ACCESSION_NUMBER', 'TRANS_DATE', 'TRANS_CODE', 'TRANS_SHARES', 'TRANS_PRICEPERSHARE', 't'])
    Z = isaretler(X, F, sorted(X.tarih.unique()))
    Z = Z[(Z.tarih >= '2011-01-31') & (Z.tarih <= '2026-03-31')].copy()
    pxi = px.index
    idx = {d: pxi.searchsorted(np.datetime64(d), 'right') for d in Z.tarih.unique()}
    for k, h in {'f3': 63, 'f12': 252}.items():
        Z[k] = [px[t].iat[idx[d] + h] / px[t].iat[idx[d]] - 1 if t in px and idx[d] + h < len(pxi) else np.nan
                for t, d in zip(Z.t, Z.tarih)]
    Z['bk'] = Z.groupby('tarih').mcap.transform(lambda s: pd.qcut(s.rank(method='first'), 3, labels=False))
    for flag in ['ceza25', 'ceza10', 'cezaMC']:
        for k, lag in [('f3', 3), ('f12', 12)]:
            def f(g):
                o, w = [], []
                for _, h in g.groupby(['bk', 'sektor']):
                    a, b = h.loc[h[flag] == 1, k], h.loc[h[flag] == 0, k]
                    if len(a) >= 2 and len(b) >= 2:
                        o.append(a.mean() - b.mean()); w.append(len(a))
                return np.average(o, weights=w) if o else np.nan
            dd = Z.dropna(subset=[k]).groupby('tarih').apply(f)
            m, tv, n = nw(dd, lag)
            print(flag, 'boy+sektör', k, round(m * 100, 2), round(tv, 2))
    # Liste sınaması (fs2 / momentum / küçük, 20 hisse, ceza25 çıkar) için RAPOR.md'deki tablo,
    # aynı Z ve günlük getirilerle (rd = px.pct_change()) aylık yeniden dengeleme, ertesi seans girişi,
    # yön başına %0,1 ve %0,2 maliyet, 45 günlük bloklar ve Jaccard benzerliği ile üretildi.


if __name__ == '__main__':
    main()
