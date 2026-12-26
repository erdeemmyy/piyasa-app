"""Motor-ABD sınaması 24 (erdem 18 Ara: "formasyonları uygunsa trade'e at öneri olarak"): ts_sinama'da dört on yılda da artı çıkan formasyonlar
(düşen kama / alçalan üçgen / daralan üçgen yukarı kırılımı, yeni yukarı boşluk) işlem listelerine kurulum kaynağı olarak girerse ne olur?
İşlem kuralı yayındaki gibi: kapanışta AL, gerçekçi stop (açılış boşluğu), %0,2 maliyet.
  2 hafta = kirilim_sinama.oyna 10 gün (yarı H1, hedefte EMA20 üstü devam, süre sonu kârda uzatma);
  2 ay   = odak_sinama.oyna_o 60 gün (hedefler ×1,5, yarı satış yok), SPY 200 altında AL yok, tarama günü yalnız 1. kurulum.
Formasyon kurulumu: giriş = kırılım kapanışı; stop = alt çizgi (boşlukta boşluğun alt kenarı) − 0,1 ATR, risk 1-3,5 ATR'ye sınırlı;
H2 = giriş + max(formasyon yüksekliği, 2R) (boşlukta 2,5R), H1 = yarı yol. Tarama 3 işlem gününde bir (topn_sinama ile aynı günler), kırılım son 3 mumda.
Evren filtresi uygulamadaki gibi (ATR% ≥ 2 ve beta ≥ 1 ya da ATR% ≥ 3,5). Mevcut kurulumlar: islemler_topn.csv.gz (aynı günler).
Karşılaştırma (gerçek kullanım: her taramada hacim sırasıyla ilk 3 / ilk 1): yalnız mevcut vs mevcut + formasyon, on yıllara göre.
Çıktı: sinama_abd/sonuc_ts_islem.json, islemler_ts.csv.gz"""
import os, sys, json, time, datetime as dt, concurrent.futures as cf, warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(HERE); sys.path.insert(0, ENG); sys.path.insert(0, HERE); os.chdir(ENG)
import ts_formasyon as F
import kisa_sinama as K
from tarihsel_sinama import veri
from kirilim_sinama import oyna
from odak_sinama import oyna_o
TE = K.TE
IYI = {'Düşen kama', 'Alçalan üçgen', 'Daralan üçgen', 'Doldurulmamış yukarı boşluk'}
MEV = None


def hisse(args):
    t, d, spy, gunler = args; out = []; mev = []
    try:
        dd = TE.ind(d); A = F.diziler(d); n = len(dd); at = A['ATR']; C = A['C']
        sp = spy.Close; x = pd.concat([d.Close.pct_change(), sp.pct_change()], axis=1).dropna(); x.columns = ['h', 'm']
        s200 = (sp > sp.rolling(200).mean())
        vma = dd.Volume.rolling(20).mean().shift(1).values
        gor = set()
        for j in range(300, n - 61):
            g = dd.index[j]
            if g not in gunler: continue
            atrp = float(at[j] / C[j] * 100); y = x[x.index <= g].iloc[-252:]
            bt = float(y.h.cov(y.m) / y.m.var()) if len(y) >= 120 else None
            if atrp < 2 or not ((bt is not None and bt >= 1) or atrp >= 3.5): continue
            a = max(0, j - 429); B = F.dilim(A, a, j + 1); R = []
            try: R = F.kama_ucgen(B) + F.bosluk(B)
            except Exception: R = []
            for r in R:
                if r['ad'] not in IYI and not r['ad'].startswith('Doldurulmamış yukarı'): continue
                if r['yon'] <= 0 or r['gun'] < len(B['C']) - 3: continue
                if r['durum'] not in ('kırılım', 'açık'): continue
                k_ = a + r['gun']
                if (r['ad'], k_) in gor: continue
                gor.add((r['ad'], k_))
                e = float(C[j]); atj = float(at[j]); stop = float(r['alt']) - 0.1 * atj
                risk = min(max(e - stop, 1.0 * atj), 3.5 * atj); stop = e - risk
                t2 = e + (2.5 * risk if r['tur'] == 'bosluk' else max(float(r['yuk'] or 0), 2 * risk)); t1 = e + 0.5 * (t2 - e)
                k = dict(t=t, gun=str(g.date()), entry=e, stop=stop, t1=t1, t2=t2, ref=e, kaynak=r['ad'], hacim=float(dd.Volume.iloc[j] / vma[j]) if vma[j] > 0 else None,
                         spy200=bool(s200.asof(g)))
                k['V1_10'] = oyna(dict(k), dd, 10, True, False)[0]
                k['V1_40'] = oyna(dict(k), dd, 40, True, False)[0]
                r60 = oyna_o(dict(k), dd); k['O60'] = r60[0] if r60 else None
                out.append(k)
        # mevcut kurulumlar için 60 günlük odaklı sonuç (csv'de yok)
        if MEV is not None:
            for _, row in MEV[MEV.t == t].iterrows():
                k = dict(t=t, gun=row.gun, entry=row.entry, stop=row.stop, t1=row.t1, t2=row.t2, ref=row.ref)
                g = pd.Timestamp(row.gun)
                r60 = oyna_o(k, dd); mev.append(dict(t=t, gun=row.gun, O60=r60[0] if r60 else None, spy200=bool(s200.asof(g))))
    except Exception as ex: print('hata', t, type(ex).__name__, ex)
    return out, mev


