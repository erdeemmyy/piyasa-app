"""Motor-ABD sınaması 42: batan şirketli yarı sınama (issue #23 ön kaydı; denetim #1 D03). Kurala hiçbir şey bağlanmaz.
Evren: S&P 500 gün gün üyelik listesi (fja05680/sp500 "S&P 500 Ticker Intervals.csv", master; indirme anının sha256'sı çıktıda, kopya girdi/sp500_uyelik.csv.gz).
Fiyat: Yahoo (yfinance, auto_adjust). Aynı şirket ölçütü (ön kayıt 2): Yahoo'daki ilk işlem günü üyelik başlangıcından önce (≤) olmalı; üyelik süresince
  ardışık 10 iş gününden uzun boşluk ve bölünme dışı uçurum (günlük |getiri| > %75) olmamalı; seri üyelik bitişine (yoksa 18 Ara 2026'ya) en çok 10 iş günü kala bitmemeli.
  Tutmayan üyelik aralığı "fiyatsız" sayılır.
Fiyatsız aralıklar (ön kayıt 3): üyelik süresince o günkü fiyatlı üyelerin eşit ağırlıklı ortalama getirisi (nötr); endeksten çıkış günü çıkış getirisi.
  SAPMA (sonuçtan önce yazıldı): listede çıkış nedeni / kaynak bağlantısı YOK; ön kayda göre nedeni bulunamayan = "bilinmeyen" → ana senaryo −%30.
  Duyarlılık: 0, −%55, −%100 (ön kayıttaki performans senaryoları yerine, nedeni bilinmediği için tüm fiyatsız çıkışlara).
Ölçüler (ön kayıt 4):
 (a) Eşit ağırlıklı yıllık getiri: "bugünkü yaşayanlar" (bugün üye olan, fiyatı olan hisseler, fiyatlarının başladığı günden itibaren) ve "bizim 574" (sınamalarımızın listesi)
     ile "o günkü üyeler" (fiyatlı + fiyatsız, yukarıdaki kurallarla) arasındaki fark; 1996-2026 ve on yıllara göre.
 (b) Canlı 2 haftalık ve 2 aylık kurallar (canlı kapılar, 3 günde bir tarama, portfoy_mtm, ertesi açılış, bono, %0,2) üç havuzda:
     U1 bugünkü üyeler (tüm günler), U2 o günkü üyeler (kurulum günü üye olan fiyatlı hisseler), U0 bizim canlı havuz (canli_havuz, 1996+). On yıllar, 1996-2009 / 2010-2026.
 (c) Fiyatsız üyelik payı, yıllara göre (her yılın ilk işlem günü).
Sınırlar: yalnız büyük şirketler (S&P 500): yanlılığın alt sınırı. Fiyatsız hisseler kurallarımızca seçilemez; (b) seçim yanlılığının yalnız bir kısmını ölçer.
Çıktı: sonuc_sp500_yarim.json, sp500_fiyat_durum.csv.gz (aralık başına fiyat ölçütü), girdi/sp500_uyelik.csv.gz."""
import os, sys, time, hashlib, io, urllib.request, concurrent.futures as cf, warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(HERE); sys.path.insert(0, ENG); sys.path.insert(0, HERE)
import portfoy_mtm as PM
import rsi_uyum_sinama as RU
import kacan_havuz as KH
import trade_engine as TE
import ts_aday_sinama as TS
import ts_formasyon as F0
from tarihsel_sinama import veri

URL = 'https://raw.githubusercontent.com/fja05680/sp500/master/S%26P%20500%20Ticker%20Intervals.csv'
BAS, SON = pd.Timestamp('1996-01-02'), pd.Timestamp('2026-12-18')
CKS = {'10_1.0_1_1': (10, 1.0, True, True), '60_1.5_0_1': (60, 1.5, False, True)}
LKEY = {'2h': '10_1.0_1_1', '2a': '60_1.5_0_1'}
CIKIS = {'ana (−%30)': -0.30, 'duyarlılık 0': 0.0, 'duyarlılık −%55': -0.55, 'duyarlılık −%100': -1.0}


