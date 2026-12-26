"""Motor-ABD sınaması 40: kaçan hisseler 2. tur (issue #22). 200 g altında ya da 20 g zirvesinden uzakta başlayan yükselişler için AYRI, YENİ yakalayıcı kural.
erdem 21 Ara 21:20 Z: "200 günlük ortalamanın altında ama ne indikatörler ya da parametreler çıkmış da onlar yükselmiş, nerde ne kaçıyoruz onları araştırın,
kural gevşetmeyin kural geliştirin". Mevcut kırılım kuralına dokunulmaz; aday kurallar canlı kurallara EK kurulum kaynağı olarak sınanır.

ÖN KAYIT (issue #22, sonuçtan önce yazıldı):
- Koşul (kosul): o günün kapanışı < SMA200 YA DA 20 g zirvesinin > 2 ATR altında. Evren: canlı evren (ATR% ≥ 2 ve (beta ≥ 1 ya da ATR% ≥ 3,5); beta 252 g, vektörel).
- Gün satırları: sınama tarama günleri (SPY takviminde 3 günde bir, faz 0), evren içi, kosul doğru, 1993+. Etiket hissenin kendi takviminden:
  2h = 10 seansta ≥ +%15 ve SPY'dan ≥ 10 puan fazla; 2a = 60 seansta ≥ +%30 ve SPY'dan ≥ 20 puan fazla. Taban oranı = kosul satırlarında etiket sıklığı.
- Dönem: A = sonucu (hissenin j+h seansı) 2009-12-31'e kadar biten; B = 2010-01-01 ve sonrası başlayan. Seçim YALNIZ A'da; B örneklem dışı, süzülmez.
- Göstergeler (ikili bayrak, eşikler önceden): hacim davranışı, dip yapısı, göreli güç dönüşü, oynaklık, bilanço/haber vekili (büyük boşluk), piyasa durumu (OZ2).
- A'da seçim: lift = P(olay | bayrak, kosul) / P(olay | kosul) ≥ 1,25, payı %3-%60, ortalama ileri getiri tabandan yüksek. En yüksek A lift'li 4 tekli +
  seçilenlerin ikili birleşimlerinden (A payı ≥ %1) en yüksek A lift'li 3 çift = liste başına en çok 7 veri adayı.
- Kendi adaylarım (veriye bakmadan, ayrı raporlanır): O1 200 g altında yükselen dip + hacimli 20 g zirve kırılımı; O2 kapitülasyon dönüşü;
  O3 piyasa düşüşünde göreli güçlü hisse; O4 EMA20 geri alma + MACD dönüşü + hacim.
- Kurulum: sinyal günü kapanışından sonra ertesi açılış girişi; stop = son 10 g dibi − 0,1 ATR (risk 1-3,5 ATR); hedefler canlı formasyonla aynı (_hedef).
  2h 10 g × 1 (H1'de yarı sat), 2a 60 g × 1,5. Sıralama: hacim katı (V / önceki 20 g ort.).
- Portföy (portfoy_mtm, açılış, bono, %0,2; 2h her taramada ilk 3, 2a 3 günde bir 1., %1 / %2 risk, SPY<200&<50g'de AL yok): canlı taban = canli_havuz.csv.gz.
  Biçimler: ek (canlı + yeni, hacim sırası), boşlukta (canlı önce, yeni yalnız boş kalırsa), yalnız yeni. Plasebo: aynı ay ve sayıda rastgele kosul satırı,
  ek ve yalnız biçiminde, 3 tekrar. Ölçüt "açıkça iyi": ek biçimi iki dönemde de tabandan iyi, B'de üç plasebonun en iyisinden iyi, en büyük düşüş ≤ taban + 5 puan.
- Nerede kaçırıyoruz: kacan_olay.csv.gz (Sınama 39 sürüm 3) kosul olayları liste, dönem, on yıl, ATR% dilimi, piyasa durumu, koşul türü ve büyüklüğe göre.
UYARI: bugünkü hisse listesi (batan şirket yok) dipten dönüş göstergelerini OLDUĞUNDAN İYİ gösterir; olumlu sonuç bile bu yanlılıkla birlikte okunmalı.
Çıktı: sonuc_kacan2.json (katı JSON), kacan2_aday.csv.gz (aday özetleri)."""
import os, sys, time, concurrent.futures as cf, warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(HERE); sys.path.insert(0, ENG); sys.path.insert(0, HERE)
import portfoy_mtm as PM
import rsi_uyum_sinama as RU
import trade_engine as TE
from kacan_havuz import gostergeler
from ger_kirilim_sinama import _hedef
from tarihsel_sinama import veri

