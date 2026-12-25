"""Sınama 52: "sağlam kapanış" süzgeçleri (erdem 25 Ara: "Bazı al dediklerinde tam kırılım göremiyorum hacimli", "iğne atmış"; Genel Müdür isteği).
Yalnız rapor; kural değişmez, yayın yok.

ÖN KAYIT (sonuç görülmeden yazıldı, 25 Ara):
Taban = canlıyla eşlenmiş kural (esle_aday.py / canli_esle.py ile aynı süzgeçler, 3 başlangıç günü, U0 = bizim havuz, U2 = o günkü S&P üyeleri).
AL mumu ölçüleri (havuz satırının sinyal günü, auto_adjust fiyat, trade_engine.ind):
  yer = (kapanış − düşük) / (yüksek − düşük); fitil = (yüksek − max(açılış, kapanış)) / (yüksek − düşük); hacim = hacim / 20 g ort. (AL günü);
  pay = (kapanış − kırılan seviye) / ATR. Kırılan seviye: Kırılım = önceki 20 mumun en yükseği; Tepe kırılımı = abd_liste.tepe_kirilimi'nin tepesi;
  formasyon = abd_liste.formasyon_kurulumu'nun çizgi seviyesi (kırılım mumunda). kgun = formasyonda kırılım mumundan AL'a gün.
Adaylar (bayrağı olmayan kurulum İZLEME sayılır = havuzdan çıkar; 2 aylıkta formasyon zaten yok):
  S1 kapanış mumun üst yarısında (yer ≥ 0,5)            · 2h, 2a
  S2 üst fitil mumun %40'ından az (fitil < 0,4)          · 2h, 2a
  S3 kapanış seviyenin ≥ 0,25 ATR üstünde                · 2h, 2a
  S4 kapanış seviyenin ≥ 0,5 ATR üstünde                 · 2h, 2a
  S5 hacim ≥ 1,5 × 20 g ort. (formasyon dahil)           · 2h, 2a
  S6 hacim ≥ 2,0 ×                                       · 2h, 2a
  S7 formasyonda da hacim ≥ 1,3 × (kırılımlar aynı)      · 2h
  S8 formasyon yalnız kırılım günü AL (kgun = 0)         · 2h
  Kendi adaylarım: K1 formasyon yalnız kapanış 20 g zirvesinin de üstündeyse (yatay direnç kırılmış) · 2h
                   K2 birleşik: yer ≥ 0,5 ve pay ≥ 0,25 ve hacim ≥ 1,3 (hepsi)                       · 2h, 2a
                   K3 formasyon kurulumları hiç yok (yalnız hacimli kırılım / tepe kırılımı)        · 2h
Ölçüt (değişmedi, yakin_donem.olc): ANA 2010-26 fark > 0, NW t ≥ 1,64, 10 plasebodan en çok 1'i adaydan iyi, düşüş tabandan en çok 5 puan kötü,
YAKIN 2017-26 fark > 0, ESKİ 1996-2009 fark ≥ −3 → 'geçti'; üç başlangıç gününün üçünde de.
erdem'in 25 Ara üç şartı (ANA 2010-26; ölçütle birlikte aranır, her biri geçti/kaldı):
  Ş1 maliyet 2 katı (%0,4): aday yıllık getirisi > 0 ve aynı maliyetteki tabandan yüksek.
  Ş2 45 işlem günlük ardışık (örtüşmeyen) dönemlerin ≥ %70'inde özsermaye artıda.
  Ş3 kopya değil: adayın aylık getirisinin öbür listenin tabanıyla korelasyonu < 0,7 (eşik benim önerim; erdem eşik vermedi).
Çıktı: sonuc_saglam_kapanis_<evren>[_f..].json (esle_aday çıktı düzeniyle)."""
import os, sys, json, concurrent.futures as cf, warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(HERE); sys.path.insert(0, ENG); sys.path.insert(0, HERE)
import esle_aday as EA
import yakin_donem as YD
import portfoy_mtm as PM
import rsi_uyum_sinama as RU

