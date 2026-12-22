"""Motor-ABD sınaması 49: SÜZGEÇ VE MALİYET (plan 4. bölüm 3. adım). Yalnız rapor. Tek değişken: baz hattan (baz_hat.py) her seferinde bir şey değişir.
Süzgeçler (kurulum günü d; elenen kurulumun yerine sıradaki girer):
  BIL5   d+1 … d+5 işlem günleri arasında bilanço açıklaması (SEC 8-K madde 2.02 dosyalama günü) varsa AL yok
  BIL10  d+1 … d+10 arasında varsa AL yok (2 haftalıkta tutma süresinin tamamı)
         Not: açıklama günü önceden duyurulur, burada geçmiş dosyalama günü kullanılır (yaklaşık; şirketin önceden ilan ettiği gün çoğu zaman aynıdır).
         8-K "items" alanı eski dosyalarda boş olabilir; tarih kapsamı sonuçta yazılır. Kapsamı olmayan yıllarda süzgeç hiçbir şeyi elemez.
  GAP05  ertesi açılış, kurulum günü kapanışından 0,5 ATR'den fazla yukarıdaysa kovalama (AL yok)
  GAP10  aynı, 1 ATR
  Plasebo: aynı ayda aynı sayıda rastgele kurulum elenir (20 tekrar); p = (plasebo ≥ aday + 1) / 21.
Maliyet (süzgeç değil, duyarlılık; sıralama ve seçim aynı): baz %0,2 sabit gidiş-dönüş.
  KAYMA1 işlem başına komisyon %0,1 + her yönde kayma = 0,1 × ATR% (kurulum günü)
  KAYMA2 KAYMA1 × min(hacim katı, 4) / 2 (kalabalık kırılımda kayma daha yüksek; hacim katı 2'de KAYMA1'e eşit)
  Kayma giriş fiyatını yukarı, çıkış ve yarı satış fiyatını aşağı kaydırarak uygulanır.
Gruplar U0, U2; üç başlangıç günü ayrı + ortalama; ANA 2010-2026 karar, YAKIN 2017-2026, ESKİ 1996-2009 kontrol. Çıktı: sonuc_filtre_<grup>.json."""
import os, sys, time, json, concurrent.futures as cf, multiprocessing as mp, warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(HERE); sys.path.insert(0, ENG); sys.path.insert(0, HERE)
import portfoy_mtm as PM
import rsi_uyum_sinama as RU
import sp500_yarim as SY
import canli_esle as CE
import baz_hat as BH
import secim_arastirma as SA
import trade_engine as TE
from tarihsel_sinama import veri

SUZ = ['BIL5', 'BIL10', 'GAP05', 'GAP10']
MAL = ['KAYMA1', 'KAYMA2']
NPL = 20
G = {}


def ozellik(a):
    t, d, gs, bg = a
    try:
        dd = TE.ind(d); ix = d.index; atrp = (dd.ATR / d.Close).to_numpy(); C = d.Close.to_numpy(); O = d.Open.to_numpy()
        bi = np.zeros(len(ix), int)
        for g in bg:
            i = ix.searchsorted(pd.Timestamp(g))
            if i < len(ix): bi[i] = 1
        cs = np.concatenate([[0], np.cumsum(bi)])
        out = []
        for g in sorted(gs):
            j = ix.searchsorted(g)
            if j >= len(ix) or ix[j] != g: continue
            b5 = cs[min(j + 6, len(ix))] - cs[j + 1]; b10 = cs[min(j + 11, len(ix))] - cs[j + 1]
            gap = (O[j + 1] - C[j]) / (atrp[j] * C[j]) if j + 1 < len(ix) and atrp[j] > 0 else np.nan
            out.append(dict(t=t, gun=g, bil5=b5 > 0, bil10=b10 > 0, gap_atr=gap, atrp=atrp[j]))
        return pd.DataFrame(out)
    except Exception as ex:
        print('özellik hata', t, type(ex).__name__, flush=True); return pd.DataFrame()