SINIR, B_BAS, BAS = pd.Timestamp('2009-12-31'), pd.Timestamp('2010-01-01'), pd.Timestamp('1993-01-01')
ETIKET = {'2h': (10, 0.15, 0.10), '2a': (60, 0.30, 0.20)}
CKS = {'10_1.0_1_1': (10, 1.0, True, True), '60_1.5_0_1': (60, 1.5, False, True)}
LKEY = {'2h': '10_1.0_1_1', '2a': '60_1.5_0_1'}


def _rsi(c, n):
    d = c.diff(); u = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean(); a = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    return 100 - 100 / (1 + u / a.replace(0, np.nan))


def ek_oz(dd, sp, vix):
    """Yeni göstergeler (yalnız o güne kadarki veri). sp, vix hisse takvimine hizalı."""
    C, H, L, O, V, A = dd.Close, dd.High, dd.Low, dd.Open, dd.Volume, dd.ATR
    R = C.pct_change(); v50 = V.rolling(50).mean().shift(1); obv = (np.sign(R).fillna(0) * V).cumsum()
    gap = (O - C.shift()) / A.shift(); body = (C - O).abs(); rng = (H - L).replace(0, np.nan); alt_f = np.minimum(O, C) - L
    s200 = sp.rolling(200).mean()
    return pd.DataFrame(dict(
        alt200=(C < C.rolling(200).mean()).astype(float), uzak20=(H.shift(1).rolling(20).max() - C) / A,
        v3_50=V.rolling(3).mean() / v50.shift(2), kuru5=V.rolling(5).mean() / v50,
        updown20=(V * (R > 0)).rolling(20).sum() / (V * (R < 0)).rolling(20).sum().replace(0, np.nan),
        obv_uyum=((obv > obv.shift(20)) & (C < C.shift(20))).astype(float),
        kapit10=((V / v50) * (R < 0)).rolling(10).max(),
        dip52_20=(L.rolling(20).min() <= L.rolling(252).min() * 1.0001).astype(float), dist_52l=C / L.rolling(252).min() - 1,
        yuksek_dip=(L.rolling(10).min() > L.shift(10).rolling(30).min()).astype(float), dipten10=C / L.rolling(10).min() - 1,
        rsi2=_rsi(C, 2), rsi30_don=((dd.RSI > 30) & (dd.RSI.rolling(5).min() < 30)).astype(float),
        dusus4_don=(((R < 0).astype(float).shift(1).rolling(4).sum() == 4) & (R > 0)).astype(float),
        ema20_geri=((C > dd.EMA20) & (C.shift() <= dd.EMA20.shift())).astype(float),
        macd_don=((dd.HIST > 0) & (dd.HIST.shift() <= 0)).astype(float),
        cekic=((alt_f >= 2 * body) & (body > 0.05 * rng) & (C >= L + 0.66 * rng)).astype(float),
        yutan=((C > O) & (C.shift() < O.shift()) & (C >= O.shift()) & (O <= C.shift())).astype(float),
        rs20=C / C.shift(20) - sp / sp.shift(20), oyn_oran=R.rolling(20).std() / R.rolling(100).std(),
        bosluk_asagi5=(gap <= -2).astype(float).rolling(5).max(), buyuk_bosluk20=(gap.abs() >= 2).astype(float).rolling(20).max(),
        spy_200=(sp > s200).astype(float), spy_m20=sp / sp.shift(20) - 1, spy_dd=sp / sp.rolling(252).max() - 1,
        vix=vix, vix_yuksek=(vix > vix.rolling(252).mean()).astype(float), spy_rsi2=_rsi(sp, 2)), index=dd.index)


