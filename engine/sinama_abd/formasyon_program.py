"""Sınama 55: formasyon programı — teyit, koruma ve kırılım sonrası eleme (erdem 25 Ara 20:18-21:42, Genel Müdür isteği). Yalnız rapor; kural ve yayın değişmez.
Kaynak istekler: "tüm formasyonlarda kırılımda AL ama sahte kırılıma karşı bir şey geliştir"; Kirkpatrick/Fidelity sunumu (teyit süzgeçleri, kırılım mumu stopu,
throwback, sahte/başarısız kırılım, kama ile üçgen ayrı); "sektörlere göre ayır, çok doldurma, kırılımdan sonra bakılacak parametrelerle ele"; "RSI gibi parametreler de kullanabilirsin".

ÖN KAYIT (sonuç görülmeden yazıldı, 25 Ara 23:40 UTC):
Taban = canlıyla eşlenmiş kural (Sınama 52-53 ile aynı: esle_aday.hazirla, U0 = bizim havuz, U2 = o günkü S&P; 3 başlangıç günü). Kırılan seviye ve kırılım mumu
Sınama 52 tanımıyla (saglam_kapanis._olcu): Kırılım = önceki 20 mumun en yükseği, mum = AL mumu; Tepe kırılımı = tepe_kirilimi seviyesi, mum = AL mumu;
formasyon = formasyon_kurulumu çizgi seviyesi, mum = formasyonun kırılım mumu. ATR = trade_engine 14 g (AL mumu).
A) TEYİT (girişi değiştirir; teyit gelmezse AL yok; stop ve hedefler aynı, hedef 1 yeni girişin altında kalırsa AL yok)        · 2h, 2a
  T1 iki kapanış: ertesi gün de kapanış seviyenin üstünde → ertesi gün kapanışında AL
  T2 %1 teyit: AL günü kapanış ≥ seviye × 1,01 ise aynı; değilse sonraki 3 günde ilk kapanış ≥ seviye × 1,01 o gün AL
  T3 %3 teyit: aynı, × 1,03
  T4 üç gün tutunma: AL günü + sonraki 2 gün kapanış seviyenin üstünde → 3. gün kapanışında AL
B) KORUMA                                                                                                               · 2h, 2a
  P1 kırılım mumunun dibinde stop (giriş aynı; dip girişin altında değilse eski stop)
  P2 throwback girişi: sonraki 10 günde ilk gün düşük ≤ seviye + 0,25 ATR ve kapanış > seviye → o gün kapanışında AL; gelmezse AL yok (stop/hedef aynı)
  P3 başarısız kırılım çıkışı (yaklaşık): stop = seviye − 0,25 ATR (girişin altındaysa; değilse eski stop)
C) FORMASYON TÜRÜ (kırılımlar aynı)                                                                                      · 2h
  F1 formasyondan yalnız düşen kama;  F2 formasyondan yalnız alçalan/daralan üçgen   (F0 formasyon yok = Sınama 52 K3, yeniden koşulmaz)
D) KIRILIM SONRASI DEVAM (girişi değiştirir)                                                                              · 2h, 2a
  D1 ertesi gün kapanış AL mumunun tepesinin üstünde → ertesi gün kapanışında AL;  D2 D1 + ertesi gün hacmi ≥ 20 g ort.
E) ELEME (yalnız süzgeç)                                                                                                  · 2h, 2a
  E1 aşırı uzama yok: (kapanış − SMA20) ≤ 2 ATR;  E2 (kapanış − SMA50) ≤ 3 ATR
  E3 sektör başına en çok 1 hisse;  E4 en çok 2 (aynı gün, aynı SIC grubu = Sınama 41 grubu, hacim sırasıyla; listeye göre ayrı)
  E5 sektör içi göreli güç: 126 g getiri o günkü SIC grubu ortalamasının üstünde
  E6 dar risk: (giriş − stop) ≤ 2 ATR [kendi];  E7 kırılım öncesi daralma: önceki gün ATR10/ATR50 ≤ 0,8 [kendi]
G) KIRILIM GÜNÜ GÖSTERGELERİ (yalnız süzgeç)                                                                              · 2h, 2a
  G1 RSI14 ≥ 50;  G2 RSI14 ≤ 70 (aşırı alım dışı);  G3 MACD > sinyal;  G4 ADX14 ≥ 20;  G5 ADX14 ≥ 25;  G6 OBV 20 g eğimi artı
Önceden sınanıp yeniden koşulmayanlar: 52 (fitil, kapanış yeri, 0,25/0,5 ATR pay, hacim 1,5/2×, kgun, 20 g zirve, formasyon yok), 53 (kama trendde, kama süresi,
shooting star, Bollinger±MACD), 41 (sektör gücü), 33 (göreli güç), 36-37 (RSI/MACD uyumu).
Olay ölçüsü (portföy değil, rapor): sahte kırılım oranı = AL'dan sonraki 10 günde kapanış kırılan seviyenin altına iner; kaynak ve formasyon türüne göre,
20 g getiri sahte/gerçek ayrı.
Ölçüt, plasebo (10), dönemler ve erdem'in 25 Ara üç şartı Sınama 52 ile aynı (saglam_kapanis.py docstring). Teyit/koruma adaylarında plasebo, Sınama 53 B3b
gibi aday havuzundan (asıl + o adayın kopyaları) aynı paydaki rastgele seçimdir.
Aday sayısı: 46 (52: 18, 53: 11 → bu seride toplam 75; çoklu deneme payı raporda yazılır). U2 yalnız U0'da en az bir başlangıç gününde 'geçti' olan adaylarla
koşulur (formasyon_program.py U2 0 --u0-gecen), süre sınırı yüzünden; bu seçim raporda yazılır.
DEĞİŞİKLİK 26 Ara (U0 sonucu görüldükten sonra, issue #28): U2 seçimi temel değil üç şartla birleşik karara göre; geçen yoksa U2 koşulmaz.
BİLGİ KOŞUSU 26 Ara (Genel Müdür isteği, karar kuralı değişmez): U2'de 'T3 %3 teyit · 2a' ve 'G5 ADX ≥ 25 · 2a' üç günde koşulur
(formasyon_program_u2bilgi_f*.py); ikisi de U0'da üç şartla geçmedi, raporda bu etiketle yazılır.
Çıktı: sonuc_formasyon_program_<evren>[_f..].json."""
import os, sys, json, concurrent.futures as cf, warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(HERE); sys.path.insert(0, ENG); sys.path.insert(0, HERE)
import saglam_kapanis as SK
EA, YD, RU = SK.EA, SK.YD, SK.RU

