"""İleri sınama: 2 haftalık "20 gün + hedef ×2" adayı canlı kurala karşı (Algoritma sınama kolu, 20 Ara 2026).
erdem 20 Ara 01:51 UTC "Başlat". Ölçütler sonuç görülmeden yazıldı ve sabitlendi:
/mnt/project-files/algoritma-sinama/ileri-sinama-olcut-taslak.md ve GitHub issue (ön kayıt).

Ne yapar (her gece, paper.py içinden):
- Örneklem: 2026-12-19 ve sonrasında 2 haftalık listede ilk kez AL olan kayıtlar (takip.json: yeni_tetik, giris_t = son_t),
  her gün liste sırasında (kırılım hacmi) ilk 3. Sinyal listesi engine/ileri_sinama.json'da birikir (yalnız eklenir).
- Her sinyal iki çıkışla fiyatlardan (wl_daily.pkl) yeniden oynatılır; ikisinde de giriş ertesi gün açılış, aynı stop:
  canlı = 10 iş günü, hedef ×1; aday = 20 iş günü, hedefler ref'ten 2 kat uzak. Çıkış kuralı Motor ABD portfoy_mtm.yol ile aynı
  (1. hedefte yarı satış, stop yerinde; 2. hedefte kapanış EMA20 üstündeyse izleyen stop; süre sonunda kârdaysa bir kez stop girişe, n gün daha).
- Birincil ölçü: eşleşmiş kapanan işlemlerde ΔR = R(aday) − R(canlı), %0,2 gidiş-dönüş maliyetli; t değeri sinyal günü ortalamalarının
  Newey-West (Bartlett, gecikme 20) hatasıyla.
- İkincil: iki sanal portföy (100.000 $, işlem başına %1 risk, tek işlem en çok %25, maliyet her yön %0,1, nakit yetmezse atlanır),
  günlük değerleme; aday portföy uygulamada Sanal hesap'ın 4. kartı. Risk raporu hedef ve gerçekleşen ayrı.
- Karar (önceden yazıldı): 500 eşleşmiş kapanan işlem ya da 2027-12-18, en erken 2027-06-19; geçiş t ≥ 1,64 ve aday düşüşü canlıdan
  en çok 5 puan derin; güvenlik durdurması t ≤ −2 ya da aday düşüşü %25'ten derin. Erken kazanç durdurması yok.
Para hesapları Decimal, kuruş, ROUND_HALF_EVEN. R ve t ölçüdür (para değil), float."""
import json, math, os, tempfile
from decimal import Decimal, ROUND_FLOOR, ROUND_HALF_EVEN, InvalidOperation

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DOSYA = os.environ.get('ILERI_DOSYA') or os.path.join(HERE, 'ileri_sinama.json')
VERI = os.environ.get('ILERI_VERI') or os.path.join(HERE, 'wl_daily.pkl')
BASLA = '2026-12-19'
EN_ERKEN, EN_GEC, HEDEF_N = '2027-06-19', '2027-12-18', 500
T_GECIS, T_DUR, DUSUS_FARK, DUSUS_DUR = 1.64, -2.0, 5.0, 25.0
GUNLUK_N = 3
MALIYET_GD = 0.002                       # R ölçüsünde gidiş-dönüş (sınamalarla aynı)
SERMAYE0 = Decimal('100000.00')
RISK, MAKS_PAY, MALIYET = Decimal('0.01'), Decimal('0.25'), Decimal('0.001')
KURUS = Decimal('0.01')
KURAL = {'canli': dict(n=10, tk=1.0, ad='2 haftalık canlı (10 gün, hedef ×1), açılış girişli'),
         'aday': dict(n=20, tk=2.0, ad='2 haftalık · 20 gün, hedef ×2 (ileri sınama)')}
NW_GECIKME = 20
T2_KAPANIS = os.environ.get('ILERI_T2_ESKI') != '1'   # True: ileriye bakışsız (2. hedef günü kapanış EMA20 altındaysa kapanıştan sat)