# ikili bayraklar (eşikler önceden yazıldı)
OZ2 = {
    'hacim: 3g ort > 2× 50g': lambda z: z.v3_50 > 2, 'hacim: bugün > 1,5×': lambda z: z.hkat > 1.5, 'hacim: kuruma (5g < 0,7× 50g)': lambda z: z.kuru5 < 0.7,
    'hacim: alış hacmi baskın (20g yukarı/aşağı > 1,2)': lambda z: z.updown20 > 1.2, 'hacim: OBV yükselirken fiyat düşük (uyumsuzluk)': lambda z: z.obv_uyum > 0.5,
    'hacim: son 10g kapitülasyon (düşüş günü > 3×)': lambda z: z.kapit10 > 3,
    'dip: son 20g 52h dip': lambda z: z.dip52_20 > 0.5, 'dip: 52h dibin %10 yakınında': lambda z: z.dist_52l < 0.10, 'dip: yükselen dip (10g > önceki 30g)': lambda z: z.yuksek_dip > 0.5,
    'dip: 10g dipten +%10 uzaklaştı': lambda z: z.dipten10 > 0.10, 'dip: RSI(2) < 10': lambda z: z.rsi2 < 10, 'dip: RSI 30 üstüne döndü': lambda z: z.rsi30_don > 0.5,
    'dip: 4 düşüş sonrası artı gün': lambda z: z.dusus4_don > 0.5, 'dip: EMA20 geri alındı': lambda z: z.ema20_geri > 0.5, 'dip: MACD sıfır üstüne döndü': lambda z: z.macd_don > 0.5,
    'dip: çekiç mum': lambda z: z.cekic > 0.5, 'dip: yutan boğa mumu': lambda z: z.yutan > 0.5, 'dip: 52h zirvenin %50+ altı': lambda z: z.z52 < -0.50,
    'dip: 20g zirve kırıldı': lambda z: z.hi20_atr > 0,
    'güç: 20g SPYdan güçlü': lambda z: z.rs20 > 0, 'güç: 20g güçlü, 3 ay zayıf (dönüş)': lambda z: (z.rs20 > 0) & (z.rs63 < 0), 'güç: 20g SPYdan +%10': lambda z: z.rs20 > 0.10,
    'oynaklık: ATR% > 5': lambda z: z.atrp > 5, 'oynaklık: ATR daralmış (<0,8)': lambda z: z.atr_dar < 0.8, 'oynaklık: Bollinger dar (%20 alt)': lambda z: z.bb_yuzde < 0.2,
    'oynaklık: 20g oynaklık 100gnin 1,5×i': lambda z: z.oyn_oran > 1.5,
    'haber: son 5g aşağı boşluk > 2 ATR': lambda z: z.bosluk_asagi5 > 0.5, 'haber: son 20g büyük boşluk (bilanço vekili)': lambda z: z.buyuk_bosluk20 > 0.5,
    'haber: bugün yukarı boşluk > 1 ATR': lambda z: z.bosluk > 1,
    'piyasa: SPY 200g üstü': lambda z: z.spy_200 > 0.5, 'piyasa: SPY 200g altı': lambda z: z.spy_200 < 0.5, 'piyasa: SPY 20g −%5': lambda z: z.spy_m20 < -0.05,
    'piyasa: SPY zirveden −%15+': lambda z: z.spy_dd < -0.15, 'piyasa: VIX > 1y ort': lambda z: z.vix_yuksek > 0.5, 'piyasa: VIX > 30': lambda z: z.vix > 30,
    'piyasa: SPY RSI(2) < 10': lambda z: z.spy_rsi2 < 10,
    'koşul: 200g altında': lambda z: z.alt200 > 0.5, 'koşul: yalnız zirveden uzak (200g üstü)': lambda z: z.alt200 < 0.5}