KOPYA = ('T1', 'T2', 'T3', 'T4', 'P1', 'P2', 'P3', 'D1', 'D2')
_IKI = [
    ('T1 iki kapanış teyidi', 'T1'), ('T2 %1 teyit (3 gün)', 'T2'), ('T3 %3 teyit (3 gün)', 'T3'), ('T4 üç gün tutunma', 'T4'),
    ('P1 kırılım mumu dibinde stop', 'P1'), ('P2 throwback girişi (10 gün)', 'P2'), ('P3 seviye − 0,25 ATR stop', 'P3'),
    ('D1 ertesi gün tepe üstü kapanış', 'D1'), ('D2 D1 + ertesi gün hacmi ≥ ort.', 'D2'),
    ('E1 SMA20 uzaklığı ≤ 2 ATR', 'f_uz20'), ('E2 SMA50 uzaklığı ≤ 3 ATR', 'f_uz50'),
    ('E3 sektör başına en çok 1', 'f_sek1'), ('E4 sektör başına en çok 2', 'f_sek2'), ('E5 sektör içi göreli güç (126 g)', 'f_srg'),
    ('E6 risk ≤ 2 ATR [kendi]', 'f_risk2'), ('E7 kırılım öncesi daralma [kendi]', 'f_daral'),
    ('G1 RSI ≥ 50', 'f_rsi50'), ('G2 RSI ≤ 70', 'f_rsi70'), ('G3 MACD > sinyal', 'f_macd'), ('G4 ADX ≥ 20', 'f_adx20'), ('G5 ADX ≥ 25', 'f_adx25'), ('G6 OBV 20 g eğimi artı', 'f_obv'),
]
ADAY = {}
for ad, p in _IKI:
    for L_ in ('2h', '2a'):
        ADAY[f'{ad} · {L_}'] = (L_, 'suzgec_tut', ('f_' + p) if p in KOPYA else (p + ('_' + L_ if p in ('f_sek1', 'f_sek2') else '')))
