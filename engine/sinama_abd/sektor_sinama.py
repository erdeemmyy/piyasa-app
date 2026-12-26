"""Motor-ABD sınaması 41: sektör gücü (erdem 21 Ara 21:17 Z "sektör gücü fikri sınansın"; TrendSpider raporu kendi aday fikri; Moskowitz & Grinblatt 1999).
ÖN KAYIT (sonuçtan önce):
- Havuz: canli_havuz.csv.gz (canlı kurulumlar). Portföy portfoy_mtm (ertesi açılış, bono, %0,2), canlı kurallar: 2h her taramada ilk 3 (10 g, H1 yarı satış),
  2a 3 günde bir 1. (60 g, hedef ×1,5, %2 risk, SPY<200&>50g'de %1). SPY<200 ve <50 g'de AL yok.
- Sektör ölçüleri (kurulum günü, yalnız o güne kadarki veri):
  S1 akran sektörü: SEC SIC 2 hane grubu (≥ 5 hisse, yoksa 1 hane) hisselerinin 126 g ortalama getirisi, gruplar arası günlük yüzdelik sıra (Sınama 33 ile aynı tanım).
  S2 SPDR sektör ETF'si (SIC → XLB/XLE/XLF/XLI/XLK/XLP/XLU/XLV/XLY eşlemesi aşağıda; Aralık 1998 başlar): ETF 126 g getirisi − SPY'ninki.
- Bayraklar: akran üst üçte bir (S1 ≥ 2/3), akran üst yarı (S1 ≥ 0,5), ETF SPY'dan güçlü (S2 > 0), ETF 9 sektörde ilk 3.
  Kendi adaylarım (ayrı raporlanır): O1 sektör içi lider (hisse 126 g getirisi kendi akran grubunun ortalamasından yüksek VE akran üst yarı);
  O2 sektör dönüşü (akran 63 g sırası − 126 g sırası ≥ 0,3).
- Biçimler: öne (bayraklı kurulum aynı gün sıralamada önce), yalnız (bayraksızlar İZLEME). Plasebo: aynı ay ve sayıda rastgele bayrak, öne biçiminde 3 tekrar.
- "Açıkça iyi": iki listeden birinde öne ya da yalnız biçimi A (1993-2009) ve B (2010-2026) dönemlerinin ikisinde de tabandan iyi, B'de üç plasebonun en iyisinden iyi,
  en büyük düşüş ≤ taban + 5 puan. ETF bayrakları 1999 öncesi yok (bayraksız sayılır; 1993-1998 sonuçları tabana eşittir/yalnız biçiminde boş).
UYARI: bugünkü hisse listesi (hayatta kalma yanlılığı); SIC kodu bugünkü (şirketin geçmişteki sektörü farklı olabilir).
Çıktı: sonuc_sektor.json, sektor_sic.csv.gz (SIC kopyası), sektor_etf.csv.gz (ETF kapanışları)."""
import os, sys, time, concurrent.futures as cf, warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(HERE); sys.path.insert(0, ENG); sys.path.insert(0, HERE)
import portfoy_mtm as PM
import rsi_uyum_sinama as RU
import rsi_kirilim_sinama as RK
from tarihsel_sinama import veri

CKS = {'10_1.0_1_1': (10, 1.0, True, True), '60_1.5_0_1': (60, 1.5, False, True)}
LKEY = {'2h': '10_1.0_1_1', '2a': '60_1.5_0_1'}
ETFS = ['XLB', 'XLE', 'XLF', 'XLI', 'XLK', 'XLP', 'XLU', 'XLV', 'XLY']


def sic_etf(s):
    """SIC → SPDR sektör ETF'si (yaklaşık eşleme, 9 özgün sektör)."""
    if s is None or s != s: return None
    s = int(s)
    if 1300 <= s <= 1399 or 2900 <= s <= 2999 or s in (4610, 4612, 4613, 4619, 4922, 4923): return 'XLE'
    if s < 1500 or 2600 <= s <= 2699 or 2800 <= s <= 2829 or 2840 <= s <= 2899 or 3000 <= s <= 3099 or 3200 <= s <= 3399 or 2400 <= s <= 2499: return 'XLB'
    if 2830 <= s <= 2836 or 3841 <= s <= 3851 or 8000 <= s <= 8099 or s in (5122, 8731): return 'XLV'
    if 2000 <= s <= 2199 or 5400 <= s <= 5499 or s == 5912: return 'XLP'
    if 3570 <= s <= 3579 or 3600 <= s <= 3699 and not 3630 <= s <= 3639 or 3820 <= s <= 3829 or 7370 <= s <= 7379 or 4800 <= s <= 4899 or s in (3577, 3661, 3663, 3669, 3674, 3679): return 'XLK'
    if 4900 <= s <= 4999: return 'XLU'
    if 6000 <= s <= 6799: return 'XLF'
    if 2200 <= s <= 2399 or 2500 <= s <= 2599 or 2700 <= s <= 2799 or 3100 <= s <= 3199 or 3630 <= s <= 3639 or 3711 <= s <= 3716 or 3900 <= s <= 3999 \
            or 5200 <= s <= 5999 or 7000 <= s <= 7299 or 7800 <= s <= 7999: return 'XLY'
    return 'XLI'


