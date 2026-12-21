"""#17 bağımsız teyit (Algoritma sınama kolu, 21 Ara 2026): ChatGPT engine/sector17.py (83604f7c) sonuçlarını KENDİ sinyal ve hesap kodumuzla yeniden üret.
Yalnız araştırma, hiçbir şey bağlanmaz. ChatGPT'nin kodu çağrılmaz; yalnız aynı tanım (issue #17 metni) kullanılır:
- Evren: 9 sektör ETF (XLK XLF XLE XLV XLI XLY XLP XLU XLB), yahoo.csv (87303024) düzeltilmiş kapanış, 2010-2025.
- Karar: her çeyreğin ilk işlem günü (64 karar). Puan = önceki kapanış / 127 seans önceki kapanış (126 tamamlanmış getiri), t günü fiyatı kullanılmaz.
  Eşitlikte sembol adı. İşlem karar günü kapanışından.
- Eski kural: ilk iki; küme değişirse ikisi de satılır, yeni ikili alınır. Yeni kural (bant): elde olan ilk dörtte kaldıkça tutulur,
  çıkanın yerine en iyi sıradaki alınır. Kontrol (aynı ilk iki): elde olan ilk ikide kaldıkça tutulur, yalnız çıkan değişir.
- Para: kucuk500.Hesap (Decimal, adet 6 ondalık aşağı, ücret 1,50 $ + %0,10 → 0,01 $ ROUND_HALF_EVEN). Alım bütçesi her yeni ETF için
  (nakit / alınacak sayısı − sabit ücret) / (1 + oran); son günde hepsi satılır. Boşta nakit faizsiz.
  python engine/kucuk_hesap/sektor_teyit.py [yahoo.csv]   → engine/kucuk_hesap/sonuc_sektor_teyit.json"""
import os, sys, json
from decimal import Decimal as D
import numpy as np, pandas as pd

BURA = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BURA)
import kucuk500 as K

SEK = ['XLK', 'XLF', 'XLE', 'XLV', 'XLI', 'XLY', 'XLP', 'XLU', 'XLB']


def oku(yol):
    y = pd.read_csv(yol, index_col=0, parse_dates=True).sort_index()
    y = y[['SPY'] + SEK].loc['2009':'2025'].dropna(subset=['SPY'])
    if y[SEK + ['SPY']].loc['2010':].isna().any().any():
        raise ValueError('2010-2025 arasında eksik fiyat')
    return y


def kararlar(y):
    """{gün: sıralı sektör listesi}. Puan: konum i için fiyat[i-1] / fiyat[i-127]."""
    g = y.loc['2010':'2025'].index
    ilk = g[pd.Series(g.to_period('Q'), index=g).ne(pd.Series(g.to_period('Q'), index=g).shift()).values]
    pos = {d: k for k, d in enumerate(y.index)}; out = {}
    for d in ilk:
        i = pos[d]
        if i < 127:
            raise ValueError('126 getiri için yetersiz geçmiş')
        p = y[SEK].iloc[i - 1] / y[SEK].iloc[i - 127]
        out[d] = sorted(SEK, key=lambda s: (-p[s], s))
    return out


def hedef(elde, sira, kural):
    if kural == 'spy':
        return ['SPY']
    if kural == 'dokuz':
        return list(SEK)
    if kural == 'eski':
        return sira[:2]
    tut = [s for s in elde if s in sira[:4 if kural == 'bant' else 2]]
    return (tut + [s for s in sira if s not in tut])[:2]


def oyna(y, K_, kural, bas, bit, sabit=D('1.50'), oran=D('0.001'), pay=D('0')):
    """pay: alım başına ayrılan artık (ChatGPT sector17.py 1 sent kullanır; bizimki 0)."""
    K.UCRET_SABIT, K.UCRET_ORAN = sabit, oran
    try:
        g = y.loc[bas:bit]; h = K.Hesap(D('500.00')); ozs = []
        for j, d in enumerate(g.index):
            f = {s: K.dm(g.at[d, s]) for s in ['SPY'] + SEK}; h.gun = d
            son = j == len(g) - 1
            if son:
                for s in list(h.adet):
                    h.sat(s, h.adet[s], f[s])
            elif d in K_ or j == 0 and kural in ('spy', 'dokuz'):
                elde = list(h.adet)
                yeni = hedef(elde, K_.get(d, SEK), kural)
                if set(yeni) != set(elde):
                    for s in elde:
                        if s not in yeni or kural == 'eski':
                            h.sat(s, h.adet[s], f[s])
                    al = [s for s in yeni if s not in h.adet]
                    if al:
                        butce = (h.nakit / len(al) - sabit - pay) / (1 + oran)
                        for s in al:
                            if not h.al(s, butce, f[s]):
                                raise RuntimeError(f'alım yapılamadı {s} {d}')
            ozs.append(h.deger(f))
        if h.adet or h.nakit < 0:
            raise RuntimeError('dönem sonunda açık pozisyon ya da eksi nakit')
        return dict(son=h.nakit, emir=h.emir, ucret=h.ucret, ozs=pd.Series([float(x) for x in ozs], index=g.index))
    finally:
        K.UCRET_SABIT, K.UCRET_ORAN = D('1.50'), D('0.001')


def ozet(o):
    v = np.r_[500.0, o['ozs'].values]; yil = (o['ozs'].index[-1] - o['ozs'].index[0]).days / 365.25
    return dict(son=float(o['son']), emir=o['emir'], ucret=float(o['ucret']), yillik=round(100 * ((v[-1] / 500) ** (1 / yil) - 1), 2),
                dusus=round(100 * (v / np.maximum.accumulate(v) - 1).min(), 1))


def main(yol):
    y = oku(yol); K_ = kararlar(y)
    if len(K_) != 64:
        raise ValueError(f'64 karar bekleniyordu, {len(K_)}')
    S = {}
    for kural in ('spy', 'dokuz', 'eski', 'kontrol', 'bant'):
        S[kural] = ozet(oyna(y, K_, kural, '2010', '2025'))
        S[kural]['sabit_ucret_sifir'] = float(oyna(y, K_, kural, '2010', '2025', sabit=D('0'))['son'])
        S[kural]['ucretsiz'] = float(oyna(y, K_, kural, '2010', '2025', sabit=D('0'), oran=D('0'))['son'])
        S[kural]['yillik_sifirlama'] = {yl: float(oyna(y, K_, kural, str(yl), str(yl))['son']) for yl in range(2010, 2026)}
    A = pd.DataFrame({k: v['yillik_sifirlama'] for k, v in S.items()})
    out = dict(kurallar=S, medyan_yillik_sifirlama=A.median().round(2).to_dict(), bant_eskiyi_gecen_yil=int((A.bant > A.eski).sum()),
               spy_yi_gecen_yil=A.gt(A.spy, axis=0).sum().to_dict(), karar_sayisi=len(K_),
               ilk_karar=str(min(K_).date()), son_karar=str(max(K_).date()))
    with open(os.path.join(BURA, 'sonuc_sektor_teyit.json'), 'w', encoding='utf-8') as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1, default=str)
    return out, A


if __name__ == '__main__':
    o, A = main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(BURA), 'piyasa_yonu', 'data', 'yahoo.csv'))
    for k, v in o['kurallar'].items():
        print(k, {x: v[x] for x in ('son', 'emir', 'ucret', 'yillik', 'dusus', 'sabit_ucret_sifir', 'ucretsiz')})
    print('medyan', o['medyan_yillik_sifirlama'], 'bant>eski', o['bant_eskiyi_gecen_yil'])