ADAY = {
    'S1 kapanış mumun üst yarısında · 2h': ('2h', 'suzgec_tut', 'f_yer'), 'S1 kapanış mumun üst yarısında · 2a': ('2a', 'suzgec_tut', 'f_yer'),
    'S2 üst fitil < %40 · 2h': ('2h', 'suzgec_tut', 'f_fitil'), 'S2 üst fitil < %40 · 2a': ('2a', 'suzgec_tut', 'f_fitil'),
    'S3 seviyenin ≥ 0,25 ATR üstünde · 2h': ('2h', 'suzgec_tut', 'f_pay25'), 'S3 seviyenin ≥ 0,25 ATR üstünde · 2a': ('2a', 'suzgec_tut', 'f_pay25'),
    'S4 seviyenin ≥ 0,5 ATR üstünde · 2h': ('2h', 'suzgec_tut', 'f_pay50'), 'S4 seviyenin ≥ 0,5 ATR üstünde · 2a': ('2a', 'suzgec_tut', 'f_pay50'),
    'S5 hacim ≥ 1,5× · 2h': ('2h', 'suzgec_tut', 'f_h15'), 'S5 hacim ≥ 1,5× · 2a': ('2a', 'suzgec_tut', 'f_h15'),
    'S6 hacim ≥ 2× · 2h': ('2h', 'suzgec_tut', 'f_h20'), 'S6 hacim ≥ 2× · 2a': ('2a', 'suzgec_tut', 'f_h20'),
    'S7 formasyonda da hacim ≥ 1,3× · 2h': ('2h', 'suzgec_tut', 'f_fh13'),
    'S8 formasyon yalnız kırılım günü · 2h': ('2h', 'suzgec_tut', 'f_kgun0'),
    'K1 formasyon + 20 g zirve de kırılmış · 2h [kendi]': ('2h', 'suzgec_tut', 'f_fz20'),
    'K2 birleşik (yer, 0,25 ATR, hacim 1,3) · 2h [kendi]': ('2h', 'suzgec_tut', 'f_birl'), 'K2 birleşik (yer, 0,25 ATR, hacim 1,3) · 2a [kendi]': ('2a', 'suzgec_tut', 'f_birl'),
    'K3 formasyon yok · 2h [kendi]': ('2h', 'suzgec_tut', 'f_form_yok'),
}
BAYRAK = sorted({p for _, _, p in ADAY.values()})
ANA = YD.PEN['ANA_2010_2026']
G = dict(maliyet=0.002, taban={})


def aday_tanim(): return ADAY


def _olcu(a):
    """(t, OHLCV df, [(rid, gun, kaynak)]) -> satır ölçüleri."""
    import trade_engine as TE, abd_liste as AL, re
    t, d, rows = a; out = []
    try: full = TE.ind(d)
    except Exception: return out
    ix = full.index
    for rid, gun, kay in rows:
        o = dict(rid=rid)
        try:
            i = ix.get_loc(pd.Timestamp(gun))
            H_, L_, O_, C_ = (float(full[k].iloc[i]) for k in ('High', 'Low', 'Open', 'Close')); A_ = float(full.ATR.iloc[i]); r = H_ - L_
            o['yer'] = (C_ - L_) / r if r > 0 else np.nan; o['fitil'] = (H_ - max(O_, C_)) / r if r > 0 else np.nan
            o['hkat'] = float(full.Volume.iloc[i]) / float(full.VMA.iloc[i]) if full.VMA.iloc[i] > 0 else np.nan
            hi20 = float(full.High.iloc[i - 20:i].max()); o['z20'] = (C_ - hi20) / A_ if A_ > 0 else np.nan
            sev = np.nan; kg = np.nan
            if kay.endswith('Kırılım'): sev = hi20
            elif kay.endswith('Tepe kırılımı'):
                tp = AL.tepe_kirilimi(full.iloc[:i + 1]); m = re.search(r'\(([\d,\.]+)\)', tp['why']) if tp else None
                sev = float(m.group(1).replace(',', '')) if m else np.nan
            elif kay.endswith('formasyon'):
                f = AL.formasyon_kurulumu(full.iloc[:i + 1])
                if f:
                    F = f[0]['formasyon']; sev = float(F['seviye']); kg = i - ix.get_loc(pd.Timestamp(F['gun']))
            o['pay'] = (C_ - sev) / A_ if (A_ > 0 and sev == sev) else np.nan; o['kgun'] = kg
        except Exception: pass
        out.append(o)
    return out