def calis(a):
    f, L_, var, rep = a; g = G[f]; Y = g['H']
    Y = Y[Y.lik_ok]; Y = Y[~Y.form] if L_ == '2a' else Y
    if var in SUZ:
        m = {'BIL5': Y.bil5, 'BIL10': Y.bil10, 'GAP05': Y.gap_atr > 0.5, 'GAP10': Y.gap_atr > 1.0}[var].fillna(False).astype(bool)
        if rep >= 0:
            from yakin_donem import plasebo_bayrak
            m = pd.Series(plasebo_bayrak(Y.assign(_f=m.to_numpy()), '_f', 1000 * rep + 31 + f), index=Y.index)
        Y = Y[~m]
    S = PM.sec_hafta(Y[CE.SUT], N=3) if L_ == '2h' else PM.sec_ay(Y[CE.SUT], N=1)
    T_ = S.merge(g['OK'][g['OK'].sec == CE.LKEY[L_]].drop(columns=['sec']), on='rid'); T_['sira'] = T_.groupby('gun').cumcount()
    mal = 0.002
    if var in MAL:
        x = T_.merge(g['H'][['rid', 'atrp']], on='rid', how='left'); s = 0.1 * x.atrp.fillna(0.03).to_numpy()
        if var == 'KAYMA2': s = s * np.minimum(x.hk.fillna(1.0).to_numpy(), 4.0) / 2
        T_['giris_f'] = T_.giris_f.to_numpy() * (1 + s); T_['cikis_f'] = T_.cikis_f.to_numpy() * (1 - s)
        T_['h1_f'] = [None if v is None else v * (1 - si) for v, si in zip(T_.h1_f, s)]; mal = 0.001
    rf = (lambda k: 0.01) if L_ == '2h' else (lambda k: 0.02 if k['dur'] == 'normal' else 0.01)
    try:
        cv, df_, atl = PM.portfoy(T_, rf, g['kapan'], mal, True, G['irx'], G['gunler']); return a, cv
    except Exception:
        return a, None