def para(x):
    return x.quantize(KURUS, rounding=ROUND_HALF_EVEN)


def dec(x):
    try:
        if x is None or (isinstance(x, float) and not math.isfinite(x)):
            return None
        d = Decimal(repr(float(x)))
        return d if d.is_finite() else None
    except (InvalidOperation, ValueError, TypeError):
        return None


def yaz_atomik(yol, veri):
    d = os.path.dirname(os.path.abspath(yol))
    fd, tmp = tempfile.mkstemp(dir=d, suffix='.tmp')
    try:
        with os.fdopen(fd, 'w') as f:
            json.dump(veri, f, ensure_ascii=False, separators=(',', ':'))
        os.replace(tmp, yol)
    except Exception:
        try:
            os.remove(tmp)
        except OSError:
            pass
        raise


def oku():
    try:
        with open(DOSYA) as f:
            S = json.load(f)
        if not isinstance(S, dict) or not isinstance(S.get('sinyaller'), list):
            raise ValueError('biçim')
        return S
    except FileNotFoundError:
        return dict(baslangic=BASLA, sinyaller=[])
    except (ValueError, json.JSONDecodeError) as e:
        raise SystemExit(f'ileri_sinama.json okunamadı ({type(e).__name__}); dosyaya dokunulmadı')


# ---------- 1) sinyal toplama ----------
def _ekle(S, k, sira, gun, not_=None):
    ref, st, t1, t2 = (dec(k.get(a)) for a in ('giris', 'stop', 't1', 't2'))
    sid = f"{k['w']}|{k['t']}|{k.get('sinyal')}"
    if None in (ref, st, t1, t2) or not (st < ref < t1 <= t2):
        S.setdefault('atlanan', []).append(dict(id=sid, gun=gun, neden='giriş/stop/hedef geçersiz'))
        return False
    S['sinyaller'].append(dict(id=sid, t=k['t'], gun=gun, ref=str(ref), stop=str(st), t1=str(t1), t2=str(t2), sira=sira, tip=k.get('tip'),
                               **({'not': not_} if not_ else {})))
    return True


def geri_doldur(S, kay, paper_ids):
    """İlk çalışmada bir kez: başlangıçtan bu yana sanal 2 haftalık hesabın aldığı kayıtlar (aynı seçim: liste sırasında ilk 3,
    nakit yüzünden atlanan yoktu). Sonraki geceler son_t ilerlediği için bu sinyaller sinyal_topla ile yakalanamaz."""
    if S.get('geri_doldurma'):
        return 0
    T = {f"{k['w']}|{k['t']}|{k.get('sinyal')}": k for k in kay}
    var = {s['id'] for s in S['sinyaller']}
    n = 0
    for sid in paper_ids:
        k = T.get(sid)
        if k is None or sid in var or str(k.get('acildi', '')) < BASLA or not k.get('giris_t'):
            continue
        n += _ekle(S, k, None, k['giris_t'], 'geri dolduruldu (sanal 2 haftalık hesabın aldığı)')
    S['geri_doldurma'] = dict(eklenen=n)
    return n


def sinyal_topla(S, kay, TR, CUT):
    """Bugün ilk kez AL olan 2 haftalık kayıtlardan liste sırasında ilk GUNLUK_N'i ekler. Dönüş: eklenen sayısı."""
    if str(CUT) < BASLA:
        return 0
    var = {s['id'] for s in S['sinyaller']}
    sira = {s_['t']: i for i, s_ in enumerate(((TR or {}).get('haftalik') or {}).get('long', []))}
    aday = [k for k in kay if k.get('w') == 'haftalik' and k.get('side') == 'LONG' and not k.get('arsiv') and not k.get('odak')
            and k.get('yeni_tetik') and k.get('giris_t') and k.get('giris_t') == k.get('son_t') and str(k.get('acildi', '')) >= BASLA
            and k.get('R') is None and k.get('t') in sira and f"{k['w']}|{k['t']}|{k.get('sinyal')}" not in var]
    aday.sort(key=lambda k: sira[k['t']])
    eklenen = 0
    for k in aday:
        gun = k['giris_t']
        if sum(1 for s in S['sinyaller'] if s['gun'] == gun) >= GUNLUK_N:
            break
        eklenen += _ekle(S, k, sira[k['t']], gun)
    S['atlanan'] = (S.get('atlanan') or [])[-200:]
    return eklenen