def uyelik():
    os.makedirs(os.path.join(HERE, 'girdi'), exist_ok=True); fn = os.path.join(HERE, 'girdi', 'sp500_uyelik.csv.gz')
    try:
        raw = urllib.request.urlopen(urllib.request.Request(URL, headers={'User-Agent': 'Mozilla/5.0'}), timeout=60).read()
        U = pd.read_csv(io.BytesIO(raw)); sha = hashlib.sha256(raw).hexdigest()
        if os.path.exists(fn):   # depodaki kopyanın üstüne yazma (gzip zaman damgası dalı kirletip sonuç commit'ini bozuyordu)
            print('üyelik indirilen = depodaki kopya:', U.equals(pd.read_csv(fn)))
        else:
            U.to_csv(fn, index=False)
    except Exception as ex:
        print('üyelik indirilemedi, kopya kullanılıyor', type(ex).__name__); U = pd.read_csv(fn); sha = 'kopya'
    U['start_date'] = pd.to_datetime(U.start_date); U['end_date'] = pd.to_datetime(U.end_date)
    return U.reset_index(drop=True), sha


def indir(T):
    import yfinance as yf
    D = {}
    for i in range(0, len(T), 40):
        part = T[i:i + 40]; yt = [t.replace('.', '-') for t in part]
        for k in range(3):
            try:
                x = yf.download(yt, start='1989-01-01', end='2026-12-19', interval='1d', auto_adjust=True, group_by='ticker', progress=False, threads=True); break
            except Exception as ex:
                print('indirme hatası', type(ex).__name__); time.sleep(5); x = None
        if x is None: continue
        for t, y in zip(part, yt):
            try:
                d = (x[y] if len(yt) > 1 else x)[['Open', 'High', 'Low', 'Close', 'Volume']].dropna(subset=['Close'])
                if len(d) > 20: D[t] = d
            except Exception: pass
        if i % 200 == 0: print('indirildi', i, len(D), flush=True)
    return D


def olcut(d, bas, bit):
    """Aynı şirket ölçütü. Döner: (fiyatli, neden)."""
    if d is None or not len(d): return False, 'Yahoo verisi yok'
    if d.index[0] > bas: return False, 'ilk işlem üyelikten sonra'
    son = bit if bit == bit else SON
    s = d[(d.index >= bas) & (d.index < son)]
    if not len(s): return False, 'üyelik süresinde veri yok'
    gun = pd.bdate_range(bas, son - pd.Timedelta(days=1))
    if len(gun) and s.index[-1] < gun[max(0, len(gun) - 11)]: return False, 'seri üyelik bitmeden kesiliyor'
    ara = np.diff(np.searchsorted(gun, s.index)) if len(gun) else np.array([0])
    if len(ara) and ara.max() > 10: return False, 'uzun boşluk'
    if (s.Close.pct_change().abs() > 0.75).any(): return False, 'açıklanamayan uçurum'
    return True, 'tamam'


def kurulumlar(args):
    """kacan_havuz.degerlendir ile canlı kapılardan geçen faz 0 kurulumları (canli_havuz ile aynı tanım)."""
    t, d, spy, faz0 = args; out = []
    try:
        dd = TE.ind(d); n = len(dd); A0 = F0.diziler(d); C = A0['C']; V = A0['V']; at = A0['ATR']
        vma = pd.Series(V).rolling(20).mean().shift(1).to_numpy()
        wk = TE.ind(d.resample('W-FRI').agg({'Open': 'first', 'High': 'max', 'Low': 'min', 'Close': 'last', 'Volume': 'sum'}).dropna())
        x = pd.concat([d.Close.pct_change(), spy.Close.pct_change()], axis=1).dropna(); x.columns = ['h', 'm']; ix = dd.index; gor = set()
        for j in range(300, n - 1):
            if ix[j] < BAS or ix[j] not in faz0 or not TS.evren(dd, x, j): continue
            out += [k for k in KH.degerlendir(t, j, dd, A0, wk, x, V, vma, at, C, gor) if k['canli']]
    except Exception as ex:
        print('hata', t, type(ex).__name__, ex, flush=True)
    return out


def cagr(r):
    r = r.dropna()
    return round(float((np.prod(1 + r.values) ** (252 / len(r)) - 1) * 100), 2) if len(r) > 20 else None


