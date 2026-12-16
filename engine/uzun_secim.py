"""Uzun vade listesi: hisse grupları, "ne yapıyor / neden seçildi" açıklaması ve haftalık düşüş notu (kol/uzun-vade, 16 Ara 2026).

İstek (erdem): uzun vade portföyüne (1) temeli sağlam, düşüşlerde az düşen ve sonra yükselebilecek, (2) çığır açabilecek çalışmalar yapan,
(3) değerinin altında ama temeli bozulmamış hisseler; her hisseye neden seçildiği ve ne yaptığı; haftalık tarama (açıklama / bilanço sonrası
gereksiz düşenler). Yapı bozulmayacak, yalnız seçim yeniden ele alınacak.

Sınama (Claude Science defteri, 16 Ara 2026; 512 ABD hissesi, 2011-06 – 2026-11 ay sonları, SEC'te o gün dosyalanmış veriyle; evren bugünün
izleme+tarama listesi → hayatta kalma yanlılığı, mutlak getiriler şişik). "Fark" = grup medyanı − evren medyanı, SPY'ye göre 12 ay fazla getiri.
  G1 SAĞLAM: fs2 ≥ 70 + kalite (gelir büyümesi ≥ %10, net marj ≥ %10, serbest nakit marjı ≥ %5, net nakit ya da borç/özkaynak < 1)
     + son 2 yılda düşüş yakalama oranı evrenin alt yarısında. 12 ay +14,1 puan (2011-18 +8,3 · 2019-26 +20,4), ayda ortalama 4,9 hisse.
     SPY'nin %15+ düştüğü 4 dönemde (2018, 2020, 2022, 2025) ortalama düşüş evrenden az: −21/−31/−14/−16 % (evren −23/−35/−24/−25).
     Toparlanmada evrenin gerisinde kaldı; "az düşer" kanıtlı, "sonra çok yükselir" kanıtlı değil.
  G3 DEĞERİNİN ALTINDA: Fiyat/Satış evrenin en ucuz %30'unda + temel sağlam (yıllık ve son çeyrek gelir büyümesi ≥ 0, brüt marj bir yılda
     3 puandan fazla düşmemiş, net kâr ya da serbest nakit artıda) + gelir büyümesi ≥ %10. 12 ay +11,2 puan (+6,6 · +16,3), ayların %70'inde
     artıda; 24 ay +14,7 (+15,8 · +13,2). Kendi 5 yıllık F/S ortalamasının altında olmak tek başına işe yaramadı (−1,5).
  G2 ÇIĞIR AÇICI: tema evreni (KEY portföyü araştırması + Claude portföyünün uzay/biyotek/robotik kovaları) + gelir büyümesi ≥ %30.
     12 ay +3,3 (+0,5 · +6,3) ama ayların yalnız %46'sında artıda: KANITLANMIŞ ÜSTÜNLÜK YOK, araştırma seçimi olarak etiketlenir.
  Bilanço sonrası sert düşüş (8-K 2.02 günü ve ertesi ≤ −%10, temel sağlam): 714 olay, sonraki 12 ay medyan −3,2 puan (geri dönmüyor);
     ucuz yarıdaysa 243 olay +3,0 (iki dönemde de artı). Bu yüzden düşüş tek başına alım nedeni değil; yalnız nota yazılır.
  Liste düzeyinde (ilk 25, eşit ağırlık): mevcut fs2 kuralı 12 ay +8,2 / 24 ay +11,8 puan; mevcut + 5 G1 yeri +7,3 / +10,7;
     tamamen 3 grup +7,6 / +9,2. 2020 çöküşünde mevcut −39,2 %, mevcut + 5 G1 −36,4 %.
Bu modül seçim kuralını değiştirmez; longterm.update hangi seçeneğin uygulanacağını SECENEK ile alır (kullanıcı kararı)."""
import json, os, re, numpy as np, pandas as pd

TEMA_FN = 'uzun_aciklama.json'        # Türkçe şirket açıklaması önbelleği {t: {'tr': ..., 'kaynak': ...}}
G1_YER = 5                            # mevcut + 5 sağlam seçeneğinde G1'e ayrılan yer

def _n(v):
    try: v = float(v)
    except Exception: return np.nan
    return v if np.isfinite(v) else np.nan

def tema_evreni():
    T = set()
    try:
        import key_pf; T |= set(key_pf.RESEARCH)
    except Exception: pass
    try:
        import claude_pf
        for k, ad, n, tur, ev in claude_pf.BUCKETS:
            if tur == 'inov': T |= set(ev.split())
    except Exception: pass
    return T

