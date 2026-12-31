"""Sınama 61 fark tanısı (31 Ara, ChatGPT #33 yorum 8252503835): aynı sabit veriyle (tek indirme) üç sürüm:
v4b13 = 4b13b4c6 (vade = hissenin satır sayısı), vd8fa = d8faa92a (vade SPY takviminde), v7ee = 7ee71018 (vade ortak takvimde, SPY öncesi dahil).
(1) Olay düzeyi: her U2 hissesinde bir() çıktıları (çıkış tarihi ve getiri) sürümler arasında karşılaştırılır (giriş ≥ 1996-01-02).
(1b) Tam olay listesi: sınamanın süzgecinden (sinyal günü ≥ 1996-01-02 ve U2 üyesi) sonra her olayın kimliği, 9 çıkış tarihi ve getirisi sıralı
     tablo olarak; sürüm başına sha256, güncel sürümün tablosu s61_olaylar_U2.csv.gz.
(3) Tohum duyarlılığı: eş seçiminin RNG tohumu 61-66, aday listesi ve izlenen seçeneklerin t'si.
(2) Özet düzeyi: üç sürümün main()'i aynı veriyle koşulur, karar ölçüleri yan yana. Çıktı: sonuc_s61_fark.json."""
import os, sys, json, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import s61_v4b13 as V1, s61_vd8fa as V2, s61_v7ee as V3
import s61_uzun_taban as V0
import sp500_yarim as SY
from sp500_vix import uye_maskesi
import hashlib


def sha(x):
    return hashlib.sha256(x.encode()).hexdigest()
from tarihsel_sinama import veri

VS = {'v4b13': V1, 'vd8fa': V2, 'v7ee': V3}
IZLE = ('haftalik 12a ortalama_alti', 'aylik 6a ortalama_alti', 'aylik 12a sure', 'aylik 12a taban_alti', 'aylik 12a ortalama_alti')
TOHUM = (61, 62, 63, 64, 65, 66)
FZ = {'haftalik': ['W-MON', 'W-WED', 'W-FRI'], 'aylik': [0, 10, 20]}   # faz türü sınamadaki FAZ ile aynı (aylıkta sayı)


def karar(S):
    o = {}
    for ar, fz in FZ.items():
        for su in ('3a', '6a', '12a'):
            for c in ('sure', 'taban_alti', 'ortalama_alti'):
                O = [S[f'U2 {ar} {x}']['taban'] for x in fz]; R = [x.get(f'{su}_{c}') for x in O]
                if any(r is None or 'rast_fark' not in r for r in R): continue
                P = [x.get(f'portfoy_{su}_{c}') or {} for x in O]
                p45 = [p['donem45_arti_n'] / p['donem45_n'] if p.get('donem45_n') else None for p in P]
                # karar HAM değerlerle (31 Ara, #33 yorum 8256439275); ham alanı olmayan eski sürüm çıktısında yuvarlanmışa düşer ve 'ham' False yazılır
                H = all('rast_fark_yil_t_ham' in r for r in R) and all('dusus_ham' in p for p in P)
                tt = [r.get('rast_fark_yil_t_ham', r['rast_fark_yil_t']) for r in R]
                base = all(r.get('rast_fark_ham', r['rast_fark']) > 0 for r in R) and all(x is not None and x >= 2 for x in tt) \
                    and all(sum(v > 0 for v in r.get('on_yil_ham', r['on_yil']).values()) >= 3 for r in R)
                m = sum(p45) / 3 if None not in p45 else None
                aday = bool(base and m is not None and m >= 0.6 and all(p.get('dusus_ham', p.get('dusus', -999)) >= -55.2 for p in P))
                o[f'{ar} {su} {c}'] = dict(ham=H, t_ham=tt, t=[r['rast_fark_yil_t'] for r in R], n=[x['n'] for x in O], pf=[p.get('yillik') for p in P],
                                          dd=[p.get('dusus') for p in P], m45=m, aday=aday)
    return o