def ozellik(H, D):
    is_ = [(t, D[t], list(zip(g.rid, g.gun, g.kaynak))) for t, g in H.groupby('t') if t in D]
    with cf.ProcessPoolExecutor() as ex: R_ = [o for L_ in ex.map(_olcu, is_, chunksize=2) for o in L_]
    F = pd.DataFrame(R_); H = H.merge(F, on='rid', how='left')
    form = H.kaynak.str.endswith('formasyon')
    H['f_yer'] = H.yer >= 0.5; H['f_fitil'] = H.fitil < 0.4; H['f_pay25'] = H.pay >= 0.25; H['f_pay50'] = H.pay >= 0.5
    H['f_h15'] = H.hkat >= 1.5; H['f_h20'] = H.hkat >= 2.0; H['f_fh13'] = ~form | (H.hkat >= 1.3); H['f_kgun0'] = ~form | (H.kgun == 0)
    H['f_fz20'] = ~form | (H.z20 > 0); H['f_birl'] = (H.yer >= 0.5) & (H.pay >= 0.25) & (H.hkat >= 1.3); H['f_form_yok'] = ~form
    for c in BAYRAK: H[c] = H[c].fillna(False).astype(bool)
    return H, dict(olcu_yok=int(H.yer.isna().sum()), seviye_yok=int(H.pay.isna().sum()),
                   bayrak={c: round(float(H[c].mean()), 3) for c in BAYRAK},
                   formasyon={k: (round(float(v), 3) if v == v else None) for k, v in dict(
                       hacim_13_alti=(H.hkat[form] < 1.3).mean(), z20_alti=(H.z20[form] <= 0).mean(), fitil_05_ustu=(H.fitil[form] >= 0.5).mean(),
                       pay_025_alti=(H.pay[form] < 0.25).mean(), kgun_0=(H.kgun[form] == 0).mean()).items()})


_hz = EA.hazirla
def hazirla(u, faz, H, D, *a):
    g, ev = _hz(u, faz, H, D, *a)
    g['H'], ev['saglam'] = ozellik(g['H'], D)
    print(u, 'faz', faz, 'ölçüler', json.dumps(ev['saglam'], ensure_ascii=False), flush=True)
    return g, ev


def calis(g, L_, S, ok, rf):
    T_ = S.merge(g['OK'][g['OK'].sec == ok].drop(columns=['sec']), on='rid'); T_['sira'] = T_.groupby('gun').cumcount()
    try:
        cv, df_, atl = PM.portfoy(T_, rf, g['kapan'], G['maliyet'], True, YD.G0['irx'], YD.G0['gunler'])
        return dict(cv=cv, islem=[(p['t'], pd.Timestamp(p['giris_t'])) for p in df_], atl=int(atl))
    except Exception as ex:
        return dict(hata=f'{type(ex).__name__}: {ex}')


def _ana(cv):
    a, z = ANA; c = cv[(cv.index >= a) & (cv.index <= z)]; return c / c.iloc[0]


def _taban(u, L_, mal):
    k = (u, L_, mal)
    if k not in G['taban']:
        G['maliyet'] = mal; G['taban'][k] = _kos((u, 'taban', -1))[3][L_]; G['maliyet'] = 0.002
    return G['taban'][k]