KENDI = {  # veriye bakmadan yazılan kendi adaylarım
    'O1 200g altı yükselen dip + hacimli 20g kırılım': lambda z: (z.alt200 > 0.5) & (z.yuksek_dip > 0.5) & (z.hi20_atr > 0) & (z.hkat > 1.3),
    'O2 kapitülasyon dönüşü': lambda z: (z.z52 < -0.40) & (z.kapit10 > 3) & (z.dipten10 > 0.05) & (z.hkat > 1.0),
    'O3 piyasa düşüşünde göreli güçlü': lambda z: (z.spy_m20 < -0.05) & (z.rs20 > 0.05),
    'O4 EMA20 geri alma + MACD dönüşü + hacim': lambda z: (z.ema20_geri > 0.5) & (z.hist_yuk > 0.5) & (z.hkat > 1.2)}


def bayr(Z, f):
    return f(Z).fillna(False).astype(bool).to_numpy()


def hisse(args):
    """Faz 0 kosul satırları (özellik + etiket) ve kaçan olay başlangıçlarının özellikleri."""
    t, d, spy, vix, faz0, olaylar = args
    try:
        dd = TE.ind(d); n = len(dd); ix = dd.index; C = dd.Close.to_numpy()
        sp = spy.Close.reindex(ix).ffill(); vx = vix.reindex(ix).ffill()
        Z = pd.concat([gostergeler(dd, spy.Close), ek_oz(dd, sp, vx)], axis=1)
        x = pd.concat([d.Close.pct_change(), spy.Close.pct_change()], axis=1).dropna(); x.columns = ['h', 'm']
        beta = (x.h.rolling(252, min_periods=120).cov(x.m) / x.m.rolling(252, min_periods=120).var()).reindex(ix)
        Z['ev'] = ((Z.atrp >= 2) & ((beta >= 1) | (Z.atrp >= 3.5))).astype(float)
        Z['kosul'] = ((Z.alt200 > 0.5) | (Z.uzak20 > 2)).astype(float)
        spc = sp.to_numpy()
        for L_, (h, es, fk) in ETIKET.items():
            r = np.full(n, np.nan); s = np.full(n, np.nan); son = np.full(n, np.datetime64('NaT'), dtype='datetime64[ns]')
            r[:n - h] = C[h:] / C[:n - h] - 1; s[:n - h] = spc[h:] / spc[:n - h] - 1; son[:n - h] = ix[h:].to_numpy()
            Z[f'r_{L_}'] = r; Z[f'k_{L_}'] = np.where(np.isnan(r), np.nan, ((r >= es) & (r - s >= fk)).astype(float)); Z[f'son_{L_}'] = son
        jj = np.arange(n); m = ix.isin(faz0) & (Z.ev > 0.5) & (Z.kosul > 0.5) & (ix >= BAS) & (jj >= 300) & (jj < n - 1)
        P = Z[m].copy(); P['t'] = t; P['j'] = jj[m]; P.index.name = 'gun'; P = P.reset_index()
        E = pd.DataFrame()
        if len(olaylar):
            gi = ix.get_indexer(pd.DatetimeIndex(olaylar.s)); ok = gi >= 0
            E = Z.iloc[gi[ok]].reset_index(drop=True); E = pd.concat([olaylar[ok].reset_index(drop=True), E], axis=1)
        return P, E
    except Exception as ex:
        print('hata', t, type(ex).__name__, ex, flush=True); return pd.DataFrame(), pd.DataFrame()