ADAY['F1 formasyondan yalnız düşen kama · 2h'] = ('2h', 'suzgec_tut', 'f_kama')
ADAY['F2 formasyondan yalnız üçgenler · 2h'] = ('2h', 'suzgec_tut', 'f_ucgen')
KTUR = {ad: v[2][2:] for ad, v in ADAY.items() if v[2][2:] in KOPYA}
BAY = sorted({p for _, _, p in ADAY.values()})
SECIM = set()                   # U2'de koşulacak aday adları (boş = hepsi)


def _adx(H_, L_, C_, n=14):
    up = np.diff(H_, prepend=np.nan); dn = -np.diff(L_, prepend=np.nan)
    pdm = np.where((up > dn) & (up > 0), up, 0.0); ndm = np.where((dn > up) & (dn > 0), dn, 0.0)
    pc = np.roll(C_, 1); pc[0] = np.nan
    tr = np.nanmax(np.vstack([H_ - L_, np.abs(H_ - pc), np.abs(L_ - pc)]), axis=0)
    w = lambda x: pd.Series(x).ewm(alpha=1 / n, adjust=False).mean().to_numpy()
    atr = w(tr)
    with np.errstate(divide='ignore', invalid='ignore'):
        pdi = 100 * w(pdm) / atr; ndi = 100 * w(ndm) / atr; dx = 100 * np.abs(pdi - ndi) / (pdi + ndi)
    return w(np.nan_to_num(dx)), tr


