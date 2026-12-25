"""Sınama 53: teknik analiz el kitabından üç aday (erdem 25 Ara, "Technical Analysis Handbook" PDF; Genel Müdür isteği). Yalnız rapor; kural ve yayın değişmez.
Sınama 52 (saglam_kapanis.py) düzeni, ölçütü ve erdem'in 25 Ara üç şartı aynen; taban aynı canlıyla eşlenmiş kural.

ÖN KAYIT (sonuç görülmeden yazıldı, 25 Ara; kitap s. 25 ve s. 28-29 okundu):
B1 "a falling wedge in an uptrend is bullish" (s. 25): DÜŞEN KAMA kurulumu yalnız kama başladığında (ts_formasyon 'bas' mumu) yükseliş trendi varsa AL.
   Trend tanımı: bas mumunda kapanış > SMA200 VE SMA200(bas) > SMA200(bas − 20). Diğer formasyonlar (alçalan/daralan üçgen) ve kırılımlar aynı.  · 2h
B2 kama süresi (s. 25: "usually between three and six months"): süre = kırılım mumu − bas (işlem günü). Dağılım raporlanır.
   B2a düşen kama yalnız süre ≥ 63 işlem günü (~3 ay) · 2h;  B2b düşen kama yalnız süre < 63 (karşılaştırma) · 2h.
B3 shooting star (s. 28-29): AL mumunda üst fitil ≥ 2 × gövde, alt fitil ≤ mum boyunun %10'u, üst fitil > 0.
   B3a shooting star AL mumunda → AL yok (tüm kurulum türleri) · 2h, 2a.
   B3b shooting star AL mumunda → AL ancak sonraki 3 mumdan birinde kapanış o mumun tepesini aşarsa, o günün kapanışında (stop ve hedefler aynı;
       hedef 1 yeni girişin altında kalırsa AL yok) · 2h, 2a.
Ek (25 Ara, erdem'in 2. makalesi: Lakhwan ve Dave, Bollinger/MACD; al-sat sınaması yok; ön kayıt sonuç görülmeden):
C1 Bollinger daralması + hacimli kırılım: AL mumundan önceki 5 mumdan birinde bant genişliği (20 g, 2σ; (üst − alt) / orta) kendi önceki 120 mumunun
   (AL'dan 125 ile 6 mum öncesi) en dar %20'sinde VE AL mumunda hacim ≥ 1,3 × 20 g ort.  · 2h, 2a
C2 C1 + MACD teyidi: AL mumunda MACD (12, 26, 9) çizgisi sinyalin üstünde ve histogram önceki günden büyük · 2h, 2a
   Eski benzer sınama (Sınama 30, islemler_tsaday): bağımsız "Sıkışma (Bollinger Keltner içinde) kırılımı" kurulumu 10 g +0,038R / 60 g +0,295R,
   canlı kurulumlardan zayıf (formasyon +0,072/+0,403R); yeniden koşulmadı. C1-C2 farklı: canlı kırılım listesinde süzgeç.
Ölçüt ve üç şart Sınama 52 ile aynı (saglam_kapanis.py docstring). Toplam denenen aday sayısı raporda (52: 18, 53: 11 → 29).
Çıktı: sonuc_saglam_kapanis2_<evren>[_f..].json."""
import os, sys, json, concurrent.futures as cf, warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(HERE); sys.path.insert(0, ENG); sys.path.insert(0, HERE)
import saglam_kapanis as SK
EA, YD, RU = SK.EA, SK.YD, SK.RU

ADAY = {
    'B1 düşen kama yalnız yükseliş trendinde · 2h': ('2h', 'suzgec_tut', 'f_b1'),
    'B2a düşen kama süre ≥ 63 gün · 2h': ('2h', 'suzgec_tut', 'f_b2a'), 'B2b düşen kama süre < 63 gün · 2h': ('2h', 'suzgec_tut', 'f_b2b'),
    'B3a shooting star → AL yok · 2h': ('2h', 'suzgec_tut', 'f_b3a'), 'B3a shooting star → AL yok · 2a': ('2a', 'suzgec_tut', 'f_b3a'),
    'B3b shooting star → tepesi aşılınca AL · 2h': ('2h', 'suzgec_tut', 'f_b3b'), 'B3b shooting star → tepesi aşılınca AL · 2a': ('2a', 'suzgec_tut', 'f_b3b'),
    'C1 Bollinger daralması + hacimli kırılım · 2h': ('2h', 'suzgec_tut', 'f_c1'), 'C1 Bollinger daralması + hacimli kırılım · 2a': ('2a', 'suzgec_tut', 'f_c1'),
    'C2 C1 + MACD teyidi · 2h': ('2h', 'suzgec_tut', 'f_c2'), 'C2 C1 + MACD teyidi · 2a': ('2a', 'suzgec_tut', 'f_c2'),
}
B3B = {k for k, v in ADAY.items() if v[2] == 'f_b3b'}
BAY = sorted({p for _, _, p in ADAY.values()})