def kurulum(args):
    """Seçilen satırlar için kurulum (stop / hedef) ve iki listenin işlem yolu."""
    t, d, R = args; out = []
    try:
        dd = TE.ind(d); L = dd.Low.to_numpy(); C = dd.Close.to_numpy(); A = dd.ATR.to_numpy()
        for k in R:
            j = int(k['j']); e = float(C[j]); a = float(A[j])
            if not (a > 0 and e > 0): continue
            lo = float(L[max(0, j - 9):j + 1].min()) - 0.1 * a; risk = min(max(e - lo, a), 3.5 * a)
            st, t1, t2 = _hedef(dd.iloc[max(0, j - 299):j + 1], e, e - risk)
            kk = dict(rid=k['rid'], gun=k['gun'], ref=e, stop=float(st), t1=float(t1), t2=float(t2))
            for ad, (nn, tk, h1, ac) in CKS.items():
                r = PM.yol(kk, dd, nn, tk, h1, ac)
                if r: out.append(dict(rid=k['rid'], sec=ad, giris_t=r[0], giris_f=r[1], h1_t=r[2], h1_f=r[3], cikis_t=r[4], cikis_f=r[5], cikis_an=r[6], acik=r[7],
                                      giris_an='acilis', entry=e, stop=float(st), t1=float(t1), t2=float(t2)))
    except Exception as ex:
        print('hata kurulum', t, type(ex).__name__, ex, flush=True)
    return out


def oran(Y, f, L_):
    k = Y[f'k_{L_}']; p0 = float(k.mean()); m = f.to_numpy() if hasattr(f, 'to_numpy') else f
    if m.sum() == 0: return dict(pay=0.0, n=0)
    p1 = float(k[m].mean()); r = Y[f'r_{L_}']
    return dict(n=int(m.sum()), pay=round(float(m.mean()), 4), olay_orani=round(p1, 4), taban=round(p0, 4), lift=round(p1 / p0, 3) if p0 > 0 else None,
                ort_getiri=round(float(r[m].mean()), 4), ort_getiri_hepsi=round(float(r.mean()), 4), medyan_getiri=round(float(r[m].median()), 4),
                kotu_yuzde10=round(float(r[m].quantile(0.10)), 4), kotu_yuzde10_hepsi=round(float(r.quantile(0.10)), 4))