def _olc(a):
    """(t, OHLCV, [(k_, gun, kaynak, entry, stop, t1)]) -> asıl satır ölçüleri + kopya girişleri."""
    import trade_engine as TE, abd_liste as AL, re
    t, d, rows = a; out = []
    try:
        full = TE.ind(d)
        if len(full) < 60: return out
    except Exception: return out
    ix = full.index; Hh, Ll, C, V = (full[k].to_numpy(float) for k in ('High', 'Low', 'Close', 'Volume'))
    VM = full.VMA.to_numpy(float); AT = full.ATR.to_numpy(float); RSI = full.RSI.to_numpy(float); MC = full.MACD.to_numpy(float); SG = full.SIG.to_numpy(float)
    c_ = full.Close.astype(float); S20 = c_.rolling(20).mean().to_numpy(); S50 = c_.rolling(50).mean().to_numpy()
    ADX, TR = _adx(Hh, Ll, C); A10 = pd.Series(TR).rolling(10).mean().to_numpy(); A50 = pd.Series(TR).rolling(50).mean().to_numpy()
    OBV = np.cumsum(np.sign(np.diff(C, prepend=C[0])) * np.nan_to_num(V)); n = len(C)
    for k, gun, kay, e0, s0, t10 in rows:
        o = dict(k_=k, sev=np.nan, f_ad=None, kop={})
        try:
            i = ix.get_loc(pd.Timestamp(gun)); A_ = AT[i]; ib = i
            hi20 = float(Hh[i - 20:i].max()); sev = np.nan
            if kay.endswith('Kırılım'): sev = hi20
            elif kay.endswith('Tepe kırılımı'):
                tp = AL.tepe_kirilimi(full.iloc[:i + 1]); m = re.search(r'\(([\d,\.]+)\)', tp['why']) if tp else None
                sev = float(m.group(1).replace(',', '')) if m else np.nan
            elif kay.endswith('formasyon'):
                f = AL.formasyon_kurulumu(full.iloc[:i + 1])
                if f:
                    F = f[0]['formasyon']; sev = float(F['seviye']); o['f_ad'] = F['ad']; ib = ix.get_loc(pd.Timestamp(F['gun']))
            o.update(sev=sev, atr=A_, rsi=RSI[i], macd_ok=bool(MC[i] > SG[i]), adx=ADX[i], obv_ok=bool(i >= 20 and OBV[i] > OBV[i - 20]),
                     uz20=(C[i] - S20[i]) / A_ if A_ > 0 else np.nan, uz50=(C[i] - S50[i]) / A_ if A_ > 0 else np.nan,
                     risk=(e0 - s0) / A_ if A_ > 0 else np.nan, daral=(A10[i - 1] / A50[i - 1]) if (i >= 51 and A50[i - 1] > 0) else np.nan,
                     ust1=bool(sev == sev and C[i] >= 1.01 * sev), ust3=bool(sev == sev and C[i] >= 1.03 * sev))
            if i + 10 < n and sev == sev:
                o['sahte10'] = bool(np.min(C[i + 1:i + 11]) < sev)
            if i + 20 < n: o['r20'] = C[i + 20] / C[i] - 1
            kp = {}
            if sev == sev:
                if i + 1 < n and C[i + 1] > sev: kp['T1'] = (i + 1, C[i + 1], s0)
                for ad_, x in (('T2', 1.01), ('T3', 1.03)):
                    if C[i] < x * sev:
                        for j in range(i + 1, min(i + 4, n)):
                            if C[j] >= x * sev: kp[ad_] = (j, C[j], s0); break
                if i + 2 < n and C[i + 1] > sev and C[i + 2] > sev: kp['T4'] = (i + 2, C[i + 2], s0)
                for j in range(i + 1, min(i + 11, n)):
                    if Ll[j] <= sev + 0.25 * A_ and C[j] > sev: kp['P2'] = (j, C[j], s0); break
                s3 = sev - 0.25 * A_
                kp['P3'] = (i, e0, s3 if s3 < e0 else s0)
            kp['P1'] = (i, e0, Ll[ib] if Ll[ib] < e0 else s0)
            if i + 1 < n and C[i + 1] > Hh[i]:
                kp['D1'] = (i + 1, C[i + 1], s0)
                if VM[i + 1] > 0 and V[i + 1] >= VM[i + 1]: kp['D2'] = (i + 1, C[i + 1], s0)
            o['kop'] = {kt: (ix[j], float(e), float(s)) for kt, (j, e, s) in kp.items()}
        except Exception: pass
        out.append(o)
    return out


