"""Para planı ızgarası (mevduat/altın/ABD/BIST/gümüş, %10 adım, toplam %100 → 1001 karışım), TL ve dolar, 2005-2026, yıllık dengeleme.
modlar.py ile aynı veri ve yöntem; gümüş = SI=F × USD/TRY (erdem 18 Ara 2026: "BIST ABD faiz altın gümüş").
Anahtar "m-a-u-b-g" (onluk). olas[k][n] = [dönem sayısı, P(yıllık ≥ %0), …, P(yıllık ≥ %60)]: dolar, n yıl tutulan aylık başlangıçlı dönemler;
olas_tl aynısı TL cinsinden (tutar ₺ girilince hedef ve ihtimal ₺, erdem 18 Ara).
Uygulamanın seçim kuralı (docs/portfoy-araci.js secK, KURAL B) burada da çalıştırılır; hiçbir süre/beklenti/modda seçilemeyen karışımlar dosyaya yazılmaz
(seçim sonucu aynı kalır, dosya küçülür). Çalıştır: cd engine && python portfoy_araci/izgara.py"""
import json, os, sys, itertools
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import modlar as M
from sinama import karisim, px

ALAN = ['yillik', 'en_buyuk_dusus', 'en_kotu_1y', 'mevduati_gecti_1y', 'mevduati_gecti_5y', 'usd_yillik', 'usd_en_buyuk_dusus', 'usd_en_kotu_1y',
        'usd_kotu_1y_tut', 'usd_zarar_1y', 'usd_kotu_3y_tut', 'usd_zarar_3y', 'usd_kotu_5y_tut', 'usd_zarar_5y', 'usd_kotu_10y_tut', 'usd_zarar_10y',
        'tl_kotu_1y_tut', 'tl_zarar_1y', 'tl_kotu_3y_tut', 'tl_zarar_3y', 'tl_kotu_5y_tut', 'tl_zarar_5y', 'tl_kotu_10y_tut', 'tl_zarar_10y']
ESIK = 61   # P(yıllık ≥ %0 … %60)
SURE_N = (1, 3, 5, 10)   # uygulamadaki süre seçeneklerinin tutma yılı (SV)

def hesapla():
    R, dep, u = M.veri(); du = dep / u
    gm = (px('SI=F').reindex(R.index, method='ffill') * u).pct_change().fillna(0)
    R = R.assign(gumus=gm)
    out, olas, olt = {}, {}, {}
    for m, a, ua, b in itertools.product(range(11), repeat=4):
        g = 10 - m - a - ua - b
        if g < 0: continue
        k = f'{m}-{a}-{ua}-{b}-{g}'
        v = karisim(R, dict(mevduat=m / 10, altin=a / 10, abd=ua / 10, bist=b / 10, gumus=g / 10)); o = M.ozet(v, dep); q = M.ozet(v / u, du)
        ek = []
        for seri, D in (((v / u), olas), (v, olt)):
            ay = seri.resample('ME').last(); D[k] = {}
            for n in SURE_N:
                x = (ay.shift(-12 * n) / ay - 1).dropna(); ek += [round(100 * float(x.min()), 1), round(100 * float((x < 0).mean()), 1)]
                yl = (1 + x) ** (1 / n) - 1
                D[k][str(n)] = [len(yl)] + [int(round(100 * float((yl >= t / 100).mean()))) for t in range(ESIK)]
        out[k] = [float(o['yillik']), float(o['en_buyuk_dusus']), float(o['en_kotu_1y']), float(o['mevduati_gecti_1y']), float(o['mevduati_gecti_5y']),
                  float(q['yillik']), float(q['en_buyuk_dusus']), float(q['en_kotu_1y'])] + ek
    return out, olas, olt, f"{R.index[0].year}-{R.index[-1].year}"

def secilenler(out, olas, olt):
    """secK (KURAL B) ile seçilebilen her anahtar + en yüksek ihtimalli + en yüksek getirili, dolar ve TL için (JS'teki seçimle aynı sonucu korur)."""
    K = list(out); idd, itl = ALAN.index('usd_en_buyuk_dusus'), ALAN.index('en_buyuk_dusus')
    ri = np.array([min(out[k][idd], out[k][itl]) for k in K])
    pp = [list(map(int, k.split('-'))) for k in K]
    da = np.array([q[0] == 0 and q[3] == 0 and q[4] == 0 for q in pp])   # Dolar + Altın modu
    ya = np.array([q[3] == 0 for q in pp]); yb = np.array([q[2] == 0 for q in pp])   # piyasa seçeneği: yalnız ABD / yalnız BIST
    Bs = np.round(np.arange(1, 100 * ESIK + 1) / 100, 2)   # %0,01 … %61 (giriş yüzdenin yüzde biri; %60 üstü sabit)
    S = {'10-0-0-0-0'}   # TL mevduat tek başına (bugünkü faiz hedefi karşılıyorsa)
    for O, iy in ((olas, ALAN.index('usd_yillik')), (olt, ALAN.index('yillik'))):
        yu = np.array([out[k][iy] for k in K])
        for n in SURE_N:
            A = np.array([O[k][str(n)][1:] for k in K], dtype=float)
            for B in Bs:
                if B >= ESIK - 1: P = A[:, ESIK - 1]
                else:
                    t = int(np.floor(B)); f = B - t; P = A[:, t] + (A[:, t + 1] - A[:, t]) * f
                for msk in (np.ones(len(K), bool), da, ya, yb):
                    idx = np.where(msk)[0]; S.add(K[idx[np.argmax(yu[idx])]])
                    if not (yu[idx] >= B).any(): continue
                    Pi = P[idx]; mx = Pi.max(); S.add(K[idx[np.argmax(Pi)]])
                    h = idx[Pi >= mx - 5]; best = h[0]
                    for j in h[1:]:
                        if ri[j] > ri[best] or (ri[j] == ri[best] and P[j] > P[best]): best = j
                    S.add(K[best])
    return S

def main():
    out, olas, olt, donem = hesapla()
    json.dump(dict(out=out, olas=olas, olt=olt, donem=donem), open('/tmp/izgara_ham.json', 'w'))
    S = secilenler(out, olas, olt)
    keep = [k for k in out if k in S]   # sıra korunur (JS reduce eşitlikte ilkini tutar)
    json.dump(dict(alanlar=ALAN, donem=donem, ızgara={k: out[k] for k in keep}, olas={k: olas[k] for k in keep}, olas_tl={k: olt[k] for k in keep}, toplam=len(out)),
              open(os.path.join(M.ENG, 'portfoy_araci', 'izgara.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    print(len(out), 'karışım,', len(keep), 'seçilebilir')
    for k in keep[:40]: print(k, out[k][5], out[k][6])

def sadece_secim():
    """Ham sonuçtan (/tmp/izgara_ham.json, main yazar) yalnız seçimi yeniden yap: seçim kuralı değişince sınamayı tekrar koşmadan."""
    H = json.load(open('/tmp/izgara_ham.json')); out, olas, olt = H['out'], H['olas'], H['olt']
    S = secilenler(out, olas, olt); keep = [k for k in out if k in S]
    json.dump(dict(alanlar=ALAN, donem=H['donem'], ızgara={k: out[k] for k in keep}, olas={k: olas[k] for k in keep}, olas_tl={k: olt[k] for k in keep}, toplam=len(out)),
              open(os.path.join(M.ENG, 'portfoy_araci', 'izgara.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    print(len(out), 'karışım,', len(keep), 'seçilebilir')

if __name__ == '__main__':
    sadece_secim() if '--secim' in sys.argv else main()