# ---------- 2) fiyat yolu (Motor ABD portfoy_mtm.yol ile aynı kural, acilis=True) ----------
def gostergeler(df):
    c = df.Close
    df = df.copy()
    df['EMA20'] = c.ewm(span=20, adjust=False).mean()
    pc = c.shift()
    tr = np.maximum(df.High - df.Low, np.maximum((df.High - pc).abs(), (df.Low - pc).abs()))
    df['ATR'] = tr.ewm(alpha=1 / 14, adjust=False).mean()          # trade_engine.ind ile aynı
    return df


def yol(s, dd, n, tk):
    """Döner: dict(giris_t, e, h1_t, h1_f, cikis_t, x, an, acik) ya da None (giriş yok / veri yok)."""
    import pandas as pd
    g, st = float(s['ref']), float(s['stop'])
    t1 = g + tk * (float(s['t1']) - g); t2 = g + tk * (float(s['t2']) - g)
    i0 = dd.index.searchsorted(pd.Timestamp(s['gun']), side='right')
    O, H, L, C = dd.Open.values, dd.High.values, dd.Low.values, dd.Close.values
    E20, A, ix = dd.EMA20.values, dd.ATR.values, dd.index
    if i0 >= len(C):
        return None                                                 # giriş günü henüz gelmedi
    e = float(O[i0])
    if not math.isfinite(e) or not (e > st) or e >= t1:
        return dict(giris_yok=True)
    h1 = None; son = i0 + n; iz = False; uz = False; i = i0

    def f(x, j, an, acik=False):
        return dict(giris_t=str(ix[i0].date()), e=e, h1_t=h1[0] if h1 else None, h1_f=h1[1] if h1 else None,
                    cikis_t=str(ix[min(j, len(C) - 1)].date()), x=float(x), an=an, acik=acik)
    while i < min(son, len(C)):
        o, hh, l, c = O[i], H[i], L[i], C[i]
        if o <= st and i != i0:
            return f(o, i, 'acilis')
        if l <= st:
            return f(st, i, 'gun')
        if not iz and hh >= t2:
            if h1 is None:
                h1 = (str(ix[i].date()), t1)
            # Karar günün kapanışına bakıyor; kapanış gün içinde bilinmediği için satış T2'den değil
            # kapanıştan sayılır (eski hâli t2'den satıyordu = ileriye bakış; ChatGPT #28, 28 Ara 2026).
            if c > E20[i]:
                iz = True; st = max(st, t1); son = max(son, i + 1 + n)
            else:
                return f(c if T2_KAPANIS else t2, i, 'kapanis_t2' if T2_KAPANIS else 'gun')
        elif h1 is None and hh >= t1:
            h1 = (str(ix[i].date()), t1)
        if iz:
            st = max(st, c - 2 * A[i])
        i += 1
        if i == son and i < len(C):
            cb = C[i - 1]
            if iz:
                return f(cb, i - 1, 'kapanis')
            if cb > g and not uz:
                uz = True; st = max(st, g); son = i + n; continue
            return f(cb, i - 1, 'kapanis')
    return f(C[-1], len(C) - 1, 'kapanis', True)


def r_olcu(y, st):
    """R (başlangıç riskine göre, %0,2 gidiş-dönüş maliyetli): yarısı h1'den satıldıysa iki parça."""
    e, risk = y['e'], y['e'] - st
    if risk <= 0:
        return None
    if y['h1_f'] is not None:
        brut = 0.5 * (y['h1_f'] - e) + 0.5 * (y['x'] - e); cik = 0.5 * (y['h1_f'] + y['x'])
    else:
        brut = y['x'] - e; cik = y['x']
    return (brut - MALIYET_GD / 2 * (e + cik)) / risk