def _yildiz(a):
    """(t, df, [(i_satir, gun)]) -> shooting star bayrağı ve onay (sonraki 3 mumda kapanış > yıldız tepesi)."""
    t, d, rows = a; out = []; ix = d.index; O, H, L, C = (d[k].to_numpy(float) for k in ('Open', 'High', 'Low', 'Close'))
    c_ = d.Close.astype(float); m20 = c_.rolling(20).mean(); sd = c_.rolling(20).std(ddof=0); bw = (4 * sd / m20).to_numpy()
    mc = c_.ewm(span=12, adjust=False).mean() - c_.ewm(span=26, adjust=False).mean(); sg = mc.ewm(span=9, adjust=False).mean(); hs = (mc - sg).to_numpy(); mc = mc.to_numpy(); sg = sg.to_numpy()
    V = d.Volume.to_numpy(float); VM = d.Volume.rolling(20).mean().to_numpy()
    for k, gun in rows:
        o = dict(k_=k, yildiz=False, onay_gun=None, onay_c=np.nan, sikis=False, hac13=False, macd_ok=False)
        try:
            i = ix.get_loc(pd.Timestamp(gun))
            if i >= 130:
                ref = bw[i - 125:i - 5]; ref = ref[np.isfinite(ref)]
                if len(ref) >= 60: o['sikis'] = bool(np.nanmin(bw[i - 5:i]) <= np.quantile(ref, 0.2))
            o['hac13'] = bool(VM[i] > 0 and V[i] >= 1.3 * VM[i]); o['macd_ok'] = bool(mc[i] > sg[i] and hs[i] > hs[i - 1])
            r = H[i] - L[i]; gv = abs(C[i] - O[i]); up = H[i] - max(O[i], C[i]); lo = min(O[i], C[i]) - L[i]
            if r > 0 and up > 0 and up >= 2 * gv and lo <= 0.1 * r:
                o['yildiz'] = True
                for j in range(i + 1, min(i + 4, len(C))):
                    if C[j] > H[i]: o['onay_gun'] = ix[j]; o['onay_c'] = float(C[j]); break
        except Exception: pass
        out.append(o)
    return out


def _kama(a):
    """formasyon satırları için abd_liste.formasyon_kurulumu'nun seçtiği formasyonun adı, süresi ve bas mumundaki trend."""
    import trade_engine as TE, ts_formasyon as F, abd_liste as AL
    t, d, rows = a; out = []
    try: full = TE.ind(d)
    except Exception: return out
    ix = full.index; S = full.SMA200.to_numpy(float); C = full.Close.to_numpy(float)
    for rid, gun in rows:
        o = dict(rid=rid)
        try:
            i = ix.get_loc(pd.Timestamp(gun)); g = full.iloc[:i + 1].iloc[-430:]; n = len(g); A = F.diziler(g)
            for r in F.kama_ucgen(A):
                if r['ad'] not in AL.FORMASYON_KAYNAK or r['durum'] != 'kırılım' or r['yon'] <= 0 or r['gun'] < n - 3: continue
                b = i + 1 - n + int(r['bas']); o['f_ad'] = r['ad']; o['sure'] = int(r['gun']) - int(r['bas'])
                o['trend_bas'] = bool(b >= 20 and C[b] > S[b] and S[b] > S[b - 20]) if (S[b] == S[b] and S[b - 20] == S[b - 20]) else False
                break
        except Exception: pass
        out.append(o)
    return out


