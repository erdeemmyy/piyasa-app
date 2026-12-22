"""2. adım: canlı uzun vade kuralının teknik girdileri (wl_analyze.analyze, uygulamadakinin aynısı) her haftanın son işlem günü için.
Kullanım: python teknik.py VERI_KLASORU {biz|sp}   → teknik_<grup>.pkl: t, tarih, tscore, stop/fiyat, en üst hedef/fiyat, teyitli ayı formasyonu, alım kademesi var mı, fiyat kademede mi (±%3).
Analize yalnız o güne kadarki son 420 mum verilir. Göstergeler (ind, weekly) geriye dönük olduğu için hisse başına bir kez hesaplanıp o güne kadar kesilir (hız);
`python teknik.py VERI_KLASORU dogrula` bunun uygulamadaki çağrıyla aynı sonucu verdiğini örnek günlerde denetler.
Yalnız likit günler (ham fiyat > 5 $, 20 günlük işlem tutarı > 20 M$; run_an.py sınırı) hesaplanır."""
import os, sys, multiprocessing as mp, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, ENG); sys.path.insert(0, HERE)
import pat_fix, wl_analyze as WA
from wl_analyze import analyze
from indir import evren
BAS = '2010-01-01'


def duzeltilmis(d):
    k = d['Adj Close'] / d['Close']; a = pd.DataFrame({c: d[c] * k for c in ('Open', 'High', 'Low', 'Close')}); a['Volume'] = d['Volume']; return a


def haftalar(idx):
    s = pd.Series(idx, index=idx); return pd.DatetimeIndex(s[s.index >= BAS].resample('W-FRI').last().dropna())


IND, WEEK = WA.ind, WA.weekly; _on = {}


def onbellek(d):
    _on['i'] = IND(d); _on['w'] = WEEK(_on['i']); WA.ind = lambda x: _on['i'].loc[x.index[0]:x.index[-1]]; WA.weekly = lambda x: _on['w'].loc[:x.index[-1] + pd.Timedelta(days=6)]


def hisse(a):
    t, d, H, q3, lik = a; out = []; hata = 0; onbellek(d)
    for h in H:
        i = d.index.searchsorted(h, side='right')
        if i < 200 or (h - d.index[i - 1]).days > 5 or not lik.iloc[i - 1]: continue
        try:
            r = pat_fix.duzelt(analyze(t, d.iloc[max(0, i - 420):i], None, q3[h])); p = r['price']
            out.append((t, h, r['tscore'], r['stop'] / p, max([x for x, _ in r['sells']] + [((r['pattern'] or {}).get('target') or 0) if (r['pattern'] or {}).get('bull') else 0]) / p,
                        any(q.get('bull') is False and ('TAMAMLANDI' in q['name'] or 'KIRILDI' in q['name']) for q in r['pats']), bool(r['buys']), r['cls'] == 'ALIM BÖLGESİNDE' or any(abs(p / b - 1) <= 0.03 for b, _ in r['buys'])))
        except Exception:      # canlıda da analiz hatası veren hisse o gün atlanır (run_an.py)
            hata += 1
    return out, hata


if __name__ == '__main__':
    V, grup = sys.argv[1], sys.argv[2]; P = pd.read_pickle(f'{V}/fiyat.pkl'); biz, ek = evren(); T = [t for t in (ek if grup == 'sp' else biz) if t in P]
    H = haftalar(P['SPY'].index); q = P['QQQ']['Adj Close']; q3 = {h: float(q.loc[h] / q.shift(63).loc[h] - 1) for h in H}
    def lik(t):
        d = P[t]; sp = d['Stock Splits'].replace(0, 1.0).fillna(1.0); return (d['Close'] * sp[::-1].cumprod()[::-1].shift(-1).fillna(1.0) > 5) & ((d['Close'] * d['Volume']).rolling(20).mean() > 2e7)
    if grup == 'dogrula':
        n = f = 0
        for t in T[::25]:
            d = duzeltilmis(P[t]); L = lik(t); HH = [h for h in H[::60]]; a, _ = hisse((t, d, HH, q3, L)); WA.ind, WA.weekly = IND, WEEK
            for x in a:
                r = pat_fix.duzelt(analyze(t, d.loc[:x[1]], None, q3[x[1]])); n += 1; f += not (abs(r['tscore'] - x[2]) < 1e-6 and abs(r['stop'] / r['price'] - x[3]) < 1e-9)
        print('doğrulama: örnek', n, 'farklı', f); sys.exit()
    res = []; hata = 0
    with mp.Pool(int(os.environ.get('CPU', '4'))) as pool:
        for k, (o, e) in enumerate(pool.imap_unordered(hisse, ((t, duzeltilmis(P[t]), H, q3, lik(t)) for t in T))):
            res += o; hata += e
            if k % 50 == 0: print(k, len(res), flush=True)
    X = pd.DataFrame(res, columns=['t', 'tarih', 'tscore', 'stop_o', 'hedef_o', 'ayi', 'kademe', 'bolge']); X.to_pickle(f'{V}/teknik_{grup}.pkl'); print('bitti', X.shape, 'analiz hatası', hata)