def dusus_yakalama(D, gun=504):
    """Son 2 yıl: SPY'nin düştüğü günlerde hisse getirisi toplamı / SPY getirisi toplamı (1'den küçük = endeksten az düşüyor). {t: oran}"""
    if 'SPY' not in D: return {}
    s = D['SPY']['Close'].pct_change().iloc[-gun:]; dn = s < 0; tot = s[dn].sum(); out = {}
    for t, d in D.items():
        if t == 'SPY': continue
        r = d['Close'].pct_change().reindex(s.index)
        if r.notna().sum() < 0.8 * len(s) or not tot: continue
        out[t] = float(r[dn].fillna(0).sum() / tot)
    return out

def ozellik(R, F, D):
    """Her ABD hissesi için grup koşulları ve sayılar. {t: dict}"""
    T = [t for t, r in R.items() if r.get('src') in ('izleme', 'tarama') and isinstance(r.get('fd'), dict)]
    dc = dusus_yakalama(D); tema = tema_evreni(); rows = {}
    for t in T:
        r = R[t]; d = r['fd']; f = F.get(t) or {}; Q = f.get('Q')
        rev = _n(f.get('rev_ttm')); fcfm = _n(f.get('fcf_ttm')) / rev * 100 if rev and rev > 0 else np.nan
        qyoy = gm = gm0 = np.nan
        if isinstance(Q, pd.DataFrame) and len(Q):
            qyoy = _n(Q.iloc[0].get('yoy')); gm = _n(Q.iloc[0].get('gm'))
            if len(Q) >= 5: gm0 = _n(Q.iloc[4].get('gm'))
        Y = f.get('Y') or []; yoy_y = _n(Y[0].get('yoy')) if Y else np.nan
        eq = _n(f.get('equity')); debt = _n(f.get('debt'))
        rows[t] = dict(fs2=_n(r.get('fs2')), yoy=_n(d.get('yoy')), yoy_y=yoy_y, qyoy=qyoy, nm=_n(d.get('nm')), fcfm=fcfm, gm=gm, gm0=gm0,
                       netcash=_n(d.get('netcash')), de=debt / eq if eq and eq > 0 and debt == debt else np.nan, ps=_n(d.get('ps')), dc=dc.get(t, np.nan),
                       tema=t in tema)
    X = pd.DataFrame(rows).T.apply(pd.to_numeric, errors='coerce') if rows else pd.DataFrame()
    if X.empty: return {}
    X['ps_pct'] = X.ps.rank(pct=True, ascending=False); X['dc_pct'] = X.dc.rank(pct=True)
    b = X.yoy
    X['kalite'] = (b >= 10) & (X.nm >= 10) & (X.fcfm >= 5) & ((X.netcash >= 0) | (X.de < 1))
    X['temel_saglam'] = (b >= 0) & (X.qyoy.fillna(b) >= 0) & ((X.gm - X.gm0).fillna(0) >= -3) & ((X.nm >= 0) | (X.fcfm >= 0))
    X['G1'] = (X.fs2 >= 70) & X.kalite & (X.dc_pct <= 0.5)
    X['G3'] = (X.ps_pct >= 0.7) & X.temel_saglam & (b >= 10)
    X['G2'] = X.tema.astype(bool) & (b >= 30)
    return {t: {k: (None if (isinstance(v, float) and not np.isfinite(v)) else (bool(v) if isinstance(v, (bool, np.bool_)) else (float(v) if isinstance(v, (int, float, np.floating)) else v)))
                for k, v in row.items()} for t, row in X.iterrows()}

GRUP_AD = dict(G1='Sağlam, düşüşte az düşen', G3='Değerinin altında, temeli sağlam', G2='Çığır açıcı (araştırma seçimi)', FS='Makul fiyatlı büyüme')
GRUP_KANIT = dict(
    G1='Geçmişte bu gruptaki hisseler 2018, 2020, 2022 ve 2025 düşüşlerinin dördünde de endeksten az düştü; sonraki toparlanmada geride kalabilir.',
    G3='Geçmişte (2011–2026) bu koşulları taşıyan hisseler sonraki 12 ayda evren medyanından ortalama 11 puan iyi gitti, ayların %70\'inde artıdaydı.',
    G2='Bu grup araştırma seçimidir: geçmiş sınamada evrene karşı tutarlı bir üstünlüğü yok, oynaklığı yüksek.',
    FS='Ucuz (EV/Satış) ve büyüyen hisse; temel skor v2 geçmişte getiriyi iki dönemde de sıraladı.')

def _p(v, k=0):
    if v is None or v != v: return '—'
    x = round(abs(v), k); return ('−' if v < 0 and x > 0 else '') + ('%' + f'{x:.{k}f}').replace('.', ',')

