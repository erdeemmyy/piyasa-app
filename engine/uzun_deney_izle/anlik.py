"""Uzun vade deneme sepetleri (ChatGPT PR #16, dal deney/uzun-vade-coklu) · ileriye dönük kâğıt izleme, anlık görüntü.

Yalnız ölçüm: uygulamaya bağlı değil, PR birleştirilmez. Kural DONDURULDU:
uzun_deney_donuk.py = deney/uzun-vade-coklu 0c163476 engine/uzun_deney.py (git blob e82818d2), değiştirilmez.

Kullanım (geçici iş akışı içinde, canlı docs/data ile):
    python anlik.py <docs/data klasörü>
Çıktı: anlik/<close_date>.json · üç deneme sepeti + Uzun vade ana liste üyeleri, o günkü veriden.
"""
import hashlib
import importlib.util
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
DONUK = HERE / 'uzun_deney_donuk.py'
DONUK_BLOB = 'e82818d2f745438314c729f7a59d7d0446ad2a40'   # git blob kimliği (0c163476:engine/uzun_deney.py)
SEPETLER = ('base_without_news', 'score', 'same_news_universe_without_news')


def git_blob(yol):
    veri = Path(yol).read_bytes()
    return hashlib.sha1(b'blob %d\0' % len(veri) + veri).hexdigest()


def donuk_modul():
    if git_blob(DONUK) != DONUK_BLOB:
        raise RuntimeError('uzun_deney_donuk.py dondurulmuş kopyayla aynı değil; kural değişmiş olur')
    spec = importlib.util.spec_from_file_location('uzun_deney_donuk', DONUK)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def ana_liste(summary):
    uyeler = ((summary.get('longterm') or {}).get('members')) or []
    out = []
    for m in uyeler:
        t = m.get('t') if isinstance(m, dict) else None
        if isinstance(t, str) and t:
            out.append(dict(t=t, added=m.get('added'), close=m.get('close')))
    return out


def main(kok):
    kok = Path(kok)
    if not (kok / 'summary.json').is_file() or not (kok / 't').is_dir():
        raise SystemExit(f'veri klasörü eksik: {kok}')
    summary = json.loads((kok / 'summary.json').read_text(encoding='utf8'))
    mod = donuk_modul()
    # Dondurulmuş kod çıktısını docs/data'ya değil geçici bir kopyaya yazsın (canlı veriye dokunma).
    with tempfile.TemporaryDirectory() as tmp:
        tk = Path(tmp)
        shutil.copy2(kok / 'summary.json', tk / 'summary.json')
        os.symlink((kok / 't').resolve(), tk / 't')
        mod.build(tk)
        sonuc = json.loads((tk / 'uzun_deney.json').read_text(encoding='utf8'))
    sepet = sonuc['candidate_baskets']
    for k in SEPETLER:
        if k not in sepet:
            raise RuntimeError(f'sepet yok: {k}')
    rows = sonuc.get('rows') or {}
    kayit = dict(
        kaynak='deney/uzun-vade-coklu 0c163476 · engine/uzun_deney.py (blob e82818d2)',
        built=sonuc['built'], close=sonuc['close'],
        gozlem=len(rows), tam_skor=sum(r.get('score') is not None for r in rows.values()),
        sepetler={k: dict(hisseler=sorted(sepet[k]['weights']), agirlik=0.05, nakit=sepet[k]['cash'],
                          puan={t: rows[t].get(k if k != 'same_news_universe_without_news' else 'base_without_news')
                                for t in sepet[k]['weights']})
                  for k in SEPETLER},
        ana_liste=ana_liste(summary),
    )
    hedef = HERE / 'anlik' / f"{kayit['close']}.json"
    hedef.parent.mkdir(exist_ok=True)
    hedef.write_text(json.dumps(kayit, ensure_ascii=False, indent=1, allow_nan=False), encoding='utf8')
    print('yazıldı', hedef.name, {k: len(v['hisseler']) for k, v in kayit['sepetler'].items()}, 'ana liste', len(kayit['ana_liste']))


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('kullanım: python anlik.py <docs/data>')
    main(sys.argv[1])
