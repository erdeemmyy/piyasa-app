"""Analiz sağlık denetimi (ChatGPT denetimi issue #1, D08; Yayın Direktörü, 19 Ara 2026).

İki aşama, ikisi de run_all.sh'den çağrılır:
  python saglik.py indirme          wl_data.py'den hemen sonra: beklenen / gelen ABD sembol sayısı.
                                    Gelen, beklenenin %90'ından azsa analiz durur (yayın yapılmaz, site dünkü veriyle kalır).
  python saglik.py son <docs/data>  Analizin sonunda, motor durum dosyaları kaydedilmeden önce:
                                    ABD, BIST, kripto summary.json var mı ve satır sayısı alt sınırın üstünde mi.
                                    Eksik ya da alt sınırın altındaysa analiz durur. Yok sayılabilen adımların hataları
                                    (run_all.sh 'opt' ile çalıştırılanlar) uyarı olarak yazılır, analizi durdurmaz.
                                    Sonuç <docs/data>/saglik.json'a yazılır (yalnız sayılar ve adım adları; kişisel veri yok).
Çıkış kodu: 0 = yayınlanabilir, 1 = yayınlanmamalı.
"""
import json, os, sys, datetime as dt

HERE = os.path.dirname(os.path.abspath(__file__))
HATA_DOSYA = os.path.join(HERE, '.adim_hatalari')   # run_all.sh opt() buraya yazar
ORAN_ALT = 0.90                                     # ABD günlük veri: beklenenin en az %90'ı (19 Ara: 719/740 = %97)
SATIR_ALT = {'abd': 500, 'bist': 450, 'kripto': 550}  # 19 Ara: ABD 600, BIST 583, kripto 734 satır


def hata(m): print(f'::error::{m}', flush=True)
def uyari(m): print(f'::warning::{m}', flush=True)


def beklenen_abd():
    sys.path.insert(0, HERE)
    from wl_list import WL, SCAN, MACRO
    from etf_map import ETF_UNIV
    return list(dict.fromkeys(WL + SCAN + MACRO + ['QQQ', 'SPY'] + list(ETF_UNIV)))


def indirme():
    try:
        T = beklenen_abd()
    except Exception as ex:
        hata(f'beklenen sembol listesi okunamadı: {type(ex).__name__}'); return 1
    try:
        import pandas as pd
        D = pd.read_pickle(os.path.join(HERE, 'wl_daily.pkl'))
    except Exception as ex:
        hata(f'wl_daily.pkl okunamadı: {type(ex).__name__}'); return 1
    n, g = len(T), sum(1 for t in T if t in D)
    oran = g / n if n else 0.0
    print(f'sağlık: ABD günlük veri beklenen {n} · gelen {g} · oran {oran:.1%} · alt sınır {ORAN_ALT:.0%}', flush=True)
    if n == 0 or oran < ORAN_ALT:
        hata(f'ABD günlük veri eksik: {g}/{n} sembol geldi (alt sınır %{int(ORAN_ALT * 100)}). Analiz durduruldu, yayın yapılmadı.')
        return 1
    eksik = [t for t in T if t not in D]
    if eksik: print(f'  gelmeyen ({len(eksik)}):', ' '.join(eksik[:40]) + (' …' if len(eksik) > 40 else ''), flush=True)
    return 0


def satir_say(fn):
    """summary.json satır sayısı; dosya yoksa ya da bozuksa None."""
    try:
        with open(fn, encoding='utf-8') as f: j = json.load(f)
        r = j.get('rows')
        return len(r) if isinstance(r, list) else None
    except (OSError, ValueError, AttributeError):
        return None


def son(kok):
    yol = {'abd': os.path.join(kok, 'summary.json'), 'bist': os.path.join(kok, 'bist', 'summary.json'),
           'kripto': os.path.join(kok, 'kripto', 'summary.json')}
    say, kotu = {}, []
    for pz, fn in yol.items():
        n = satir_say(fn); say[pz] = n
        if n is None: kotu.append(f'{pz} summary.json yok ya da okunamadı')
        elif n < SATIR_ALT[pz]: kotu.append(f'{pz} {n} satır (alt sınır {SATIR_ALT[pz]})')
    adim = []
    try:
        with open(HATA_DOSYA, encoding='utf-8') as f: adim = [x.strip() for x in f if x.strip()]
    except OSError:
        pass
    print('sağlık: satır', ' · '.join(f'{k} {v}' for k, v in say.items()), '· hatalı (yok sayılan) adım', len(adim), flush=True)
    for a in adim: uyari(f'adım çalışmadı (önbellek/eski veri kullanıldı ya da bu bölüm boş): {a}')
    durum = 'tamam' if not kotu else 'durdu'
    try:
        os.makedirs(kok, exist_ok=True)
        with open(os.path.join(kok, 'saglik.json'), 'w', encoding='utf-8') as f:
            json.dump(dict(built=dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%MZ'), durum=durum, satir=say,
                           alt_sinir=SATIR_ALT, hatali_adim=adim, eksik=kotu), f, ensure_ascii=False, separators=(',', ':'))
    except OSError as ex:
        uyari(f'saglik.json yazılamadı: {type(ex).__name__}')
    if kotu:
        for k in kotu: hata(f'pazar verisi eksik: {k}. Analiz durduruldu, yayın yapılmadı.')
        return 1
    return 0


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['indirme']: sys.exit(indirme())
    if a[:1] == ['son'] and len(a) == 2: sys.exit(son(a[1]))
    print('kullanım: saglik.py indirme | saglik.py son <docs/data>'); sys.exit(2)