if __name__ == '__main__':
    t0 = time.time(); D0 = veri(); spy = D0['SPY']; gunler = spy.index; faz0 = set(gunler[0::3])
    U, sha = uyelik(); out = dict(tarih=str(pd.Timestamp.today().date()), aciklama=__doc__.split('\n')[0], uyelik_sha256=sha, aralik=int(len(U)),
                                  sembol=int(U.ticker.nunique()), cikmis_aralik=int(U.end_date.notna().sum()))
    T = sorted(U.ticker.unique()); D = indir(T); print('Yahoo', len(D), '/', len(T), 'sn', round(time.time() - t0), flush=True)
    durum = [dict(i=i, t=r.ticker, sirket=r.company, bas=r.start_date, bit=r.end_date, **dict(zip(('fiyatli', 'neden'), olcut(D.get(r.ticker), r.start_date, r.end_date))))
             for i, r in enumerate(U.itertuples())]
    DU = pd.DataFrame(durum); DU.to_csv(os.path.join(HERE, 'sp500_fiyat_durum.csv.gz'), index=False)
    out['fiyat_olcutu'] = dict(fiyatli=int(DU.fiyatli.sum()), fiyatsiz=int((~DU.fiyatli).sum()), neden=DU.neden.value_counts().to_dict(),
                               cikmis_fiyatli=int((DU.fiyatli & DU.bit.notna()).sum()), cikmis_fiyatsiz=int((~DU.fiyatli & DU.bit.notna()).sum()))
    print('fiyat ölçütü', out['fiyat_olcutu'], flush=True)
    g = gunler[(gunler >= BAS) & (gunler <= SON)]
    R = pd.DataFrame({t: D[t].Close.reindex(g).pct_change() for t in DU[DU.fiyatli].t.unique()})   # takvim SPY'a hizalı (boş gün NaN)
    # (c) fiyatsız payı ve (a) o günkü üyeler eşit ağırlık
    out['fiyatsiz_pay'] = {}; ew = {k: [] for k in CIKIS}
    bas_v, bit_v = DU.bas.to_numpy(), DU.bit.fillna(pd.Timestamp('2100-01-01')).to_numpy(); fy = DU.fiyatli.to_numpy(); tk = DU.t.to_numpy()
    yil_ilk = set(pd.Series(g).groupby(pd.Series(g).dt.year).min())
    for k_, gun in enumerate(g):
        m = (bas_v <= gun) & (bit_v > gun); cik = (bit_v == np.datetime64(gun)) & ~fy          # bugün çıkan fiyatsızlar (çıkış günü)
        if k_ == 0: continue
        Pm = [t for t in tk[m & fy]]; rp = R.loc[gun, [t for t in Pm if t in R]].dropna()
        rbar = float(rp.mean()) if len(rp) else 0.0; nq = int((m & ~fy).sum()); nc = int(cik.sum()); N = len(rp) + nq + nc
        for ad, cr in CIKIS.items(): ew[ad].append((float(rp.sum()) + nq * rbar + nc * cr) / N if N else 0.0)
        if gun in yil_ilk: out['fiyatsiz_pay'][str(gun.year)] = round(nq / max(1, int(m.sum())), 4)
    EW = pd.DataFrame(ew, index=g[1:])
    bugun = [t for t in DU[DU.bit.isna() & DU.fiyatli].t.unique() if t in R]; SV = R[bugun].mean(axis=1).iloc[1:]
    B574 = pd.DataFrame({t: D0[t].Close.reindex(g).pct_change() for t in D0 if t != 'SPY'}).mean(axis=1).iloc[1:]
    SPYr = spy.Close.reindex(g).pct_change().iloc[1:]
    def donemler(r): return dict(tum=cagr(r), **{f'{a}-{b}': cagr(r[(r.index.year >= a) & (r.index.year <= b)]) for a, b in ((1996, 1999), (2000, 2009), (2010, 2019), (2020, 2026), (1996, 2009), (2010, 2026))})
    out['esit_agirlik'] = dict(bugunku_yasayanlar=donemler(SV), bizim_574=donemler(B574), SPY=donemler(SPYr), **{f'o_gunku_uyeler · {k}': donemler(EW[k]) for k in CIKIS})
    out['esit_agirlik_fark'] = {k: {p: (round(v1 - v2, 2) if v1 is not None and v2 is not None else None) for p, v1, v2 in
                                    zip(out['esit_agirlik']['bugunku_yasayanlar'], out['esit_agirlik']['bugunku_yasayanlar'].values(), out['esit_agirlik'][f'o_gunku_uyeler · {k}'].values())}
                                for k in CIKIS}
    print('eşit ağırlık', out['esit_agirlik'], flush=True)
    # (b) canlı kurallar üç havuzda
    Tp = sorted(DU[DU.fiyatli].t.unique())
    with cf.ProcessPoolExecutor() as ex:
        H = [k for L_ in ex.map(kurulumlar, [(t, D[t], spy, faz0) for t in Tp], chunksize=2) for k in L_]
    H = pd.DataFrame(H); print('S&P kurulum', len(H), 'sn', round(time.time() - t0), flush=True)
    sp_ = spy.Close; dur = pd.Series(np.where(sp_ > sp_.rolling(200).mean(), 'normal', np.where(sp_ > sp_.rolling(50).mean(), 'acik', 'kapali')), index=sp_.index)
    tpi = pd.Series(np.arange(len(gunler)), index=gunler)
    H['gun'] = pd.to_datetime(H.gun); H['dur'] = H.gun.map(dur); H['tp'] = H.gun.map(tpi); H['hk'] = H.hk.fillna(0.0); H['rid'] = np.arange(len(H))
    fiy = DU[DU.fiyatli]; uye = np.zeros(len(H), bool)
    for r in fiy.itertuples():
        mm = (H.t.to_numpy() == r.t) & (H.gun.to_numpy() >= np.datetime64(r.bas)) & ((H.gun.to_numpy() < np.datetime64(r.bit)) if r.bit == r.bit else True); uye |= mm
    H['uye'] = uye; bugunku = set(DU[DU.bit.isna()].t)
    CH = pd.read_csv(os.path.join(HERE, 'canli_havuz.csv.gz'), parse_dates=['gun']); CH = CH[CH.t.isin(D0.keys()) & (CH.gun >= BAS)].reset_index(drop=True)
    CH['rid'] = np.arange(len(CH)) + 10 ** 7
    with cf.ProcessPoolExecutor() as ex:
        o1 = [r for L_ in ex.map(PM.olay, [(t, D[t], g_.to_dict('records'), CKS) for t, g_ in H.groupby('t')], chunksize=2) for r in L_]
        o0 = [r for L_ in ex.map(PM.olay, [(t, D0[t], g_.to_dict('records'), CKS) for t, g_ in CH.groupby('t')], chunksize=2) for r in L_]
    OL = pd.DataFrame(o1 + o0); OK = OL[OL.neden.isna()].drop(columns=['neden']) if 'neden' in OL else OL
    OK = OK.merge(pd.concat([H[['rid', 'stop']], CH[['rid', 'stop']]]), on='rid')
    hv = pd.read_csv(os.path.join(HERE, 'hedge_veri.csv.gz'), parse_dates=['Date']).set_index('Date')['^IRX'].dropna().reindex(gunler).ffill()
    irx = hv.shift(1).to_dict(); kapan = {**{t: D0[t].Close.to_dict() for t in CH.t.unique()}}
    kapanH = {t: D[t].Close.to_dict() for t in H.t.unique()}
    r2h = lambda k: 0.01; r2a = lambda k: 0.02 if k['dur'] == 'normal' else 0.01
    sut = ['t', 'gun', 'kaynak', 'hk', 'dur', 'tp', 'rid']; out['portfoy'] = {}; egri = {}
    HAV = {'U1 bugünkü üyeler (tüm günler)': (H[H.t.isin(bugunku)], kapanH), 'U2 o günkü üyeler (fiyatlı)': (H[H.uye], kapanH), 'U0 bizim canlı havuz (1996+)': (CH, kapan)}
    out['havuz'] = {ad: dict(kurulum=int(len(Y)), hisse=int(Y.t.nunique())) for ad, (Y, _) in HAV.items()}
    for ad, (Y, kp) in HAV.items():
        for L_ in ('2h', '2a'):
            rf = r2h if L_ == '2h' else r2a; S = PM.sec_hafta(Y[sut]) if L_ == '2h' else PM.sec_ay(Y[sut])
            T_ = S.merge(OK[OK.sec == LKEY[L_]].drop(columns=['sec']), on='rid'); T_['sira'] = T_.groupby('gun').cumcount()
            try:
                cv, df_, atl = PM.portfoy(T_, rf, kp, 0.002, True, irx, gunler)
                o = dict(islem=int(len(df_)), nakitten_atlanan=int(atl), tum_1996=PM.ist(cv, '1996-01-01', '2026-12-31'), A_1996_2009=PM.ist(cv, '1996-01-01', '2009-12-31'),
                         B_2010_2026=PM.ist(cv, '2010-01-01', '2026-12-31'), on_yil={f'{a}-{b}': PM.ist(cv, f'{a}-01-01', f'{b}-12-31')[0] for a, b in ((1996, 1999), (2000, 2009), (2010, 2019), (2020, 2026))})
            except Exception as ex_:
                o = dict(hata=f'{type(ex_).__name__}: {ex_}')
            out['portfoy'][f'{L_} · {ad}'] = o; print(L_, ad, {k: v for k, v in o.items() if k != 'on_yil'}, o.get('on_yil'), flush=True)
    RU.yaz_json(out, os.path.join(HERE, 'sonuc_sp500_yarim.json'))
    print('süre sn', round(time.time() - t0))