def main(u):
    t0 = time.time(); D0 = veri(); spy = D0['SPY']; gunler = spy.index; G['gunler'] = gunler
    hv = pd.read_csv(os.path.join(HERE, 'hedge_veri.csv.gz'), parse_dates=['Date']).set_index('Date'); G['irx'] = hv['^IRX'].dropna().reindex(gunler).ffill().shift(1).to_dict()
    DU = pd.read_csv(os.path.join(HERE, 'sp500_fiyat_durum.csv.gz'), parse_dates=['bas', 'bit'])
    if u == 'U2':
        Tp = sorted(DU[DU.fiyatli].t.unique()); D = SY.indir(Tp); T = [t for t in Tp if t in D]; dosya = {f: os.path.join(HERE, f'kurulum_u2_f{f}.csv.gz') for f in BH.FAZ}
    else:
        D = D0; T = [t for t in D0 if t != 'SPY']; dosya = {f: os.path.join(HERE, CE.FAZ[f]) for f in BH.FAZ}
    R, _ = CE.gercek(T); BG = SA.bilanco(T)
    yil = pd.Series([g[:4] for v in BG.values() for g in v]).value_counts().sort_index()
    print(u, 'hisse', len(T), 'gerçek', len(R), 'bilanço', len(BG), 'sn', round(time.time() - t0), flush=True)
    out = dict(tarih=str(pd.Timestamp.today().date()), aciklama=__doc__.split('\n')[0], grup=u, pencere=CE.PEN, bilanco_yil=yil.to_dict(), ortalama={}, elenen={})
    for f in BH.FAZ:
        H = pd.read_csv(dosya[f], parse_dates=['gun']); H = H[H.t.isin(D.keys()) & (H.gun >= CE.BAS)].reset_index(drop=True); H['rid'] = np.arange(len(H)); H['hk'] = H.hk.fillna(0.0)
        H = CE.bayrak(H, R, CE.MUAF); gs = H.groupby('t').gun.apply(set).to_dict()
        with cf.ProcessPoolExecutor() as ex:
            F = pd.concat([x for x in ex.map(ozellik, [(t, D[t], gs[t], BG.get(t, [])) for t in gs], chunksize=4) if len(x)], ignore_index=True)
            oc = [r for L_ in ex.map(PM.olay, [(t, D[t], g_.to_dict('records'), CE.CKS) for t, g_ in H.groupby('t')], chunksize=2) for r in L_]
        H = H.merge(F.drop_duplicates(['t', 'gun']), on=['t', 'gun'], how='left')
        OK = pd.DataFrame(oc); OK = OK[OK.neden.isna()].drop(columns=['neden']) if 'neden' in OK else OK
        OK = OK.merge(H[['rid', 'stop']], on='rid')
        for c in ('h1_t', 'h1_f'): OK[c] = OK[c].astype(object).where(OK[c].notna(), None)
        G[f] = dict(H=H, OK=OK, kapan={t: D[t].Close.to_dict() for t in T})
        a2 = H[H.lik_ok & (H.gun >= '2010-01-01')]
        out['elenen'][f'faz{f}'] = dict(kurulum_2010=int(len(a2)), bil5=int(a2.bil5.fillna(False).sum()), bil10=int(a2.bil10.fillna(False).sum()),
                                        gap05=int((a2.gap_atr > 0.5).sum()), gap10=int((a2.gap_atr > 1).sum()))
        print(u, 'faz', f, out['elenen'][f'faz{f}'], 'sn', round(time.time() - t0), flush=True)
    is_ = [(f, L_, v, -1) for f in BH.FAZ for L_ in ('2h', '2a') for v in ['baz'] + SUZ + MAL]
    is_ += [(f, L_, v, r) for f in BH.FAZ for L_ in ('2h', '2a') for v in SUZ for r in range(NPL)]
    with cf.ProcessPoolExecutor(mp_context=mp.get_context('fork')) as ex: RR = dict(ex.map(calis, is_, chunksize=2))
    for L_ in ('2h', '2a'):
        base = [RR[(f, L_, 'baz', -1)] for f in BH.FAZ]; ob = BH.ort_egri(base)
        for v in SUZ + MAL:
            cv = [RR[(f, L_, v, -1)] for f in BH.FAZ]
            if any(c is None for c in cv): out['ortalama'][f'{L_} · {v}'] = dict(hata='portföy hesaplanamadı'); continue
            oc = BH.ort_egri(cv); o = {}
            pl = [BH.ort_egri([RR[(f, L_, v, r)] for f in BH.FAZ]) for r in range(NPL)] if v in SUZ and all(RR[(f, L_, v, r)] is not None for f in BH.FAZ for r in range(NPL)) else []
            for p, (a, z) in CE.PEN.items():
                cl = PM.ist(oc, a, z); ps = [PM.ist(x, a, z)[0] for x in pl]
                o[p] = dict(uc_gun_ort=cl, baz=PM.ist(ob, a, z), faz=[PM.ist(c, a, z)[0] for c in cv], baz_faz=[PM.ist(c, a, z)[0] for c in base],
                            baza_gore=BH.fark(oc, ob, a, z), bazdan_iyi_faz=int(sum(PM.ist(c, a, z)[0] > PM.ist(b, a, z)[0] for c, b in zip(cv, base))),
                            plasebo=dict(medyan=float(np.median(ps)), p=round((sum(x >= cl[0] for x in ps) + 1) / (len(ps) + 1), 3)) if ps else None)
            out['ortalama'][f'{L_} · {v}'] = o; print(u, L_, v, json.dumps(o['ANA_2010_2026'], ensure_ascii=False), flush=True)
    RU.yaz_json(out, os.path.join(HERE, f'sonuc_filtre_{u}.json')); print('süre sn', round(time.time() - t0), flush=True)