def hazirla(u, faz, H, D, *a):
    T, spy, vix, gunler, dur, tpi = a[:6]; UY = a[9]
    H = H.reset_index(drop=True).copy(); H['k_'] = np.arange(len(H))
    is_ = [(t, D[t], list(zip(g.k_, g.gun, g.kaynak, g.entry, g.stop, g.t1))) for t, g in H.groupby('t') if t in D]
    with cf.ProcessPoolExecutor() as ex: R_ = [o for L_ in ex.map(_olc, is_, chunksize=4) for o in L_]
    M = pd.DataFrame([{k: v for k, v in o.items() if k != 'kop'} for o in R_])
    kop = []
    for o in R_:
        for kt, (g_, e, s) in o['kop'].items(): kop.append(dict(k_=o['k_'], ktur=kt, gun_y=g_, entry_y=e, stop_y=s))
    K = pd.DataFrame(kop)
    H = H.merge(M, on='k_', how='left')
    if len(K):
        K = K.merge(H.drop(columns=[c for c in ('ktur',) if c in H]), on='k_', how='left')
        K['gun'] = pd.to_datetime(K.gun_y); K['entry'] = K.entry_y; K['stop'] = K.stop_y; K['ref'] = K.entry_y
        if 'h2p' in K: K['h2p'] = K.t2 / K.entry - 1
        K = K[(K.t1 > K.entry) & (K.stop < K.entry)].copy(); K['dur'] = K.gun.map(dur); K['tp'] = K.gun.map(tpi)
        K = K[K.dur.notna() & K.tp.notna()].drop(columns=['gun_y', 'entry_y', 'stop_y'])
    gerek = {KTUR[ad] for ad in aday_tanim() if ad in KTUR}          # yalnız koşulacak adayların kopyaları (U2 süre sınırı)
    if len(K): K = K[K.ktur.isin(gerek)]
    H['kopya'] = False; H['ktur'] = None
    if len(K): K['kopya'] = True
    form = H.kaynak.str.endswith('formasyon')
    ev0 = dict(olcu_yok=int(H.atr.isna().sum()), seviye_yok=int(H.sev.isna().sum()),
               kopya={str(k): int(v) for k, v in (K.ktur.value_counts().items() if len(K) else [])}, asil=int(len(H)),
               sahte_kirilim={})
    grp_ = H.kaynak.where(~form, 'formasyon: ' + H.f_ad.fillna('?'))
    for gk, gg in H.groupby(grp_):
        ss = gg.sahte10.dropna().astype(bool); r = gg.r20
        ev0['sahte_kirilim'][str(gk)] = dict(n=int(len(ss)), sahte_pay=round(float(ss.mean()), 3) if len(ss) else None,
                                             r20_sahte=round(float(r[gg.sahte10 == True].mean()), 4) if (gg.sahte10 == True).any() else None,
                                             r20_gercek=round(float(r[gg.sahte10 == False].mean()), 4) if (gg.sahte10 == False).any() else None)
    Hx = pd.concat([H, K], ignore_index=True) if len(K) else H
    Hx = Hx.drop(columns=['k_'])
    g, ev = SK._hz(u, faz, Hx, D, *a)
    G_ = g['H']; ky = G_.kopya.fillna(False).astype(bool); G_['kopya'] = ky; form = G_.kaynak.str.endswith('formasyon')
    asl = ~ky
    G_['f_uz20'] = asl & (G_.uz20 <= 2); G_['f_uz50'] = asl & (G_.uz50 <= 3); G_['f_risk2'] = asl & (G_.risk <= 2); G_['f_daral'] = asl & (G_.daral <= 0.8)
    G_['f_rsi50'] = asl & (G_.rsi >= 50); G_['f_rsi70'] = asl & (G_.rsi <= 70); G_['f_macd'] = asl & G_.macd_ok.fillna(False).astype(bool)
    G_['f_adx20'] = asl & (G_.adx >= 20); G_['f_adx25'] = asl & (G_.adx >= 25); G_['f_obv'] = asl & G_.obv_ok.fillna(False).astype(bool)
    G_['f_kama'] = asl & (~form | (G_.f_ad == 'Düşen kama')); G_['f_ucgen'] = asl & (~form | G_.f_ad.isin(['Alçalan üçgen', 'Daralan üçgen']))
    sev_yok = G_.sev.isna()
    for kt in KOPYA:
        kk = ky & (G_.ktur == kt)
        if kt == 'T2': G_['f_T2'] = (asl & (G_.ust1.fillna(False).astype(bool) | sev_yok)) | kk
        elif kt == 'T3': G_['f_T3'] = (asl & (G_.ust3.fillna(False).astype(bool) | sev_yok)) | kk
        elif kt in ('T1', 'T4', 'P2', 'P3'): G_['f_' + kt] = (asl & sev_yok) | kk          # seviye ölçülemeyen asıl satır olduğu gibi kalır (sayısı raporda)
        else: G_['f_' + kt] = kk
    # sektör: Sınama 41 SIC grubu; 126 g getiri o gün grup ortalaması
    P126 = pd.DataFrame({t: D[t].Close.pct_change(126) for t in T}).reindex(gunler)
    grp, GR, GM = YD.sektor(T, P126, UY if u == 'U2' else None)
    G_['sgrp'] = G_.t.map(lambda x: grp.get(x) or ('t:' + x))
    gm = np.array([GM[grp[t]].get(gn, np.nan) if grp.get(t) else np.nan for t, gn in zip(G_.t, G_.gun)])
    G_['f_srg'] = asl & (G_.r126 > gm)
    for L_ in ('2h', '2a'):
        B = G_[asl & (G_.dur != 'kapali')]
        if L_ == '2a': B = B[B.kaynak != 'canlı:formasyon']
        B = B.sort_values(['gun', 'hk', 'rid'], ascending=[True, False, True]).drop_duplicates(['t', 'gun'])
        r_ = B.groupby(['gun', 'sgrp']).cumcount()
        for N in (1, 2): G_[f'f_sek{N}_{L_}'] = G_.rid.isin(set(B.rid[r_ < N]))
    for c in BAY: G_[c] = G_[c].fillna(False).astype(bool)
    ev['program'] = dict(ev0, sektor_grupsuz=round(float(G_.sgrp.str.startswith('t:')[asl].mean()), 3),
                         bayrak={c: round(float(G_[c][asl].mean()), 3) for c in BAY if not c[2:] in KOPYA})
    g['H_tum'] = G_; g['H'] = G_[asl].reset_index(drop=True)
    print(u, 'faz', faz, 'program ölçüleri', json.dumps(ev['program'], ensure_ascii=False), flush=True)
    return g, ev