def uc_sart(u, L_, r, ad):
    if 'cv' not in r: return dict(hata='özsermaye yok')
    o = {}
    try:
        if ad == 'taban': r2 = _taban(u, L_, 0.004)
        else: G['maliyet'] = 0.004; r2 = _kos((u, ad, -1))[3][L_]; G['maliyet'] = 0.002
        b2 = _taban(u, L_, 0.004); c2 = PM.ist(r2['cv'], *ANA)[0]; cb2 = PM.ist(b2['cv'], *ANA)[0]
        o['s1_maliyet2x'] = dict(cagr=c2, taban=cb2, gecti=bool(c2 > 0 and (c2 > cb2 if ad != 'taban' else True)))
    except Exception as ex: o['s1_maliyet2x'] = dict(hata=f'{type(ex).__name__}: {ex}')
    c = _ana(r['cv']); b = c.iloc[::45]; ret = b.pct_change().dropna(); pay = float((ret > 0).mean()) if len(ret) else None
    o['s2_45gun'] = dict(donem=int(len(ret)), artida=round(pay, 3) if pay is not None else None, gecti=bool(pay is not None and pay >= 0.70))
    try:
        ob = _taban(u, '2a' if L_ == '2h' else '2h', 0.002)
        m = pd.concat([PM.aylik(c), PM.aylik(_ana(ob['cv']))], axis=1, sort=True).dropna(); kr = float(m.iloc[:, 0].corr(m.iloc[:, 1]))
        o['s3_kopya'] = dict(korelasyon=round(kr, 3), esik=0.7, gecti=bool(kr < 0.7))
    except Exception as ex: o['s3_kopya'] = dict(hata=f'{type(ex).__name__}: {ex}')
    o['ucu_gecti'] = all(v.get('gecti') for k, v in o.items() if k.startswith('s'))
    return o


_kos = YD.kos
def kos(a):
    u, ad, rep, out = _kos(a)
    if rep < 0:
        for L_, r in out.items():
            try: r['uc_sart'] = uc_sart(u, L_, r, ad)
            except Exception as ex: r['uc_sart'] = dict(hata=f'{type(ex).__name__}: {ex}')
            if ad == 'taban': print(u, L_, 'taban üç şart', json.dumps(r['uc_sart'], ensure_ascii=False), flush=True)
    return u, ad, rep, out


def birlesik_karar(karar, uc):
    """Temel karar + erdem'in üç şartı. 'geçti' yalnız temel 'geçti' VE üç şartın üçü de açıkça True ise.
    Şartlardan biri False, None, eksik ya da hata ise 'geçmedi (üç şart)'. (Düzeltme 25 Ara, issue #28 yorum 8078886256:
    eski kod ucu_gecti False/None iken de temel 'geçti'yi aynen döndürüyordu.)"""
    if karar != 'geçti': return karar
    if not isinstance(uc, dict) or uc.get('hata'): return 'geçmedi (üç şart)'
    s = [v for k, v in uc.items() if k.startswith('s')]
    ok = len(s) == 3 and all(isinstance(v, dict) and v.get('gecti') is True for v in s) and uc.get('ucu_gecti') is True
    return 'geçti' if ok else 'geçmedi (üç şart)'


_olc = YD.olc
def olc(r, b, pl):
    o = _olc(r, b, pl)
    o['uc_sart'] = r.get('uc_sart'); o['uc_sart_taban'] = b.get('uc_sart')
    if 'karar' in o: o['karar_uc_sartla'] = birlesik_karar(o['karar'], o['uc_sart'])
    print('   üç şart', json.dumps(o['uc_sart'], ensure_ascii=False), flush=True)
    return o


_yaz = RU.yaz_json
def yaz_json(out, yol):
    if 'sonuc_esle_aday_' in yol:
        out = dict(out, aciklama=__doc__.split('\n')[0])
    return _yaz(out, yol.replace('sonuc_esle_aday_', 'sonuc_saglam_kapanis_'))


EA.aday_tanim = aday_tanim; YD.aday_tanim = aday_tanim; EA.hazirla = hazirla; YD.calis = calis; YD.kos = kos; YD.olc = olc; RU.yaz_json = yaz_json; EA.RU.yaz_json = yaz_json

if __name__ == '__main__':
    u = sys.argv[1] if len(sys.argv) > 1 else 'U0'
    fz = tuple(int(x) for x in sys.argv[2].split(',')) if len(sys.argv) > 2 else EA.FAZLAR
    EA.main(u, fz)