def nw_t(x, L=NW_GECIKME):
    x = np.asarray(x, float)
    n = len(x)
    if n < 3:
        return None
    e = x - x.mean(); v = e @ e / n
    for l in range(1, min(L, n - 1) + 1):
        v += 2 * (1 - l / (L + 1)) * (e[l:] @ e[:-l]) / n
    return float(x.mean() / math.sqrt(v / n)) if v > 0 else None


# ---------- 3) sanal portföy (Decimal) ----------
def portfoy(Y, D, gunler, ad):
    """Y: {sinyal id: (sinyal, yol)}. Günlük adım: açılış alımları (önceki kapanış değeriyle), yarı satışlar, çıkışlar, kapanış değerlemesi."""
    nakit = SERMAYE0; poz = {}; kapanan = []; egri = []; atlanan = 0; tepe = SERMAYE0; mdd = Decimal(0)
    acik_risk_max = Decimal(0); deger_onceki = SERMAYE0
    olay = {}
    for sid, (s, y) in Y.items():
        if y and not y.get('giris_yok'):
            olay.setdefault(y['giris_t'], []).append(('al', sid))
            if y['h1_t']:
                olay.setdefault(y['h1_t'], []).append(('h1', sid))
            if not y['acik']:
                olay.setdefault(y['cikis_t'], []).append(('cik', sid))
    for gun in gunler:
        for tur in ('al', 'h1', 'cik'):
            for t_, sid in [o for o in olay.get(gun, []) if o[0] == tur]:
                s, y = Y[sid]
                if tur == 'al':
                    e, st = dec(y['e']), dec(s['stop'])
                    adet = min((para(deger_onceki * RISK) / (e - st)).to_integral_value(rounding=ROUND_FLOOR),
                               (deger_onceki * MAKS_PAY / e).to_integral_value(rounding=ROUND_FLOOR))
                    tutar = para(adet * e); mal = para(tutar * MALIYET)
                    if adet < 1 or tutar + mal > nakit:
                        atlanan += 1; continue
                    nakit -= tutar + mal
                    poz[sid] = dict(t=s['t'], alim_t=gun, giris_t=gun, giris=str(e), stop=str(st), adet=int(adet), kalan=int(adet),
                                    gelir=Decimal(0), giris_mal=mal, son=str(e), durum='acik')
                elif sid in poz:
                    p = poz[sid]
                    q = p['adet'] // 2 if tur == 'h1' else p['kalan']
                    if q < 1 or q > p['kalan']:
                        continue
                    f_ = dec(y['h1_f'] if tur == 'h1' else y['x'])
                    tutar = para(q * f_); mal = para(tutar * MALIYET)
                    nakit += tutar - mal; p['kalan'] -= q; p['gelir'] += tutar - mal
                    if tur == 'h1':
                        p['durum'] = 'h1'
                    if tur == 'cik' or p['kalan'] == 0:
                        net = p['gelir'] - para(p['adet'] * Decimal(p['giris'])) - p['giris_mal']   # gelir satış komisyonları düşülmüş
                        kapanan.append(dict(t=p['t'], giris_t=p['giris_t'], cikis_t=gun, giris=p['giris'], cikis=str(f_), net=str(para(net)),
                                            R=round(r_olcu(y, float(s['stop'])), 2), durum={'acilis': 'stop (açılış boşluğu)', 'gun': 'stop/hedef', 'kapanis': 'süre'}[y['an']]))
                        del poz[sid]
        deger = nakit; risk_acik = Decimal(0)
        for sid, p in poz.items():
            d = D.get(p['t'])
            c = None
            if d is not None:
                ss = d.Close[d.index <= gun].dropna()
                c = dec(ss.iloc[-1]) if len(ss) else None
            c = c if c is not None else Decimal(p['son'])
            p['son'] = str(c); deger += para(p['kalan'] * c)
            risk_acik += max(Decimal(0), p['kalan'] * (Decimal(p['giris']) - Decimal(p['stop'])))
        deger = para(deger); deger_onceki = deger
        tepe = max(tepe, deger); mdd = min(mdd, (deger - tepe) / tepe)
        if deger > 0:
            acik_risk_max = max(acik_risk_max, risk_acik / deger)
        egri.append([gun, str(deger)])
    getiriler = [float(Decimal(egri[i][1]) / Decimal(egri[i - 1][1]) - 1) for i in range(1, len(egri))]
    oyn = float(np.std(getiriler, ddof=1) * math.sqrt(252) * 100) if len(getiriler) > 2 else None
    acik = [dict(t=p['t'], alim_t=p['alim_t'], adet=p['kalan'], giris=p['giris'], son=p['son'],
                 deger=str(para(p['kalan'] * Decimal(p['son']))), durum=p['durum']) for p in poz.values()]
    d_son = Decimal(egri[-1][1]) if egri else SERMAYE0
    kaz = [c for c in kapanan if Decimal(c['net']) > 0]
    Rs = [c['R'] for c in kapanan if c.get('R') is not None]
    return dict(ad=ad, deger=str(d_son), getiri_yuzde=str(para((d_son / SERMAYE0 - 1) * 100)), en_buyuk_dusus_yuzde=str(para(mdd * 100)),
                kapanan=len(kapanan), kazanan=len(kaz), ort_R=round(sum(Rs) / len(Rs), 3) if Rs else None, acik=acik,
                son_kapanan=kapanan[-20:][::-1], egri=egri[-400:], nakitten_atlanan=atlanan,
                risk=dict(hedef_islem_risk_yuzde=1.0, gerceklesen_oynaklik_yuzde=round(oyn, 2) if oyn is not None else None,
                          hedef_oynaklik_yuzde=None, acik_risk_tavan_yuzde=None, gerceklesen_acik_risk_max_yuzde=str(para(acik_risk_max * 100))))


