"""Uzun vade test planı · madde 6: elle/hikâyeyle seçilen listeler algoritmik çekirdekten ayrı ölçülür.
Kullanım: python elle.py VERI_KLASORU CIKTI_KLASORU. Listeler git geçmişindeki o günkü hâlleriyle okunur (sonradan değişen liste geriye taşınmaz).
İleri ölçüm: liste yazıldıktan sonraki ilk açılıştan son kapanışa, eşit ağırlık; kıyas aynı günlerde uygulama evreninin eşit ağırlığı."""
import os, sys, ast, json, subprocess, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, ENG); sys.path.insert(0, HERE)
from indir import evren
V, CIK = sys.argv[1], sys.argv[2]
SURUM = [('Haftalık öneriler 16 Ara', '5854ef4', 'engine/uzun_otuz.py', 'SECIM', '2026-12-17'), ('Haftalık öneriler 17 Ara', 'a17b16f', 'engine/uzun_otuz.py', 'SECIM', '2026-12-18'),
         ('Haftalık öneriler 19 Ara', 'afe8d59', 'engine/uzun_otuz.py', 'SECIM', '2026-12-21'), ('Yüksek potansiyel (Agresif) 16 Ara', '1661541', 'engine/uzun_secim.py', 'AGRESIF', '2026-12-17')]


def liste(sha, yol, ad):
    m = ast.parse(subprocess.check_output(['git', 'show', f'{sha}:{yol}'], text=True, cwd=os.path.dirname(ENG)))
    for n in m.body:
        if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == ad:
            d = n.value
            if isinstance(d, ast.Dict): return [k.value for k in d.keys]
            if isinstance(d, ast.Call): return ast.literal_eval(next(k.value for k in d.keywords if k.arg == 'liste'))
            return [x if isinstance(x, str) else x[0] for x in ast.literal_eval(d)]
    raise ValueError(f'{ad} bulunamadı: {sha}')


if __name__ == '__main__':
    import yfinance as yf
    L = {a: (liste(s, y, d), g0) for a, s, y, d, g0 in SURUM}; J = json.load(open(os.path.join(ENG, 'longterm.json')))['members']; biz = evren()[0]
    T = sorted(set(biz) | {t for l, _ in L.values() for t in l} | set(J) | {'SPY'})
    parca = [yf.download(T[i:i + 100], start='2025-12-01', end='2026-12-23', auto_adjust=True, progress=False, threads=True) for i in range(0, len(T), 100)]
    C, O = (pd.concat([p[c] for p in parca], axis=1).dropna(axis=1, how='all') for c in ('Close', 'Open')); son = C['SPY'].dropna().index[-1]; C, O = C.loc[:son], O.loc[:son]
    dv = (pd.concat([p['Close'] * p['Volume'] for p in parca], axis=1)).rolling(20).mean(); out = []; biz = [t for t in biz if t in C and dv[t].iloc[-1] > 2e7]
    for ad, (l, g0) in L.items():
        l = [t for t in l if t in C]; f = lambda X: ((C[X].ffill().iloc[-1] / O[X].loc[g0:].iloc[0]) - 1).dropna()
        r, e = f(l), f(biz); onc = C.index[C.index < g0][-1]; g12 = lambda X: (C[X].ffill().loc[onc] / C[X].ffill().iloc[0] - 1).dropna()
        gr = C.pct_change(fill_method=None); te = (gr[l].mean(axis=1) - gr[biz].mean(axis=1)).std() * 252 ** .5 * 100
        out.append(dict(liste=ad, n=len(r), ilk=g0, gun=int((C.index >= g0).sum()), getiri=r.mean() * 100, evren=e.mean() * 100, fark=(r.mean() - e.mean()) * 100, spy=(C.SPY.iloc[-1] / O.SPY.loc[g0:].iloc[0] - 1) * 100,
                        onceki12ay=g12(l).mean() * 100, onceki12ay_evren=g12(biz).mean() * 100, izleme_hatasi=te, yil_5puan=(2.8 * te / 5) ** 2, yil_10puan=(2.8 * te / 10) ** 2))
    A = []
    for t, m in J.items():
        if t in C: a = m['added']; k = C.index[C.index <= a][-1]; A.append(dict(t=t, eklendi=a, tur='elle (tez, robotik)' if any(x in m['why'] for x in ('geleceğe dönük', 'robotik:')) else 'kural yeri (sağlam, ucuz yenilikçi)' if any(x in m['why'] for x in ('ucuz yenilikçi', 'sağlam hisse')) else 'fs2 çekirdeği', gerekce=m['why'][:45], getiri=(C[t].ffill().iloc[-1] / C[t].ffill().loc[k] - 1) * 100, evren=((C[biz].ffill().iloc[-1] / C[biz].ffill().loc[k]) - 1).mean() * 100))
    X = pd.DataFrame(out); A = pd.DataFrame(A); A['fark'] = A.getiri - A.evren; X.to_csv(f'{CIK}/elle_listeler.csv', index=False, float_format='%.2f'); A.to_csv(f'{CIK}/elle_ana_liste.csv', index=False, float_format='%.2f')
    print('son kapanış', son.date()); print(X.round(2).T.to_string()); print(A.round(1).to_string()); print(A.groupby('tur')[['getiri', 'evren', 'fark']].agg(['mean', 'count']).round(2))