if __name__ == '__main__':
    t0 = time.time(); D = veri(); spy = D['SPY']; gunler = spy.index; faz0 = set(gunler[0::3])
    hv = pd.read_csv(os.path.join(HERE, 'hedge_veri.csv.gz'), parse_dates=['Date']).set_index('Date')
    vix = hv['^VIX'].dropna(); irx = hv['^IRX'].dropna().reindex(gunler).ffill().shift(1).to_dict()
    SN = pd.read_csv(os.path.join(HERE, 'kacan_olay.csv.gz'), parse_dates=['s', 'son_gun'])
    out = dict(tarih=str(pd.Timestamp.today().date()), aciklama=__doc__.split('\n')[0])
    T = [t for t in D if t != 'SPY']; SNg = {t: g for t, g in SN.groupby('t')}
    Ps, Es = [], []
    with cf.ProcessPoolExecutor() as ex:
        for i, (p, e) in enumerate(ex.map(hisse, [(t, D[t], spy, vix, faz0, SNg.get(t, SN.iloc[:0])) for t in T], chunksize=2)):
            Ps.append(p); Es.append(e)
            if i % 100 == 0: print(i, round(time.time() - t0), flush=True)
    P = pd.concat(Ps, ignore_index=True); EV = pd.concat(Es, ignore_index=True); P['rid'] = np.arange(len(P)) + 10 ** 7
    sp_ = spy.Close; dur = pd.Series(np.where(sp_ > sp_.rolling(200).mean(), 'normal', np.where(sp_ > sp_.rolling(50).mean(), 'acik', 'kapali')), index=sp_.index)
    tpi = pd.Series(np.arange(len(gunler)), index=gunler)
    P['dur'] = P.gun.map(dur); P['tp'] = P.gun.map(tpi); P['hk'] = P.hkat.fillna(0.0); P['kaynak'] = 'yeni'
    out['satir'] = dict(kosul_faz0=int(len(P)), hisse=int(P.t.nunique()), olay_ozellikli=int(len(EV)))
    print('satır', out['satir'], 'sn', round(time.time() - t0), flush=True)

    # ---- 1) nerede kaçırıyoruz (Sınama 39 olayları, kosul olanlar)
    EV['kacan'] = EV.durum != 'erken'; EV['oy'] = (EV.s.dt.year // 10) * 10
    EV['atr_dilim'] = pd.cut(EV.atrp, [0, 3, 4, 6, 100], labels=['2-3', '3-4', '4-6', '6+']).astype(str)
    EV['buyukluk'] = pd.cut(EV.r, [0, 0.25, 0.5, 1, 100], labels=['<%25', '%25-50', '%50-100', '%100+']).astype(str)
    EV['piyasa'] = EV.s.map(dur); EV['tur'] = np.where(EV.alt200 > 0.5, '200g altında', np.where(EV.uzak20 > 2, 'yalnız zirveden uzak', 'koşul dışı'))
    nerede = {}
    for L_, z in EV.groupby('olay'):
        o = {'n': int(len(z)), 'kosul_pay': round(float((z.tur != 'koşul dışı').mean()), 4)}
        zk = z[z.tur != 'koşul dışı']
        for col in ('tur', 'oy', 'atr_dilim', 'piyasa', 'buyukluk'):
            o[col] = {str(k): dict(n=int(len(y)), kacan=round(float(y.kacan.mean()), 4), erken_yakalanan=int((~y.kacan).sum()),
                                   gunluk_canli_AL=round(float(y.gunluk_al.mean()), 4)) for k, y in zk.groupby(col)}
        nerede[L_] = o
    out['nerede'] = nerede; print('nerede', {L_: v['kosul_pay'] for L_, v in nerede.items()}, flush=True)

    # ---- 2) gösterge taraması: A'da seç, B'de sına (taban = kosul satırları)
    out['gosterge'] = {}; aday = {}
    for L_ in ('2h', '2a'):
        Y = P[P[f'k_{L_}'].notna()]; A_ = Y[pd.to_datetime(Y[f'son_{L_}']) <= SINIR]; B_ = Y[Y.gun >= B_BAS]
        Ek = EV[(EV.olay == L_) & EV.kacan & (EV.tur != 'koşul dışı')]
        res = {}
        for ad, fn in {**OZ2, **KENDI}.items():
            a = oran(A_, bayr(A_, fn), L_); b = oran(B_, bayr(B_, fn), L_)
            res[ad] = dict(A=a, B=b, kacan_baslangic_pay=round(float(bayr(Ek, fn).mean()), 4) if len(Ek) else None,
                           A_secildi=bool(ad in OZ2 and a.get('lift') and a['lift'] >= 1.25 and 0.03 <= a['pay'] <= 0.60 and a['ort_getiri'] > a['ort_getiri_hepsi']))
            res[ad]['B_tuttu_rapor'] = bool(res[ad]['A_secildi'] and b.get('lift') and b['lift'] >= 1.10 and b['ort_getiri'] > b['ort_getiri_hepsi'])
        sec = sorted([k for k, v in res.items() if v['A_secildi']], key=lambda k: -res[k]['A']['lift'])
        cift = []
        for i in range(len(sec)):
            for j in range(i + 1, len(sec)):
                f = (lambda z, a=sec[i], b=sec[j]: OZ2[a](z) & OZ2[b](z)); a = oran(A_, bayr(A_, f), L_)
                if a.get('pay', 0) >= 0.01 and a.get('lift'): cift.append((a['lift'], sec[i], sec[j], f))
        cift.sort(key=lambda c: -c[0])
        out['gosterge'][L_] = dict(tek=res, A_secilen=sec, cift={f'{a} + {b}': dict(A=oran(A_, bayr(A_, f), L_), B=oran(B_, bayr(B_, f), L_)) for _, a, b, f in cift[:10]},
                                   A_n=int(len(A_)), B_n=int(len(B_)), A_taban=round(float(A_[f'k_{L_}'].mean()), 4), B_taban=round(float(B_[f'k_{L_}'].mean()), 4))
        aday[L_] = {**{f'veri: {k}': OZ2[k] for k in sec[:4]}, **{f'veri: {a} + {b}': f for _, a, b, f in cift[:3]}, **KENDI}
        print(L_, 'A seçilen', sec, 'çift', [(round(c[0], 2), c[1], c[2]) for c in cift[:3]], flush=True)

    # ---- 3) aday kurallar portföyde
    rng0 = np.random.default_rng(40); ay = P.gun.dt.to_period('M'); setler = {}
    for L_, ad_ in aday.items():
        for ad, fn in ad_.items():
            m = bayr(P, fn); setler[(L_, ad)] = P.rid[m].to_numpy(); say = pd.Series(ay[m]).value_counts()
            for r in range(3):
                sec = []
                for mm, k in say.items():
                    ix_ = np.flatnonzero(((ay == mm) & ~m).to_numpy())
                    if len(ix_): sec += list(rng0.choice(ix_, size=min(k, len(ix_)), replace=False))
                setler[(L_, f'plasebo {ad} {r}')] = P.rid.to_numpy()[sec]
    gerek = np.unique(np.concatenate([v for v in setler.values()]))
    Pg = P[P.rid.isin(gerek)]; print('kurulum gereken satır', len(Pg), 'sn', round(time.time() - t0), flush=True)
    with cf.ProcessPoolExecutor() as ex:
        ol = [r for L_ in ex.map(kurulum, [(t, D[t], g[['rid', 'gun', 'j']].to_dict('records')) for t, g in Pg.groupby('t')], chunksize=2) for r in L_]
    OLy = pd.DataFrame(ol)
    CH = pd.read_csv(os.path.join(HERE, 'canli_havuz.csv.gz'), parse_dates=['gun']); CH = CH[CH.t.isin(D.keys())].reset_index(drop=True); CH['rid'] = CH.index
    with cf.ProcessPoolExecutor() as ex:
        olc = [r for L_ in ex.map(PM.olay, [(t, D[t], g.to_dict('records'), CKS) for t, g in CH.groupby('t')], chunksize=2) for r in L_]
    OLc = pd.DataFrame(olc); OLc = OLc[OLc.neden.isna()].drop(columns=['neden']) if 'neden' in OLc else OLc
    OLc = OLc.merge(CH[['rid', 'stop']], on='rid')                               # portföy stopu kullanır (risk tavanı)
    OK = pd.concat([OLc, OLy.drop(columns=['entry', 't1', 't2'])], ignore_index=True)
    print('olay simülasyonu canlı', len(OLc), 'yeni', len(OLy), 'sn', round(time.time() - t0), flush=True)
    kapan = {t: D[t].Close.to_dict() for t in set(CH.t) | set(Pg.t)}
    r2h = lambda k: 0.01; r2a = lambda k: 0.02 if k['dur'] == 'normal' else 0.01
    sut = ['t', 'gun', 'kaynak', 'hk', 'dur', 'tp', 'rid']; CHb = CH[sut]; egri = {}; out['portfoy'] = {}

    def kos(ad, Y, listeler=('2h', '2a')):
        for L_ in listeler:
            rf = r2h if L_ == '2h' else r2a; S = PM.sec_hafta(Y) if L_ == '2h' else PM.sec_ay(Y)
            T_ = S.merge(OK[OK.sec == LKEY[L_]].drop(columns=['sec']), on='rid'); T_['sira'] = T_.groupby('gun').cumcount()
            try:
                cv, df_, atl = PM.portfoy(T_, rf, kapan, 0.002, True, irx, gunler)
                yeni = [p for p in df_ if str(p.get('kaynak', '')).startswith('yeni')]
                o = dict(secilen=int(len(S)), islem=int(len(df_)), yeni_islem=len(yeni), yeni_zararda=int(sum(float(p['kar']) < 0 for p in yeni)),
                         nakitten_atlanan=int(atl), **PM.rap(cv, egri.get((L_, 'baz'))))
            except Exception as ex_:
                out['portfoy'][f'{L_} · {ad}'] = dict(hata=f'{type(ex_).__name__}: {ex_}'); continue
            egri[(L_, ad)] = cv; out['portfoy'][f'{L_} · {ad}'] = o
            print(L_, ad, [round(float(v), 1) for v in o['tum'][:2]], 'A', [round(float(v), 1) for v in o['A_1993_2009'][:2]], 'B', [round(float(v), 1) for v in o['B_2010_2026'][:2]],
                  'yeni', o['yeni_islem'], 't', o.get('nw_t_fark'), flush=True)
    kos('baz', CHb)
    Pi = P.set_index('rid')
    for (L_, ad), rids in setler.items():
        if ad.startswith('plasebo'):
            Yn = Pi.loc[rids].reset_index()[sut]; kos(f'{ad} · ek', pd.concat([CHb, Yn], ignore_index=True), (L_,)); kos(f'{ad} · yalnız', Yn, (L_,))
            continue
        Yn = Pi.loc[rids].reset_index()[sut]
        kos(f'{ad} · ek', pd.concat([CHb, Yn], ignore_index=True), (L_,))
        kos(f'{ad} · boşlukta', pd.concat([CHb, Yn.assign(hk=Yn.hk - 1e6)], ignore_index=True), (L_,))
        kos(f'{ad} · yalnız', Yn, (L_,))
    # ölçüt
    karar = {}
    for (L_, ad) in [k for k in setler if not k[1].startswith('plasebo')]:
        b = out['portfoy'].get(f'{L_} · baz'); e = out['portfoy'].get(f'{L_} · {ad} · ek')
        pl = [out['portfoy'].get(f'{L_} · plasebo {ad} {r} · ek') for r in range(3)]
        if not (b and e and 'tum' in e and all(p and 'tum' in p for p in pl)): karar[f'{L_} · {ad}'] = 'hesaplanamadı'; continue
        iyi = (e['A_1993_2009'][0] > b['A_1993_2009'][0] and e['B_2010_2026'][0] > b['B_2010_2026'][0] and e['B_2010_2026'][0] > max(p['B_2010_2026'][0] for p in pl)
               and e['tum'][1] >= b['tum'][1] - 5)
        karar[f'{L_} · {ad}'] = 'açıkça iyi' if iyi else 'geçmedi'
    out['karar'] = karar; print('karar', karar, flush=True)
    RU.yaz_json(out, os.path.join(HERE, 'sonuc_kacan2.json'))
    rows = [dict(liste=k.split(' · ')[0], kural=' · '.join(k.split(' · ')[1:]), tum=v['tum'][0], tum_dd=v['tum'][1], A=v['A_1993_2009'][0], B=v['B_2010_2026'][0],
                 yeni_islem=v.get('yeni_islem'), t=v.get('nw_t_fark')) for k, v in out['portfoy'].items() if 'tum' in v]
    pd.DataFrame(rows).to_csv(os.path.join(HERE, 'kacan2_aday.csv.gz'), index=False)
    print('süre sn', round(time.time() - t0))