_kos_sk = SK.kos
def kos(a):
    u, ad, rep = a
    if ad in KTUR:
        for L_ in ('2h', '2a'):
            for m_ in (0.002, 0.004): SK._taban(u, L_, m_)      # taban önbelleği kopyasız H ile dolsun
        g = YD.U[u]; s = g['H']; Ht = g['H_tum']; g['H'] = Ht[~Ht.kopya | (Ht.ktur == KTUR[ad])].reset_index(drop=True)
        try: return _kos_sk(a)
        finally: g['H'] = s
    return _kos_sk(a)


def aday_tanim(): return {k: v for k, v in ADAY.items() if not SECIM or k in SECIM}


def yaz_json(out, yol):
    return SK._yaz(dict(out, aciklama=__doc__.split('\n')[0], u2_secim=sorted(SECIM) or None),
                   yol.replace('sonuc_esle_aday_', 'sonuc_formasyon_program_').replace('sonuc_saglam_kapanis_', 'sonuc_formasyon_program_'))


def u0_gecen(yol=HERE):
    """U2 seçimi: U0'da en az bir başlangıç gününde üç şartla birleşik kararı 'geçti' olan adaylar (küme).
    Değişiklik 26 Ara (issue #28, yorum 8079975559): ön kayıttaki temel 'geçti' yerine birleşik karar; karar kayıtlı sonuçlardan
    ozet_yeniden.birlesik_karar ile yeniden hesaplanır (özetteki eski alanlara güvenilmez)."""
    import ozet_yeniden as OY
    s = set()
    for f in ('', '_f0', '_f1', '_f2'):
        p = os.path.join(yol, f'sonuc_formasyon_program_U0{f}.json')
        if not os.path.exists(p): continue
        for fz, so in json.load(open(p, encoding='utf-8')).get('sonuc', {}).items():
            for k, o in so.items():
                if isinstance(o, dict) and ' · ' in k and OY.birlesik_karar(o.get('karar'), o.get('uc_sart')) == 'geçti': s.add(k.split(' · ', 1)[1])
    return s


EA.aday_tanim = aday_tanim; YD.aday_tanim = aday_tanim; EA.hazirla = hazirla; YD.kos = kos; RU.yaz_json = yaz_json; EA.RU.yaz_json = yaz_json

if __name__ == '__main__':
    u = sys.argv[1] if len(sys.argv) > 1 else 'U0'
    fz = tuple(int(x) for x in sys.argv[2].split(',')) if len(sys.argv) > 2 and not sys.argv[2].startswith('--') else EA.FAZLAR
    if '--u0-gecen' in sys.argv:
        SECIM.update(u0_gecen()); print('U2 seçimi (U0 en az bir günde geçen):', sorted(SECIM), flush=True)
        if not SECIM: print('U0da geçen aday yok; U2 koşulmadı'); sys.exit(0)
    EA.main(u, fz)
