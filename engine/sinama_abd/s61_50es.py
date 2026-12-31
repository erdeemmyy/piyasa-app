"""Sınama 61, 50 eşle yeniden ölçüm (ön kayıt ONKAYIT_s61_50es.md, 31 Ara). Uygulamaya bağlanmaz.
Aynı sabit veri; U2; tohum 61/62/63; 36 seçeneğin hepsi ham değerle. Çıktı: sonuc_s61_50es.json."""
import os, sys, json, time
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import s61_uzun_taban as V
from tarihsel_sinama import veri

TOHUM = (61, 62, 63); NES = 50; SPY_DD = -55.2
FZ = {'haftalik': ['W-MON', 'W-WED', 'W-FRI'], 'aylik': [0, 10, 20]}


def degerlendir(S):
    o = {}
    for ar, fz in FZ.items():
        for tur in ('taban', 'fincan'):
            for su in ('3a', '6a', '12a'):
                for c in ('sure', 'taban_alti', 'ortalama_alti'):
                    O = [S[f'U2 {ar} {x}'].get(tur, {}) for x in fz]; R = [x.get(f'{su}_{c}') or {} for x in O]
                    P = [x.get(f'portfoy_{su}_{c}') or {} for x in O]
                    t = [r.get('rast_fark_yil_t_ham') for r in R]; rf = [r.get('rast_fark_ham') for r in R]
                    oy = [sum(v > 0 for v in r.get('on_yil_ham', {}).values()) if r else None for r in R]
                    dd = [p.get('dusus_ham') for p in P]; pay = [p['donem45_arti_n'] / p['donem45_n'] if p.get('donem45_n') else None for p in P]
                    m45 = sum(pay) / 3 if None not in pay else None
                    s1 = all(x is not None and x > 0 for x in rf); s2 = all(x is not None and x >= 2 for x in t)
                    s3 = all(x is not None and x >= 3 for x in oy); s4 = all(x is not None and x >= SPY_DD for x in dd); s5 = m45 is not None and m45 >= 0.60
                    o[f'{ar} {tur} {su} {c}'] = dict(n=[x.get('n') for x in O], t_ham=t, rast_fark_ham=rf, on_yil_arti=oy,
                                                    pf_yillik_ham=[p.get('yillik_ham') for p in P], dusus_ham=dd, pay45=pay, m45=m45,
                                                    sartlar=[s1, s2, s3, s4, s5], aday=bool(s1 and s2 and s3 and s4 and s5),
                                                    esler=[x.get('esler') for x in O])
    return o


if __name__ == '__main__':
    D0 = veri(); DU = pd.read_csv(os.path.join(HERE, 'sp500_fiyat_durum.csv.gz'), parse_dates=['bas', 'bit'])
    T2 = sorted(DU[DU.fiyatli].t.unique()); D2 = V.u2_veri([t for t in T2 if t not in D0])
    out = dict(aciklama=__doc__.split('\n')[0], eş=NES, veri_sha=V.veri_ozeti({**D2, **D0}), tohum={})
    print('girdi sha256', out['veri_sha'], flush=True)
    for th in TOHUM:
        t0 = time.time(); V._VERI.clear(); V._VERI.update(D0=D0, D2=D2)
        fn = f'/tmp/s61_50es_{th}.json'; V.main('fork', fn, tohum=th, nrast=NES, evrenler=('U2',))
        Z = degerlendir(json.load(open(fn))['sonuc']); out['tohum'][th] = Z
        print('tohum', th, 'süre sn', round(time.time() - t0), 'aday', [k for k, x in Z.items() if x['aday']], flush=True)
    ks = list(out['tohum'][TOHUM[0]])
    out['ozet'] = {k: dict(aday_tohum=sum(out['tohum'][th][k]['aday'] for th in TOHUM),
                           t_min=min((x for th in TOHUM for x in out['tohum'][th][k]['t_ham'] if x is not None), default=None),
                           t_max=max((x for th in TOHUM for x in out['tohum'][th][k]['t_ham'] if x is not None), default=None)) for k in ks}
    out['saglam'] = [k for k in ks if out['ozet'][k]['aday_tohum'] == len(TOHUM)]
    print('sağlam (3/3 tohum)', out['saglam'], flush=True)
    for k in ks: print(k, out['ozet'][k], flush=True)
    json.dump(out, open(os.path.join(HERE, 'sonuc_s61_50es.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