def etf_kapanis(gunler):
    fn = os.path.join(HERE, 'sektor_etf.csv.gz')
    if os.path.exists(fn): return pd.read_csv(fn, parse_dates=['Date']).set_index('Date')
    import yfinance as yf
    x = yf.download(ETFS, start='1998-12-01', interval='1d', auto_adjust=True, progress=False, threads=True)['Close']
    x = x[ETFS].reindex(gunler).ffill(); x.index.name = 'Date'; x.to_csv(fn); return x


if __name__ == '__main__':
    t0 = time.time(); D = veri(); spy = D['SPY']; gunler = spy.index
    X = pd.read_csv(os.path.join(HERE, 'canli_havuz.csv.gz'), parse_dates=['gun']); X = X[X.t.isin(D.keys())].reset_index(drop=True); X['rid'] = X.index
    out = dict(tarih=str(pd.Timestamp.today().date()), aciklama=__doc__.split('\n')[0], havuz=int(len(X)))
    # SIC: tüm hisseler (akran grubu bütün evrenden)
    T = [t for t in D if t != 'SPY']; sic = PM.sic_al(T)
    pd.DataFrame(dict(t=list(sic), sic=list(sic.values()))).to_csv(os.path.join(HERE, 'sektor_sic.csv.gz'), index=False)
    out['sic'] = dict(hisse=len(T), sic_bulunan=len(sic))
    R126 = pd.DataFrame({t: D[t].Close.pct_change(126) for t in T}).reindex(gunler); R63 = pd.DataFrame({t: D[t].Close.pct_change(63) for t in T}).reindex(gunler)
    grp = {t: (f'{sic[t] // 100:02d}' if t in sic else None) for t in T}
    say = pd.Series([g for g in grp.values() if g]).value_counts(); grp = {t: (g if g and say.get(g, 0) >= 5 else (g[0] if g else None)) for t, g in grp.items()}
    gl = sorted(set(v for v in grp.values() if v)); uy = {g: [t for t in T if grp.get(t) == g] for g in gl}
    GM126 = pd.DataFrame({g: R126[uy[g]].mean(axis=1) for g in gl}); GM63 = pd.DataFrame({g: R63[uy[g]].mean(axis=1) for g in gl})
    GR126, GR63 = GM126.rank(axis=1, pct=True), GM63.rank(axis=1, pct=True)
    def al(M, t, g): return M[grp[t]].get(g, np.nan) if grp.get(t) else np.nan
    X['grp'] = X.t.map(grp); X['s1'] = [al(GR126, t, g) for t, g in zip(X.t, X.gun)]; X['s1_63'] = [al(GR63, t, g) for t, g in zip(X.t, X.gun)]
    X['grp_ort'] = [al(GM126, t, g) for t, g in zip(X.t, X.gun)]; X['h126'] = [R126[t].get(g, np.nan) for t, g in zip(X.t, X.gun)]
    E = etf_kapanis(gunler); E126 = E.pct_change(126); sp126 = spy.Close.pct_change(126); ER = E126.rank(axis=1, ascending=False)
    X['etf'] = X.t.map(lambda t: sic_etf(sic.get(t)))
    X['s2'] = [E126[e].get(g, np.nan) - sp126.get(g, np.nan) if e else np.nan for e, g in zip(X.etf, X.gun)]
    X['s2_sira'] = [ER[e].get(g, np.nan) if e else np.nan for e, g in zip(X.etf, X.gun)]
    BAY = {'akran üst üçte bir': X.s1 >= 2 / 3, 'akran üst yarı': X.s1 >= 0.5, 'ETF SPYdan güçlü (126 g)': X.s2 > 0, 'ETF 9 sektörde ilk 3': X.s2_sira <= 3}
    KENDI = {'O1 sektör içi lider': (X.h126 > X.grp_ort) & (X.s1 >= 0.5), 'O2 sektör dönüşü': (X.s1_63 - X.s1) >= 0.3}
    for ad, m in {**BAY, **KENDI}.items(): X[f'b_{ad}'] = m.fillna(False).astype(bool)
    out['dolu'] = dict(s1=round(float(X.s1.notna().mean()), 4), s2=round(float(X.s2.notna().mean()), 4), etf_dagilim=X.etf.value_counts().to_dict(),
                       bayrak_pay={ad: round(float(X[f'b_{ad}'].mean()), 4) for ad in {**BAY, **KENDI}})
    print('dolu', out['dolu'], 'sn', round(time.time() - t0), flush=True)
    # bayrak düzeyi: kurulumların 10/60 g sonucu (R) bayraklı vs bayraksız, dönemlere göre
    with cf.ProcessPoolExecutor() as ex:
        ol = [r for L_ in ex.map(PM.olay, [(t, D[t], g.to_dict('records'), CKS) for t, g in X.groupby('t')], chunksize=2) for r in L_]
    OL = pd.DataFrame(ol); OK = OL[OL.neden.isna()].drop(columns=['neden']) if 'neden' in OL else OL
    OK = OK.merge(X[['rid', 'stop']], on='rid')
    hk = pd.read_csv(os.path.join(HERE, 'hedge_veri.csv.gz'), parse_dates=['Date']).set_index('Date')['^IRX'].dropna().reindex(gunler).ffill()
    irx = hk.shift(1).to_dict(); kapan = {t: D[t].Close.to_dict() for t in X.t.unique()}
    r2h = lambda k: 0.01; r2a = lambda k: 0.02 if k['dur'] == 'normal' else 0.01
    sut = ['t', 'gun', 'kaynak', 'hk', 'dur', 'tp', 'rid']; egri = {}; out['portfoy'] = {}
    # kurulum getirisi (R değil yüzde): bayraklı / bayraksız ortalama, dönem
    OKm = OK.merge(X[['rid', 'gun'] + [c for c in X if c.startswith('b_')]], on='rid')
    OKm['getiri'] = OKm.cikis_f / OKm.giris_f - 1; OKm['donem'] = np.where(OKm.gun.dt.year <= 2009, 'A', 'B')
    out['kurulum'] = {L_: {ad: {d_: dict(bayrakli=round(float(z[z[f'b_{ad}']].getiri.mean()), 4), bayraksiz=round(float(z[~z[f'b_{ad}']].getiri.mean()), 4),
                                         n_bayrakli=int(z[f'b_{ad}'].sum()), n=int(len(z))) for d_, z in OKm[OKm.sec == LKEY[L_]].groupby('donem')}
                           for ad in {**BAY, **KENDI}} for L_ in ('2h', '2a')}

    def kos(ad, Y, listeler=('2h', '2a')):
        for L_ in listeler:
            rf = r2h if L_ == '2h' else r2a; S = PM.sec_hafta(Y) if L_ == '2h' else PM.sec_ay(Y)
            T_ = S.merge(OK[OK.sec == LKEY[L_]].drop(columns=['sec']), on='rid'); T_['sira'] = T_.groupby('gun').cumcount()
            try:
                cv, df_, atl = PM.portfoy(T_, rf, kapan, 0.002, True, irx, gunler)
                o = dict(secilen=int(len(S)), islem=int(len(df_)), nakitten_atlanan=int(atl), **PM.rap(cv, egri.get((L_, 'baz'))))
            except Exception as ex_:
                out['portfoy'][f'{L_} · {ad}'] = dict(hata=f'{type(ex_).__name__}: {ex_}'); continue
            egri[(L_, ad)] = cv; out['portfoy'][f'{L_} · {ad}'] = o
            print(L_, ad, [round(float(v), 1) for v in o['tum'][:2]], 'A', [round(float(v), 1) for v in o['A_1993_2009'][:2]], 'B', [round(float(v), 1) for v in o['B_2010_2026'][:2]],
                  'oy', [round(float(v), 1) for v in o['on_yil']], 't', o.get('nw_t_fark'), flush=True)
    kos('baz', X[sut])
    for ad in {**BAY, **KENDI}:
        f = f'b_{ad}'; Y = X[sut + [f]]
        kos(f'{ad} · öne', Y.assign(hk=Y.hk + np.where(Y[f], 1e6, 0)))
        kos(f'{ad} · yalnız', Y[Y[f]])
        for r in range(3):
            pf = f'pl_{r}'; Zp = Y.assign(**{pf: RK.plasebo_bayrak(Y, f, 41 + 10 * r)})
            kos(f'plasebo {ad} {r} · öne', Zp.assign(hk=Zp.hk + np.where(Zp[pf], 1e6, 0)))
    karar = {}
    for L_ in ('2h', '2a'):
        b = out['portfoy'].get(f'{L_} · baz')
        for ad in {**BAY, **KENDI}:
            pl = [out['portfoy'].get(f'{L_} · plasebo {ad} {r} · öne') for r in range(3)]
            for bic in ('öne', 'yalnız'):
                e = out['portfoy'].get(f'{L_} · {ad} · {bic}')
                if not (b and e and 'tum' in e and all(p and 'tum' in p for p in pl)): karar[f'{L_} · {ad} · {bic}'] = 'hesaplanamadı'; continue
                iyi = (e['A_1993_2009'][0] > b['A_1993_2009'][0] and e['B_2010_2026'][0] > b['B_2010_2026'][0]
                       and e['B_2010_2026'][0] > max(p['B_2010_2026'][0] for p in pl) and e['tum'][1] >= b['tum'][1] - 5)
                karar[f'{L_} · {ad} · {bic}'] = 'açıkça iyi' if iyi else 'geçmedi'
    out['karar'] = karar; print('karar', karar, flush=True)
    RU.yaz_json(out, os.path.join(HERE, 'sonuc_sektor.json'))
    print('süre sn', round(time.time() - t0))
