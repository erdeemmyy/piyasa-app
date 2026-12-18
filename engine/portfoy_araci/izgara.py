"""Para planı: kullanıcının kendi oranları için sınama ızgarası (mevduat/altın/ABD/BIST, %10 adım, toplam %100 → 286 karışım).
modlar.py ile aynı veri ve yöntem (TL, 2005-2026, yıllık dengeleme, çıta TL mevduat). Çıktı izgara.json: anahtar "m-a-u-b" (onluk).
Çalıştır: cd engine && python portfoy_araci/izgara.py"""
import json, os, sys, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import modlar as M
from sinama import karisim

def main():
    R, dep, u = M.veri(); du = dep / u
    out = {}; olas = {}   # olas[k][n] = [dönem sayısı, P(yıllık ≥ %0), …, P(yıllık ≥ %40)] (dolar, aylık başlangıçlı n yıllık dönemler)
    for m, a, ua in itertools.product(range(11), repeat=3):
        b = 10 - m - a - ua
        if b < 0: continue
        w = dict(mevduat=m / 10, altin=a / 10, abd=ua / 10, bist=b / 10)
        v = karisim(R, w); o = M.ozet(v, dep); q = M.ozet(v / u, du)
        ay = (v / u).resample('ME').last(); ek = []
        for n in (1, 3, 5, 10):   # n yıl tutunca, dolar: en kötü toplam getiri (%) ve zararla biten dönem oranı (%)
            x = (ay.shift(-12 * n) / ay - 1).dropna(); ek += [round(100 * float(x.min()), 1), round(100 * float((x < 0).mean()), 1)]
            yl = (1 + x) ** (1 / n) - 1   # yıllıklandırılmış getiri
            olas.setdefault(f'{m}-{a}-{ua}-{b}', {})[str(n)] = [len(yl)] + [int(round(100 * float((yl >= t / 100).mean()))) for t in range(0, 41)]
        out[f'{m}-{a}-{ua}-{b}'] = [o['yillik'], o['en_buyuk_dusus'], o['en_kotu_1y'], o['mevduati_gecti_1y'], o['mevduati_gecti_5y'], q['yillik'], q['en_buyuk_dusus'], q['en_kotu_1y']] + ek
    json.dump(dict(alanlar=['yillik', 'en_buyuk_dusus', 'en_kotu_1y', 'mevduati_gecti_1y', 'mevduati_gecti_5y', 'usd_yillik', 'usd_en_buyuk_dusus', 'usd_en_kotu_1y',
        'usd_kotu_1y_tut', 'usd_zarar_1y', 'usd_kotu_3y_tut', 'usd_zarar_3y', 'usd_kotu_5y_tut', 'usd_zarar_5y', 'usd_kotu_10y_tut', 'usd_zarar_10y'], donem=f"{R.index[0].year}-{R.index[-1].year}", ızgara=out, olas=olas), open(os.path.join(M.ENG, 'portfoy_araci', 'izgara.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    print(len(out))
    for k in ('0-0-0-10', '10-0-0-0', '2-3-2-3', '0-5-5-0', '0-3-5-2'): print(k, out[k])
    best = sorted(out.items(), key=lambda kv: -kv[1][0])[:5]; print('en yüksek', best)

if __name__ == '__main__':
    main()
