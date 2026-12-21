"""ulcer_sinama.py'nin 2. bölümü: göstergeler canlı kurallarla birlikte (21 Ara 2026). Çalıştırma: ulcer_sinama.gostergeler çıktısı X ve
^GSPC kapanışı gs ile `piyasa_kurali_katman(X)` ve `iki_aylik(X, gs)`. Sonuçlar sonuc_ulcer.json'da.
A) SPY piyasa kuralı aylık (canlı) × gösterge yüzdeliği > %80 → yarım ağırlık. Yüzdelik yalnız geçmiş günlerden (≥500 gözlem), t-1, ayın ilk günü.
   kucuk500.calistir ile 100.000 $ (sabit 1,50 $ ücret önemsiz kalsın), Decimal, %0,10 ücret, boşta bono.
B) 2 aylık liste: islemler_gerkirilim.csv.gz hacimli 20g / tepe kırılımı, SPY<200 & <50g AL yok, SPY<200 yarım risk (%1), 3 işlem gününde bir 1. hisse,
   R60 çıkışı, %2 risk, tek işlem ≤ %50. Çarpan: gösterge 1 yıllık ortalamasının (K4b tanımı) ya da %80 yüzdeliğinin üstündeyse risk ×0,5.
   UYARI: basit çıkış sıralı portföy, günlük değerleme yok → düşüş küçük görünür; yalnız seçenekler arası göreli kıyas için."""
import bisect
from decimal import Decimal as Dm
import numpy as np, pandas as pd
import kucuk500 as K


def yuzdelik_genisleyen(s, en_az=500):
    s = s.dropna(); out = np.full(len(s), np.nan); srt = []
    for i, v in enumerate(s.values):
        if len(srt) >= en_az:
            out[i] = bisect.bisect_left(srt, v) / len(srt)
        bisect.insort(srt, v)
    return pd.Series(out, index=s.index)


def olc(o, a=None, b=None, haric2020=False, sermaye=None):
    """Yıllık % ve en büyük düşüş %. Başlangıç MALİYET ÖNCESİ (denetim #17, kucuk500 d541fa8 ile aynı): tüm dönemde sermaye
    (ilk günden bir gün önce), alt dönemde dönemden önceki son kapanış özsermayesi. haric2020: 2020 günlük getirileri zincirden çıkarılır.
    Oranlar istatistik (float); para hesabı kucuk500 içinde Decimal."""
    tum = o['ozs']
    bas = pd.Series([float(K.SERMAYE if sermaye is None else sermaye)], index=[tum.index[0] - pd.Timedelta(days=1)])
    s = pd.concat([bas, tum])
    if a:
        dil = tum.loc[a:b]
        once = s.loc[:dil.index[0]].iloc[:-1]
        s = pd.concat([once.iloc[-1:], dil])
    r = s.pct_change().dropna()
    if haric2020:
        r = r[r.index.year != 2020]
    eq = (1 + r).cumprod(); eq = pd.concat([pd.Series([1.0]), eq.reset_index(drop=True)])
    yil = len(r) / 252
    return round(100 * (eq.iloc[-1] ** (1 / yil) - 1), 2), round(100 * (eq / eq.cummax() - 1).min(), 1)


def piyasa_kurali_katman(X, adlar=('UI14', 'RV20', 'VIX'), esik=0.8):
    K.SERMAYE = Dm('100000.00')
    V = K.veri_oku(); spy = V['spy']; base = K.sinyal_piyasa(spy, V['u'], True); ilk = K.ay_ilk_gun(spy.index)
    PCT = {a: yuzdelik_genisleyen(X[a]) for a in adlar}

    def katman(a):
        p = PCT[a].reindex(spy.index).ffill(limit=3).shift(1)
        m = pd.Series(np.where(p > esik, 0.5, 1.0), index=spy.index).where(p.notna())
        w = pd.Series(np.nan, index=spy.index); w[ilk] = m[ilk]
        return w.ffill()
    T = {'piyasa kuralı aylık (canlı)': base.fillna(0), 'SPY al-tut': pd.Series(1.0, index=spy.index)}
    for a in adlar:
        T[f'piyasa kuralı × {a}>%80 yarım'] = (base * katman(a)).fillna(0)
        T[f'al-tut × {a}>%80 yarım'] = katman(a).fillna(1.0)
    out = {}
    for k, w in T.items():
        o = K.calistir(V, pd.DataFrame({'SPY': w}), '1994-01-01', '2026-12-31', nakit_faiz=True)
        out[k] = dict(tum=olc(o), tum_2020haric=olc(o, haric2020=True), y94_09=olc(o, '1994', '2009'), y10_26=olc(o, '2010', '2026'),
                      y10_26_2020haric=olc(o, '2010', '2026', True), y20_26=olc(o, '2020', '2026'), emir=o['emir'])
    return out, PCT