# ---------- 4) ana akış ----------
def guncelle(kay, TR, CUT, spy=None, paper_ids=()):
    import pandas as pd
    S = oku()
    eklenen = geri_doldur(S, kay, paper_ids) + sinyal_topla(S, kay, TR, CUT)
    try:
        D = pd.read_pickle(VERI)
    except Exception as e:
        S['ozet'] = dict(tarih=CUT, durum='fiyat verisi yok', hata=type(e).__name__)
        yaz_atomik(DOSYA, S)
        return S
    Ys = {'canli': {}, 'aday': {}}
    veri_yok = 0
    cache = {}
    for s in S['sinyaller']:
        d = D.get(s['t'])
        if d is None or len(d) < 30:
            veri_yok += 1; continue
        if s['t'] not in cache:
            dd = d[d.index <= pd.Timestamp(CUT)]
            cache[s['t']] = gostergeler(dd)
        for k, kr in KURAL.items():
            try:
                Ys[k][s['id']] = (s, yol(s, cache[s['t']], kr['n'], kr['tk']))
            except Exception as e:     # tek sinyalin hatası diğerlerini durdurmasın
                print('ileri sınama: yol hesaplanamadı', s['id'], type(e).__name__, e)
    # eşleşmiş ölçü
    cift = []
    for sid, (s, yc) in Ys['canli'].items():
        ya = Ys['aday'].get(sid, (None, None))[1]
        if not yc or not ya or yc.get('giris_yok') or ya.get('giris_yok') or yc['acik'] or ya['acik']:
            continue
        rc, ra = r_olcu(yc, float(s['stop'])), r_olcu(ya, float(s['stop']))
        if rc is None or ra is None:
            continue
        cift.append(dict(id=sid, gun=s['gun'], Rc=rc, Ra=ra, dR=ra - rc, bosluk_c=yc['an'] == 'acilis' and yc['x'] < float(s['stop']),
                         bosluk_a=ya['an'] == 'acilis' and ya['x'] < float(s['stop'])))
    gunluk = {}
    for c in cift:
        gunluk.setdefault(c['gun'], []).append(c['dR'])
    seri = [float(np.mean(gunluk[g])) for g in sorted(gunluk)]
    t = nw_t(seri)
    # portföyler
    spyd = D.get('SPY')
    gunler = [str(x.date()) for x in spyd.index if str(x.date()) >= BASLA and str(x.date()) <= str(CUT)] if spyd is not None else []
    P = {k: portfoy(Ys[k], D, gunler, KURAL[k]['ad']) for k in KURAL}
    if spy is not None and S.get('spy0') is None:
        S['spy0'] = spy
    if S.get('spy0') and spy:
        sp = str(para((Decimal(str(spy)) / Decimal(str(S['spy0'])) - 1) * 100))
        for k in P:
            P[k]['spy_getiri_yuzde'] = sp
    dd_c, dd_a = float(P['canli']['en_buyuk_dusus_yuzde']), float(P['aday']['en_buyuk_dusus_yuzde'])
    n = len(cift)
    karar = 'sürüyor'
    if n >= 3 and ((t is not None and t <= T_DUR) or dd_a <= -DUSUS_DUR):
        karar = 'GÜVENLİK DURDURMASI: erdem\'e bildir'
    elif str(CUT) >= EN_ERKEN and (n >= HEDEF_N or str(CUT) >= EN_GEC):
        if t is not None and t >= T_GECIS and dd_a >= dd_c - DUSUS_FARK:
            karar = 'bitti: adaya geçiş önerilir (karar erdem\'in)'
        elif t is not None and t >= 0:
            karar = 'bitti: kanıt yetersiz, canlı kural kalır'
        else:
            karar = 'bitti: canlı kural kalır'
    kayip = [c['Ra'] for c in cift if c['Ra'] < 0]
    S['ozet'] = dict(tarih=CUT, karar=karar, sinyal=len(S['sinyaller']), bugun_eklenen=eklenen, veri_yok=veri_yok,
                     eslesmis_kapanan=n, ort_dR=round(float(np.mean([c['dR'] for c in cift])), 4) if cift else None,
                     ort_R_canli=round(float(np.mean([c['Rc'] for c in cift])), 4) if cift else None,
                     ort_R_aday=round(float(np.mean([c['Ra'] for c in cift])), 4) if cift else None,
                     t_nw=round(t, 2) if t is not None else None, sinyal_gunu=len(seri),
                     dusus_canli=dd_c, dusus_aday=dd_a,
                     giris_yok=dict(canli=sum(1 for _, y in Ys['canli'].values() if y and y.get('giris_yok')),
                                    aday=sum(1 for _, y in Ys['aday'].values() if y and y.get('giris_yok'))),
                     risk=dict(aday_kayip_R_ort=round(float(np.mean(kayip)), 3) if kayip else None,
                               aday_1R_ustu_kayip=sum(1 for x in kayip if x < -1.0),
                               bosluk_stop=dict(canli=sum(1 for c in cift if c['bosluk_c']), aday=sum(1 for c in cift if c['bosluk_a']))),
                     olcut=dict(baslangic=BASLA, en_erken=EN_ERKEN, en_gec=EN_GEC, hedef_n=HEDEF_N, t_gecis=T_GECIS, t_dur=T_DUR,
                                dusus_fark_puan=DUSUS_FARK, dusus_dur_yuzde=DUSUS_DUR),
                     portfoy=P)
    yaz_atomik(DOSYA, S)
    return S


def kart(S):
    """Uygulamanın Sanal hesap sekmesi için 4. kart (paper.ozet pencere biçimi)."""
    P = ((S or {}).get('ozet') or {}).get('portfoy') or {}
    return P.get('aday')