def sec(Y, c, N, filt=None):
    Y = Y.copy(); Y[c] = pd.to_numeric(Y[c], errors='coerce'); Y = Y.dropna(subset=[c])
    if filt is not None: Y = Y[filt(Y)]
    Y = Y.copy(); Y['hk'] = Y.hacim.fillna(0)
    r = Y.groupby('gun').hk.rank(ascending=False, method='first')
    tp = Y[r <= N]
    return tp


def ozet(tp, c):
    tp = tp.copy(); tp[c] = pd.to_numeric(tp[c], errors='coerce'); tp = tp.dropna(subset=[c])
    if not len(tp): return dict(n=0)
    gm = tp.groupby('gun')[c].mean()
    o = dict(n=int(len(tp)), gun=int(len(gm)), R=round(float(tp[c].mean()), 3), se=round(float(tp[c].std() / np.sqrt(len(tp))), 3), kazan=round(float((tp[c] > 0).mean()), 3))
    o['on'] = {f'{y}0lar': round(float(tp[tp.gun.str[:3] == y][c].mean()), 3) for y in ('199', '200', '201', '202') if (tp.gun.str[:3] == y).sum() >= 20}
    return o


def main():
    global MEV
    t0 = time.time(); D = veri(); spy = D['SPY']; gunler = set(spy.index[::3])
    MEV = pd.read_csv(os.path.join(HERE, 'islemler_topn.csv.gz'))
    gun_mev = set(MEV.gun)
    O = []; M = []
    with cf.ProcessPoolExecutor() as ex:
        for o, m in ex.map(hisse, [(t, D[t], spy, gunler) for t in D if t != 'SPY'], chunksize=2): O += o; M += m
    X = pd.DataFrame(O); X.to_csv(os.path.join(HERE, 'islemler_ts.csv.gz'), index=False)
    Mdf = pd.DataFrame(M) if M else pd.DataFrame(columns=['t', 'gun', 'O60', 'spy200'])
    Mv = MEV.merge(Mdf, on=['t', 'gun'], how='left'); Mv['kaynak'] = 'mevcut'
    Mv[['t', 'gun', 'hacim', 'O60', 'spy200']].to_csv(os.path.join(HERE, 'islemler_ts_mev.csv.gz'), index=False)
    X = X[X.gun.isin(gun_mev)] if len(X) else X                                   # aynı tarama günleri
    H = pd.concat([Mv[['t', 'gun', 'hacim', 'V1_10', 'V1_40', 'O60', 'spy200', 'kaynak']], X[['t', 'gun', 'hacim', 'V1_10', 'V1_40', 'O60', 'spy200', 'kaynak']]], ignore_index=True)
    H = H.drop_duplicates(['t', 'gun'], keep='first')                             # aynı hisse aynı gün: mevcut kurulum önce
    res = dict(tarih=str(dt.date.today()), sure_sn=int(time.time() - t0), formasyon_kurulum=int(len(X)), mevcut_kurulum=int(len(Mv)))
    res['formasyon_hepsi'] = {kn: {c: ozet(X[X.kaynak == kn], c) for c in ('V1_10', 'V1_40', 'O60')} for kn in sorted(X.kaynak.unique())} if len(X) else {}
    res['mevcut_hepsi'] = {c: ozet(Mv, c) for c in ('V1_10', 'V1_40', 'O60')}
    Mo = H[H.kaynak == 'mevcut']
    res['iki_hafta_ilk3'] = dict(mevcut=ozet(sec(Mo, 'V1_10', 3), 'V1_10'), birlikte=ozet(sec(H, 'V1_10', 3), 'V1_10'),
                                 formasyon_payi=round(float((sec(H, 'V1_10', 3).kaynak != 'mevcut').mean()), 3))
    f200 = lambda Y: Y.spy200 == True
    res['iki_ay_odak_ilk1'] = dict(mevcut=ozet(sec(Mo, 'O60', 1, f200), 'O60'), birlikte=ozet(sec(H, 'O60', 1, f200), 'O60'),
                                   formasyon_payi=round(float((sec(H, 'O60', 1, f200).kaynak != 'mevcut').mean()), 3))
    K3 = ['Düşen kama', 'Alçalan üçgen', 'Daralan üçgen']                       # boşluksuz (2 haftada en iyi seçenek)
    H3 = H[(H.kaynak == 'mevcut') | H.kaynak.isin(K3)]
    res['iki_hafta_ilk3_bosluksuz'] = ozet(sec(H3, 'V1_10', 3), 'V1_10')
    res['iki_ay_odak_ilk1_bosluksuz'] = ozet(sec(H3, 'O60', 1, f200), 'O60')
    for kn in K3: res['iki_ay_odak_ilk1_' + kn] = ozet(sec(H[(H.kaynak == 'mevcut') | (H.kaynak == kn)], 'O60', 1, f200), 'O60')
    res['iki_ay_40g_ilk3'] = dict(mevcut=ozet(sec(Mo, 'V1_40', 3), 'V1_40'), birlikte=ozet(sec(H, 'V1_40', 3), 'V1_40'))
    json.dump(res, open(os.path.join(HERE, 'sonuc_ts_islem.json'), 'w'), ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != 'formasyon_hepsi'}, ensure_ascii=False))
    for kn, z in res['formasyon_hepsi'].items(): print(kn, {c: (v.get('n'), v.get('R'), v.get('on')) for c, v in z.items()})


if __name__ == '__main__':
    main()