def secim_2a(G, gs):
    """Önce seç, sonra sonucu eksikleri at (denetim #17 madde 1): günün hacim lideri sonucu eksikse yerine 2. aday GEÇMEZ.
    Dönüş: (seçilen ve sonucu olan işlemler, sayım sözlüğü)."""
    L = G[G.hacimli & G.typ.isin(['Kırılım', 'Tepe kırılımı'])].copy()
    L['o'] = (L.typ != 'Kırılım').astype(int)
    L = L.sort_values(['t', 'gun', 'o']).drop_duplicates(['t', 'gun'])
    s50, s200 = gs.rolling(50).mean(), gs.rolling(200).mean()
    L['ust50'] = (gs > s50).reindex(L.gun).values; L['ust200x'] = (gs > s200).reindex(L.gun).values
    L = L[L.ust200x | L.ust50]; L['risk'] = np.where(L.ust200x, 0.02, 0.01)
    L['tp'] = pd.Series(np.arange(len(gs)), index=gs.index).reindex(L.gun).values
    L1 = L.sort_values(['gun', 'hacim'], ascending=[True, False]).groupby('gun').head(1)
    sec = []; son = -99
    for i, r in L1.iterrows():
        if r.tp - son >= 3:
            sec.append(i); son = r.tp
    S1 = L1.loc[sec].sort_values('gun')
    eksik = S1.R60.isna() | S1.rp60.isna()
    sayim = dict(aday=int(len(L)), aday_eksik=int((L.R60.isna() | L.rp60.isna()).sum()), secilen=int(len(S1)), secilen_eksik=int(eksik.sum()),
                 eksik_liste=[f"{t} {g.date()}" for t, g in zip(S1.t[eksik], S1.gun[eksik])])
    return S1[~eksik], sayim


def pencere_2020(T_):
    """İşlem penceresi [giriş, çıkış] 2020'ye değiyor mu (madde 3)."""
    return (T_.gun <= '2020-12-31') & (T_.c60 >= '2020-01-01')


def iki_aylik(X, gs, PCT, dosya='engine/sinama_abd/islemler_gerkirilim.csv.gz'):
    G = pd.read_csv(dosya, parse_dates=['gun', 'c60'])
    S1, sayim = secim_2a(G, gs)
    def portfoy(T_, carp):
        eq = 1.0; cash = 1.0; acik = []; curve = [(T_.gun.iloc[0], 1.0)]
        for k in T_.itertuples():
            for p in sorted([p for p in acik if p[0] <= k.gun]):
                cash += p[1] + p[2]; eq += p[2]; acik.remove(p); curve.append((p[0], eq))
            pos = min(k.risk * carp.get(k.gun, 1.0) * eq / k.rp60, 0.5 * eq)
            if pos > cash:
                continue
            cash -= pos; acik.append((k.c60, pos, k.R60 * pos * k.rp60))
        for p in sorted(acik):
            eq += p[2]; curve.append((p[0], eq))
        cv = pd.Series([x for _, x in curve], index=pd.to_datetime([d for d, _ in curve])).groupby(level=0).last()
        yrs = (cv.index[-1] - cv.index[0]).days / 365.25
        return round(100 * (cv.iloc[-1] ** (1 / yrs) - 1), 1), round(100 * (cv / cv.cummax() - 1).min(), 1)

    ADS = {'canlı (çarpan yok)': {}}
    for a in ('RV20', 'UI14', 'VIX'):
        x = X[a]
        ADS[f'{a}>1y ort yarım risk'] = pd.Series(np.where(x > x.rolling(252).mean(), 0.5, 1.0), index=x.index).to_dict()
        ADS[f'{a}>%80 yarım risk'] = pd.Series(np.where(PCT[a] > 0.8, 0.5, 1.0), index=PCT[a].index).to_dict()
    out = {}
    for ad, c in ADS.items():
        r = {}
        for dn, (x0, x1) in {'1993-2009': ('1993', '2010'), '2010-2026': ('2010', '2027')}.items():
            T = S1[(S1.gun >= x0) & (S1.gun < x1)]; r[dn] = portfoy(T, c)
            if dn == '2010-2026':
                r['2010-2026 (2020 hariç)'] = portfoy(T[~pencere_2020(T)], c)
        r['tüm'] = portfoy(S1, c); r['tüm (2020 hariç)'] = portfoy(S1[~pencere_2020(S1)], c)
        out[ad] = r
    sayim['pencere_2020'] = int(pencere_2020(S1).sum())
    sayim['giris_2019_cikis_2020'] = int(((S1.gun.dt.year == 2019) & (S1.c60.dt.year == 2020)).sum())
    sayim['giris_2020_cikis_2021'] = int(((S1.gun.dt.year == 2020) & (S1.c60.dt.year == 2021)).sum())
    return out, sayim
