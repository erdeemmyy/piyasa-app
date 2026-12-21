"""ChatGPT 82b6772 (engine/chatgpt_spy500.py, deney/chatgpt-spy-500) ile kucuk500 emir emir karşılaştırması, 2010-2025.
ChatGPT'nin run() fonksiyonu AYNEN kopyalandı; yalnız emir kaydı için `log` satırları eklendi (hesaba dokunmaz).
  python engine/kucuk_hesap/karsilastir_chatgpt.py  → engine/kucuk_hesap/karsilastirma_chatgpt.csv + özet"""
import os, sys
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kucuk500 as K


def run(prices, year, timing, fee=1.5, log=None):
    cash, qty, peak, dd, orders = 500., 0., 500., 0., 0
    sample = prices.loc[str(year)]
    assert len(sample) > 200
    mode = last_weight = None
    for date, p in sample.items():
        if date.month != mode:
            mode = date.month
            history = prices.loc[prices.index < date]
            prev = history.groupby(history.index.to_period("M")).last().tail(10)
            assert len(prev) == 10
            weight = 0.5 if timing and prev.iloc[-1] < prev.mean() else 1.
            if weight != last_weight:
                equity = cash + qty * p
                delta = (weight * (equity - fee) - qty * p) / (1 + (.001 if weight * (equity - fee) >= qty * p else -.001) * weight)
                if abs(delta) > fee:
                    cash -= delta + abs(delta) * .001 + fee
                    qty += delta / p
                    orders += 1
                    if log is not None: log.append((date, 'al' if delta > 0 else 'sat', abs(delta / p), abs(delta), abs(delta) * .001 + fee))
                last_weight = weight
        if date == sample.index[-1]:
            if log is not None: log.append((date, 'sat', qty, qty * p, qty * p * .001 + fee))
            cash += qty * p * .999 - fee
            qty = 0.
            orders += 1
        assert cash >= -1e-7 and qty >= -1e-7
        nav = cash + qty * p
        peak = max(peak, nav)
        dd = min(dd, nav / peak - 1)
    return nav, dd, orders


def karsilastir():
    V = K.veri_oku(); S = K.stratejiler(V); satir = []
    for ad, tm in (('SPY al-tut', False), ('ChatGPT 10 ay trend (%50)', True)):
        for y in range(2010, 2026):
            lg = []; nav, dd, n = run(V['spy'], y, tm, log=lg)
            o = K.calistir(V, S[ad], f'{y}-01-01', f'{y}-12-31', yillik_kapat=True)
            bz = o['defter']
            for i in range(max(len(lg), len(bz))):
                a = lg[i] if i < len(lg) else (None,) * 5
                b = bz[i] if i < len(bz) else (None,) * 6
                satir.append(dict(yontem=ad, yil=y, sira=i + 1, chatgpt_gun=a[0], biz_gun=b[0], chatgpt_yon=a[1], biz_yon=b[2],
                                  chatgpt_tutar=None if a[3] is None else round(a[3], 4), biz_tutar=None if b[4] is None else float(b[4]),
                                  chatgpt_ucret=None if a[4] is None else round(a[4], 4), biz_ucret=None if b[5] is None else float(b[5]),
                                  chatgpt_son=round(nav, 4), biz_son=float(o['son'])))
    return pd.DataFrame(satir)


if __name__ == '__main__':
    T = karsilastir()
    T.to_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'karsilastirma_chatgpt.csv'), index=False)
    ayni_gun = (pd.to_datetime(T.chatgpt_gun) == pd.to_datetime(T.biz_gun)).mean()
    ayni_yon = (T.chatgpt_yon == T.biz_yon).mean()
    print('emir', len(T), 'aynı gün', round(ayni_gun, 4), 'aynı yön', round(ayni_yon, 4),
          'en büyük tutar farkı $', round((T.chatgpt_tutar - T.biz_tutar).abs().max(), 4),
          'en büyük ücret farkı $', round((T.chatgpt_ucret - T.biz_ucret).abs().max(), 4))
    Y = T.drop_duplicates(['yontem', 'yil'])
    print('yıl sonu fark $ en büyük', round((Y.chatgpt_son - Y.biz_son).abs().max(), 4))