def neden(t, o, r):
    """Seçilme nedeni: grup + sayılar + kanıt cümlesi."""
    g = gruplar(o); s = []
    if o.get('yoy') is not None: s.append(f"gelir büyümesi {_p(o['yoy'])}")
    if o.get('nm') is not None: s.append(f"net marj {_p(o['nm'])}")
    if o.get('fcfm') is not None: s.append(f"serbest nakit marjı {_p(o['fcfm'])}")
    if o.get('netcash') is not None: s.append('net nakit' if o['netcash'] >= 0 else 'net borç')
    if o.get('ps_pct') is not None:
        s.append(f"Fiyat/Satış oranı evrenin en ucuz {_p(max(1, 100 - o['ps_pct'] * 100))} diliminde" if o['ps_pct'] >= 0.5 else 'Fiyat/Satış oranı evrenin pahalı yarısında')
    if o.get('dc') is not None: s.append(f"son 2 yılda piyasa düşerken endeksin {_p(o['dc'] * 100)}'i kadar düştü")
    if o.get('fs2') is not None: s.append(f"temel skor v2 {o['fs2']:.0f}")
    bas = ' · '.join(GRUP_AD[x] for x in g) or 'Makul fiyatlı büyüme'
    return f"{bas}: " + ', '.join(s) + '. ' + ' '.join(GRUP_KANIT[x] for x in (g or ['FS']))

def gruplar(o):
    return [x for x in ('G1', 'G3', 'G2') if o.get(x)]

def dusus_notu(t, D, F, gun=30):
    """Son ~6 haftada 2 günlük ≤ −%10 düşüş varsa not; son çeyrek dönemine yakınsa "bilanço sonrası" der. Alım nedeni değildir."""
    d = D.get(t)
    if d is None or len(d) < gun + 3: return None
    c = d['Close']; r2 = (c / c.shift(2) - 1).iloc[-gun:]
    if r2.min() > -0.10: return None
    gun_ = r2.idxmin(); f = F.get(t) or {}; Q = f.get('Q'); son = f.get('last')
    bil = False
    try:
        if son: bil = 20 <= (gun_ - pd.Timestamp(son)).days <= 75   # çeyrek sonundan 3-10 hafta sonra = sonuç açıklama dönemi
    except Exception: pass
    q = ''
    if isinstance(Q, pd.DataFrame) and len(Q) and _n(Q.iloc[0].get('yoy')) == _n(Q.iloc[0].get('yoy')):
        q = f" Son çeyrek gelir büyümesi {_p(_n(Q.iloc[0].get('yoy')))}."
    return (f"{gun_.strftime('%d.%m')} civarında 2 günde {_p(r2.min() * 100)} düştü" + (' (bilanço dönemi)' if bil else '') + '.' + q +
            ' Geçmişte bu tür düşüşler tek başına geri dönmedi; temel sağlam ve ucuzsa ortalama biraz artıda (+3 puan, 12 ay).')

# ---------- şirket açıklaması (Türkçe) ----------
def _cevir(metin):
    try:
        from news import _gtx
        return _gtx(metin)
    except Exception:
        return None

def aciklama(t, cache, profil):
    """Ne yapıyor: KEY araştırmasındaki Türkçe tanım; yoksa şirket profilinin ilk iki cümlesi Türkçeye çevrilir (önbellekli)."""
    try:
        import key_pf
        if t in key_pf.RESEARCH: return key_pf.RESEARCH[t][2]
    except Exception: pass
    c = cache.get(t)
    if c and c.get('tr'): return c['tr']
    p = (profil or {}).get(t) or {}; oz = p.get('oz')
    if not oz: return None
    iki = ' '.join(re.split(r'(?<=[.!?])\s+', oz.strip())[:2])[:500]
    tr = _cevir(iki)
    cache[t] = dict(tr=tr or None, en=iki)
    return tr or iki

def zenginlestir(M, R, F, D):
    """longterm üyelerine grup, ne yapıyor, neden ve düşüş notu ekler (her çalışmada güncellenir)."""
    O = ozellik(R, F, D)
    cache = json.load(open(TEMA_FN)) if os.path.exists(TEMA_FN) else {}
    profil = json.load(open('profil.json')) if os.path.exists('profil.json') else {}
    for t, m in M.items():
        o = O.get(t)
        if not o: continue
        m['grup'] = gruplar(o); m['neden'] = neden(t, o, R.get(t))
        a = aciklama(t, cache, profil)
        if a: m['aciklama'] = a
        m['dusus'] = dusus_notu(t, D, F)
    try: json.dump(cache, open(TEMA_FN, 'w'), ensure_ascii=False, indent=0)
    except Exception: pass
    return O
