"""Sınama 52/53/55 sonuç dosyalarının 'ozet' bölümünü kayıtlı sonuçlardan yeniden üretir (issue #28 düzeltmesi, 25 Ara):
temel karar (fazN) ve üç şartla birleşik karar (fazN_uc_sartla) ayrı sütun. Sınama yeniden koşulmaz; yalnız kayıtlı karar + uc_sart okunur.
Kullanım: python sinama_abd/ozet_yeniden.py  (sonuc_saglam_kapanis*.json, sonuc_formasyon_program*.json)."""
import os, sys, glob, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)


def birlesik_karar(karar, uc):
    """saglam_kapanis.birlesik_karar ile aynı (o modülü içe aktarmak tüm sınama zincirini yükler)."""
    if karar != 'geçti': return karar
    if not isinstance(uc, dict) or uc.get('hata'): return 'geçmedi (üç şart)'
    s = [v for k, v in uc.items() if k.startswith('s')]
    ok = len(s) == 3 and all(isinstance(v, dict) and v.get('gecti') is True for v in s) and uc.get('ucu_gecti') is True
    return 'geçti' if ok else 'geçmedi (üç şart)'


def yeniden(d):
    oz = {}
    for fz, so in d.get('sonuc', {}).items():
        for k, o in so.items():
            if 'taban' in k.split(' · ')[-1] or not isinstance(o, dict) or 'karar' not in o and 'hata' not in o: continue
            bk = birlesik_karar(o.get('karar', 'hata'), o.get('uc_sart'))
            if 'karar' in o: o['karar_uc_sartla'] = bk          # ayrıntıdaki alan da aynı kuralla (issue #28, yorum 8079975559)
            v = oz.setdefault(k, {}); v[fz] = o.get('karar', 'hata'); v[f'{fz}_uc_sartla'] = bk
            uc = o.get('uc_sart') if isinstance(o.get('uc_sart'), dict) else {}
            for sk, ad in (('s1_maliyet2x', 's1_maliyet2x'), ('s2_45gun', 's2_45gun'), ('s3_kopya', 's3_kopya')):
                x = uc.get(sk) if isinstance(uc.get(sk), dict) else {}
                v[f'{fz}_{ad}'] = x.get('gecti')          # üç şart ayrı sütun (True/False/None)
    fl = sorted(d.get('sonuc', {}))
    for v in oz.values():
        tam = fl == ['faz0', 'faz1', 'faz2']
        v['uc_gunde_gecti'] = all(v.get(f) == 'geçti' for f in fl) if tam else None
        v['uc_gunde_gecti_uc_sartla'] = all(v.get(f'{f}_uc_sartla') == 'geçti' for f in fl) if tam else None
    d['ozet'] = oz; d['ozet_duzeltme'] = 'issue #28: fazN = temel karar, fazN_uc_sartla = üç şartla birleşik (ozet_yeniden.py)'
    return d


if __name__ == '__main__':
    for p in sorted(glob.glob(os.path.join(HERE, 'sonuc_saglam_kapanis*.json')) + glob.glob(os.path.join(HERE, 'sonuc_formasyon_program*.json'))):
        d = yeniden(json.load(open(p, encoding='utf-8')))
        json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        g = [(k, f) for k, v in d['ozet'].items() for f in ('faz0', 'faz1', 'faz2') if v.get(f) == 'geçti']
        print(os.path.basename(p), 'temel geçti:', len(g), '| üç şartla geçti:', sum(d['ozet'][k].get(f + '_uc_sartla') == 'geçti' for k, f in g))