def hazirla(u, faz, H, D, *a):
    T, spy, vix, gunler, dur, tpi = a[:6]
    H = H.reset_index(drop=True).copy(); H['k_'] = np.arange(len(H))
    is_ = [(t, D[t], list(zip(g.k_, g.gun))) for t, g in H.groupby('t') if t in D]
    with cf.ProcessPoolExecutor() as ex: Y_ = pd.DataFrame([o for L_ in ex.map(_yildiz, is_, chunksize=4) for o in L_])
    H = H.merge(Y_, on='k_', how='left'); H['yildiz'] = H.yildiz.fillna(False).astype(bool)
    K = H[H.yildiz & H.onay_gun.notna()].copy()
    K['gun'] = pd.to_datetime(K.onay_gun); K['entry'] = K.onay_c; K['ref'] = K.onay_c
    if 'h2p' in K: K['h2p'] = K.t2 / K.entry - 1
    K = K[(K.t1 > K.entry) & (K.stop < K.entry)]; K['dur'] = K.gun.map(dur); K['tp'] = K.gun.map(tpi); K = K[K.dur.notna() & K.tp.notna()]
    H['kopya'] = False; K['kopya'] = True
    ev0 = dict(yildiz=int(H.yildiz.sum()), yildiz_pay=round(float(H.yildiz.mean()), 4), onayli=int(len(K)),
               sikis_pay=round(float(H.sikis.fillna(False).mean()), 4), c1_pay=round(float((H.sikis.fillna(False) & H.hac13.fillna(False)).mean()), 4))
    Hx = pd.concat([H, K], ignore_index=True).drop(columns=['k_', 'onay_gun', 'onay_c'])
    g, ev = SK._hz(u, faz, Hx, D, *a)
    G_ = g['H']; G_['kopya'] = G_.kopya.fillna(False).astype(bool); G_['yildiz'] = G_.yildiz.fillna(False).astype(bool)
    form = G_.kaynak.str.endswith('formasyon')
    is2 = [(t, D[t], list(zip(gg.rid, gg.gun))) for t, gg in G_[form & ~G_.kopya].groupby('t') if t in D]
    with cf.ProcessPoolExecutor() as ex: Fk = pd.DataFrame([o for L_ in ex.map(_kama, is2, chunksize=2) for o in L_])
    G_ = G_.merge(Fk, on='rid', how='left') if len(Fk) else G_.assign(f_ad=None, sure=np.nan, trend_bas=False)
    kama = G_.f_ad == 'Düşen kama'; tb = G_.trend_bas.fillna(False).astype(bool); ky = G_.kopya
    G_['f_b1'] = ~ky & (~kama | tb); G_['f_b2a'] = ~ky & (~kama | (G_.sure >= 63)); G_['f_b2b'] = ~ky & (~kama | (G_.sure < 63))
    G_['f_b3a'] = ~ky & ~G_.yildiz; G_['f_b3b'] = (~ky & ~G_.yildiz) | ky
    for c in ('sikis', 'hac13', 'macd_ok'): G_[c] = G_[c].fillna(False).astype(bool)
    G_['f_c1'] = ~ky & G_.sikis & G_.hac13; G_['f_c2'] = G_.f_c1 & G_.macd_ok
    for c in BAY: G_[c] = G_[c].fillna(False).astype(bool)
    sk = G_.sure[kama & ~ky].dropna()
    ev['el_kitabi'] = dict(ev0, kama=int((kama & ~ky).sum()), kama_sure=dict(medyan=float(sk.median()) if len(sk) else None,
                           p10=float(sk.quantile(.1)) if len(sk) else None, p90=float(sk.quantile(.9)) if len(sk) else None,
                           ge63=round(float((sk >= 63).mean()), 3) if len(sk) else None, ge126=round(float((sk >= 126).mean()), 3) if len(sk) else None),
                           kama_trend_bas=round(float(tb[kama & ~ky].mean()), 3) if (kama & ~ky).any() else None,
                           formasyon_tur={str(k): int(v) for k, v in G_.f_ad[form & ~ky].value_counts().items()})
    g['H_tum'] = G_; g['H'] = G_[~G_.kopya].reset_index(drop=True)
    print(u, 'faz', faz, 'el kitabı ölçüleri', json.dumps(ev['el_kitabi'], ensure_ascii=False), flush=True)
    return g, ev


_kos_sk = SK.kos
def kos(a):
    u, ad, rep = a
    if ad in B3B:
        for L_ in ('2h', '2a'):
            for m_ in (0.002, 0.004): SK._taban(u, L_, m_)      # taban önbelleği kopyasız H ile dolsun
        g = YD.U[u]; s = g['H']; g['H'] = g['H_tum']
        try: return _kos_sk(a)
        finally: g['H'] = s
    return _kos_sk(a)


def aday_tanim(): return ADAY


def yaz_json(out, yol):
    return SK._yaz(dict(out, aciklama=__doc__.split('\n')[0]), yol.replace('sonuc_esle_aday_', 'sonuc_saglam_kapanis2_').replace('sonuc_saglam_kapanis_', 'sonuc_saglam_kapanis2_'))


EA.aday_tanim = aday_tanim; YD.aday_tanim = aday_tanim; EA.hazirla = hazirla; YD.kos = kos; RU.yaz_json = yaz_json; EA.RU.yaz_json = yaz_json

if __name__ == '__main__':
    u = sys.argv[1] if len(sys.argv) > 1 else 'U0'
    fz = tuple(int(x) for x in sys.argv[2].split(',')) if len(sys.argv) > 2 else EA.FAZLAR
    EA.main(u, fz)
