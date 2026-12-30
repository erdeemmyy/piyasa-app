"""Sınama 59 tanı (Genel Müdür 30 Ara): vektörel #33 kopyası ile birebir fonksiyon (saglam_olusum) arasındaki aday farkının nedeni.
Her hissede TÜM faz-0 günlerinde iki yön denetlenir; fark nedenleri sayılır. Çıktı: sonuc_s59_tani.json."""
import os, sys, json, concurrent.futures as cf, math
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import s59_daralan_taban as S


def neden(w):
    """w: 21 mumluk pencere → fonksiyonun reddettiği veri kalitesi nedeni (yoksa None)."""
    b = w.iloc[-21:]; base = b.iloc[:-1]
    if not all(math.isfinite(x) and x > 0 for x in b[['Low', 'High', 'Close']].to_numpy().flat): return 'fiyat sıfır/eksik'
    if (b.Low > b.Close).any() or (b.High < b.Close).any(): return 'düşük>kapanış ya da yüksek<kapanış'
    if not all(math.isfinite(x) and x > 0 for x in base.Volume): return 'tabanda sıfır/eksik hacim'
    if not (w.index.is_monotonic_increasing and w.index.is_unique): return 'tarih sırası'
    return None


def bir(args):
    import trade_engine as TE
    t, d, spy, gf = args; say = {}; ornek = []
    try:
        out, _ = S.yeni_kurulumlar((t, d, spy, gf))
        V = {o['gun']: o for o in out if o['siki']}
        dd = TE.ind(d[['Open', 'High', 'Low', 'Close', 'Volume']].dropna())
        for g, o in V.items():
            j = dd.index.get_loc(g); r = S.saglam_olusum(dd.iloc[j - 20:j + 1])
            if r and abs(r[0]['stop'] - o['stop']) < 1e-6: k = 'aynı'
            elif r: k = 'stop/puan farklı'
            else: k = neden(dd.iloc[j - 20:j + 1]) or 'fonksiyon reddetti (başka)'
            say[k] = say.get(k, 0) + 1
            if k not in ('aynı',) and len(ornek) < 3: ornek.append((t, str(g.date()), k))
    except Exception as ex:
        say['hata'] = 1; print('hata', t, type(ex).__name__, ex, flush=True)
    return say, ornek


def main():
    from tarihsel_sinama import veri
    import sp500_yarim as SY
    D0 = veri(); spy = D0['SPY']; gf = {g for g in spy.index[0::3] if g >= SY.BAS}
    T = [t for t in D0 if t != 'SPY']; top = {}; orn = []
    with cf.ProcessPoolExecutor() as ex:
        for s_, o_ in ex.map(bir, [(t, D0[t], spy, gf) for t in T], chunksize=4):
            for k, v in s_.items(): top[k] = top.get(k, 0) + v
            orn += o_
    out = dict(evren='U0 faz0 (vektörel adayların hepsi, ters yön sentetik denetimde 0)', sayim=top, ornek=orn[:40])
    print(json.dumps(out, ensure_ascii=False), flush=True)
    json.dump(out, open(os.path.join(HERE, 'sonuc_s59_tani.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
