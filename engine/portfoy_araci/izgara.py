"""Para planı: kullanıcının kendi oranları için sınama ızgarası (mevduat/altın/ABD/BIST, %10 adım, toplam %100 → 286 karışım).
modlar.py ile aynı veri ve yöntem (TL, 2005-2026, yıllık dengeleme, çıta TL mevduat). Çıktı izgara.json: anahtar "m-a-u-b" (onluk).
Çalıştır: cd engine && python portfoy_araci/izgara.py"""
import json, os, sys, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import modlar as M
from sinama import karisim

def main():
    R, dep = M.veri()
    out = {}
    for m, a, u in itertools.product(range(11), repeat=3):
        b = 10 - m - a - u
        if b < 0: continue
        w = dict(mevduat=m / 10, altin=a / 10, abd=u / 10, bist=b / 10)
        o = M.ozet(karisim(R, w), dep)
        out[f'{m}-{a}-{u}-{b}'] = [o['yillik'], o['en_buyuk_dusus'], o['en_kotu_1y'], o['mevduati_gecti_1y'], o['mevduati_gecti_5y']]
    json.dump(dict(alanlar=['yillik', 'en_buyuk_dusus', 'en_kotu_1y', 'mevduati_gecti_1y', 'mevduati_gecti_5y'], ızgara=out), open(os.path.join(M.ENG, 'portfoy_araci', 'izgara.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    print(len(out))
    for k in ('0-0-0-10', '10-0-0-0', '2-3-2-3', '0-5-5-0', '0-3-5-2'): print(k, out[k])
    best = sorted(out.items(), key=lambda kv: -kv[1][0])[:5]; print('en yüksek', best)

if __name__ == '__main__':
    main()