if __name__ == '__main__':
    D0 = veri(); spy = D0['SPY']; KESIM = spy.index[-1]
    DU = pd.read_csv(os.path.join(HERE, 'sp500_fiyat_durum.csv.gz'), parse_dates=['bas', 'bit'])
    T2 = sorted(DU[DU.fiyatli].t.unique()); D2 = V0.u2_veri([t for t in T2 if t not in D0]); D = {**D2, **D0}
    T2 = [t for t in T2 if t in D]
    TK = {'v4b13': spy.index, 'vd8fa': spy.index, 'v7ee': V3.ortak_takvim(spy.index, [x.index for x in D.values()])}
    out = dict(aciklama=__doc__.split('\n')[0], hisse=len(T2), spy_bas=str(spy.index[0].date()),
               spy_oncesi_seans=int((TK['v7ee'] < spy.index[0]).sum()), veri_sha=V0.veri_ozeti(D), olay={}, olay_tam={}, ornek={}, ozet={}, tohum={})
    TUM = []
    print('girdi sha256', out['veri_sha'], flush=True)
    # (1) olay düzeyi
    for ar, fz in FZ.items():
        for f in fz:
            ev = {}; tam = {}
            for v, M in VS.items():
                ev[v] = {}; sat = []
                for t in T2:
                    for r in M.bir((t, D[t], ar, f, KESIM, TK[v])):
                        if r['giris'] >= SY.BAS: ev[v][(t, str(r['giris'].date()), r['tur'])] = r['r']
                        sat.append(dict(t=t, gun=r['gun'], giris=r['giris'], tur=r['tur'], **{f'{h}_getiri': repr(x[0]) for h, x in sorted(r['r'].items())},
                                        **{f'{h}_cikis': x[1] for h, x in sorted(r['r'].items())}))
                # sınamanın kendi süzgeci: sinyal günü ≥ 1996-01-02 ve o gün U2 üyesi (main'deki uye_maskesi + SY.BAS ile aynı)
                E = pd.DataFrame(sat); E = E[E.gun >= SY.BAS]; E = E[uye_maskesi(E, DU)]
                E = E.sort_values(['t', 'gun', 'giris', 'tur']).reset_index(drop=True); E.insert(0, 'aralik', ar); E.insert(1, 'faz', f)
                tam[v] = E; out['olay_tam'].setdefault(f'{ar} {f}', {})[v] = dict(n=len(E), sha=sha(E.to_csv(index=False)))
            out['olay_tam'][f'{ar} {f}']['ayni'] = len({x['sha'] for x in out['olay_tam'][f'{ar} {f}'].values()}) == 1
            print('tam olay', ar, f, out['olay_tam'][f'{ar} {f}'], flush=True); TUM.append(tam['v7ee'])
            k0 = set(ev['v4b13']); st = dict(olay={v: len(ev[v]) for v in ev}, ayni_kume=all(set(ev[v]) == k0 for v in ev))
            for a, b in (('v4b13', 'vd8fa'), ('vd8fa', 'v7ee'), ('v4b13', 'v7ee')):
                ort = set(ev[a]) & set(ev[b]); fark = [(k, h) for k in ort for h in ev[a][k] if ev[a][k][h] != ev[b][k][h]]
                st[f'{a}~{b}'] = dict(ortak=len(ort), farkli_olay=len({k for k, _ in fark}), farkli_hucre=len(fark),
                                      gun_farki=int(sum(ev[a][k][h][1] != ev[b][k][h][1] for k, h in fark)))
                if fark: out['ornek'][f'{ar} {f} {a}~{b}'] = [dict(k=list(k), h=h, a=ev[a][k][h], b=ev[b][k][h], gun1=str(D[k[0]].index[0].date()))
                                                              for k, h in sorted(fark)[:8]]
            out['olay'][f'{ar} {f}'] = st; print(ar, f, json.dumps(st, default=str), flush=True)
    T = pd.concat(TUM, ignore_index=True); out['olay_tam_sha'] = sha(T.to_csv(index=False))
    T.to_csv(os.path.join(HERE, 's61_olaylar_U2.csv.gz'), index=False); print('tüm U2 olayları', len(T), 'sha256', out['olay_tam_sha'], flush=True)
    # (2) özet düzeyi, aynı veri
    for v, M in VS.items():
        M._VERI.clear(); M._VERI.update(D0=D0, D2=D2)
        fn = f'/tmp/s61_fark_{v}.json'; M.main('fork', fn)
        out['ozet'][v] = karar(json.load(open(fn))['sonuc'])
    for k in out['ozet']['v4b13']:
        a, b, c = (out['ozet'][v].get(k) for v in VS)
        if a != b or b != c: print('ÖZET FARK', k, a, b, c, flush=True)
    out['sonuc_sha'] = {v: hashlib.sha256(json.dumps(out['ozet'][v], sort_keys=True).encode()).hexdigest() for v in VS}
    out['olay_sha'] = hashlib.sha256(json.dumps(out['olay'], sort_keys=True, default=str).encode()).hexdigest()
    print('sonuç sha256', out['sonuc_sha'], 'olay sha256', out['olay_sha'], flush=True)
    # (3) eş seçimi tohum duyarlılığı: aynı veri, aynı kod (güncel), farklı RNG tohumu
    V0._VERI.clear(); V0._VERI.update(D0=D0, D2=D2)
    for th in TOHUM:
        fn = f'/tmp/s61_tohum_{th}.json'; V0.main('fork', fn, tohum=th); Z = karar(json.load(open(fn))['sonuc'])
        out['tohum'][th] = dict(aday=[k for k, x in Z.items() if x['aday']], t_ham={k: Z[k]['t_ham'] for k in IZLE}, m45={k: Z[k]['m45'] for k in IZLE},
                                sinirda=[k for k, x in Z.items() if any(1.95 <= y < 2.05 for y in x['t_ham'] if y is not None)])
        print('tohum', th, out['tohum'][th], flush=True)
    print('adaylar', {v: [k for k, x in out['ozet'][v].items() if x['aday']] for v in VS})
    json.dump(out, open(os.path.join(HERE, 'sonuc_s61_fark.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
