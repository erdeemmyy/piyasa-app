"""Sınama 62 birleşik karar: her evrende üç başlangıç günü (U0: tek dosya, U2: f0/f1/f2) → birlesik_s62 (ham t, 10 plasebo şartı, Ş2 üç gün ortalaması).
Bir aday yalnız U0 ve U2'nin ikisinde de 'geçti' ise önerilir. Çıktı sonuc_s62_ozet.json."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s62_endustri as S

HERE = S.HERE


def fazlar(u):
    if u == 'U0':
        fn = os.path.join(HERE, 'sonuc_s62_endustri_U0.json')
        if not os.path.exists(fn): return {}
        o = json.load(open(fn)); return {f'faz{k}': o['sonuc'].get(f'faz{k}', {}) for k in range(3)}
    out = {}
    for k in range(3):
        fn = os.path.join(HERE, f'sonuc_s62_endustri_U2_f{k}.json')
        out[f'faz{k}'] = json.load(open(fn))['sonuc'].get(f'faz{k}', {}) if os.path.exists(fn) else {}
    return out


def main():
    out = dict(aciklama=__doc__.split('\n')[0], evren={}, aday={})
    for u in ('U0', 'U2'):
        F = fazlar(u); ev = {}
        for ad, (L_, _, _) in S.ADAY.items():
            k = f'{L_} · {ad}'
            ev[ad] = S.birlesik_s62([F.get(f'faz{i}', {}).get(k) for i in range(3)])
            tb = [F.get(f'faz{i}', {}).get(f'{L_} · taban', {}).get('ANA_2010_2026') for i in range(3)]
            ev[ad]['ANA'] = [[(F.get(f'faz{i}', {}).get(k) or {}).get('ANA_2010_2026', {}).get(x) for x in ('cagr', 'dd', 't')] for i in range(3)]
            ev[ad]['taban_ANA'] = [[(t or {}).get('cagr'), (t or {}).get('dd')] for t in tb]
        out['evren'][u] = ev
    for ad in S.ADAY:
        k = [out['evren'][u][ad]['karar'] for u in ('U0', 'U2')]
        out['aday'][ad] = 'eksik' if 'eksik' in k else ('geçti' if k == ['geçti', 'geçti'] else 'geçmedi')
    S.SK._yaz(out, os.path.join(HERE, 'sonuc_s62_ozet.json'))
    print(json.dumps(out['aday'], ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
