"""Uzun vade test planı · ek kıyaslar: sade fs2 (B) ile canlı çekirdek (A) doğrudan; rehberin çekirdek+uydu karışımı (%60 SPY + %40 liste, ayda bir eşitlenir).
Kullanım: python ek_kiyas.py VERI_KLASORU CIKTI_KLASORU (önce sinama.py biz ve sp)"""
import os, sys, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import motor as M
V, CIK = sys.argv[1], sys.argv[2]; out = []


def karisim(a, b, w=.6):
    p = []
    for _, i in a.groupby(a.index.to_period('M')).groups.items(): x = w * (1 + a[i]).cumprod() + (1 - w) * (1 + b[i]).cumprod(); r = x.pct_change(); r.iloc[0] = x.iloc[0] - 1; p.append(r)
    return pd.concat(p)


for g in ('biz', 'sp'):
    G = pd.read_pickle(f'{V}/gunluk_{g}.pkl').astype(float); A, B, S, E = G['A · TABAN'], G['B · TABAN'], G['SPY'], G['EA']
    for dn, (a, b) in M.DONEM.items():
        for ad, x, y in (('B − A', B, A), ('stop/hedefsiz A − A', G['A · stop da hedef de yok'], A), ('%60 SPY + %40 A − SPY', karisim(S, A), S), ('%60 SPY + %40 B − SPY', karisim(S, B), S), ('%60 SPY + %40 EA − SPY', karisim(S, E), S)):
            out.append(dict(grup=g, donem=dn, kiyas=ad, yil=M.cagr(x[a:b]), dus=M.dusus(x[a:b]), karsi_yil=M.cagr(y[a:b]), karsi_dus=M.dusus(y[a:b]), **M.kiyas(x[a:b], y[a:b])))
X = pd.DataFrame(out); X.to_csv(f'{CIK}/ek_kiyas.csv', index=False, float_format='%.3f'); print(X.round(2).to_string(index=False))
