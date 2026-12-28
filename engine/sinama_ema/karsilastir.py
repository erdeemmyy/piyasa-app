"""Sınama 56 denetim sonrası: aynı satırın iki koşudaki (ör. düzeltme öncesi/sonrası, kapanışta/ertesi açılışta çıkış) sayılarını yan yana yazar.
Kullanım: karsilastir.py <A klasörü> <A eki> <B klasörü> <B eki>"""
import sys, re, os, pandas as pd
A, ea, B, eb = sys.argv[1:5]
for f in ('kisa_etf', 'kisa_etf_gevsek', 'kisa_etf_dusen', *(f'e_{k}_{u}{g}' for k in ('kisa', 'uzun', 'f1') for u in ('u0', 'u2', 'u3b') for g in ('', '_gevsek'))):
    p, q = f'{A}/{f}{ea}.txt', f'{B}/{f}{eb}.txt'
    if not (os.path.exists(p) and os.path.exists(q)): continue
    def oku(x):
        o = {}; ad = ''
        for s in open(x):
            if s.startswith('##'): ad = s[2:].strip()
            m = re.match(r' +2010-26 (.*)', s)
            if m: o[ad, 'işlem'] = m[1]
            m = re.search(r"portföy risk (\S+) maliyet (\S+?):? .*?'2010-26': \((\S+), (\S+)\).*45g artı % (\d+)", s)
            if m: o[ad, f'portföy {m[1]} {m[2]}'] = f'{m[3]} / {m[4]} · 45g %{m[5]}'
        return o
    a, b = oku(p), oku(q); print('==', f)
    for k in a: print('  ', *k, '|', a[k], '→', b.get(k), '' if a[k] != b.get(k) else '(aynı)')
for u in ('u0', 'u2', 'u3b', 'u0_eski'):
    p, q = f'{A}/canli_{u}{ea}.csv', f'{B}/canli_{u}{eb}.csv'
    if not (os.path.exists(p) and os.path.exists(q)): continue
    k = ['L', 'ad', 'donem']; m = pd.read_csv(p).merge(pd.read_csv(q), on=k, suffixes=('_a', '_b')); m = m[m.donem != '2017-26']; print('==', u)
    print(m[k + [c + s for c in ('ort', 'dd', 't', 'ort_2x', 'art45') for s in ('_a', '_b')]].round(1).to_string(index=False))
