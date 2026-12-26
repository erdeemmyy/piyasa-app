"""Portföy aracı verisi (kol/portfoy-araci): docs/data/portfoy_araci.json.
Uzun vade listeleri (ABD summary.json, BIST bist/summary.json) + sektör (Yahoo, önbellek sektor.json) + fon fiyatları (IEF, SGOV, SPY)
+ gram altın TL + ABD piyasa kuralı durumu (buyume_trend.json) + sınama özetleri (sonuc.json; sinama.py ile üretilir).
Kullanıcının parası burada yok: hesap telefonda yapılır. Çalıştır: cd engine && python portfoy_araci/veri.py ../docs/data"""
import json, os, sys, datetime as dt
BURA = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(BURA)
SEK_P = os.path.join(BURA, 'sektor.json')
SEK_TR = {'Technology': 'teknoloji', 'Communication Services': 'iletisim', 'Healthcare': 'saglik', 'Energy': 'enerji',
          'Financial Services': 'finans', 'Industrials': 'sanayi', 'Consumer Cyclical': 'tuketim', 'Consumer Defensive': 'tuketim',
          'Basic Materials': 'hammadde', 'Real Estate': 'gayrimenkul', 'Utilities': 'kamu'}
# geçmiş sınama karışımları (sinama.py): ABD hisse payı + piyasa kuralı; BIST hisse/altın (TL)
ABD_K = {20: 'hisse_20_kural', 40: 'hisse_40_kural', 60: 'hisse_60_kural', 80: 'hisse_80_kural', 100: 'hisse_100_kural'}
BIST_K = {40: 'b40_a60', 60: 'b60_a40', 80: 'b80_a20'}
# TL modları (modlar.py, erdem onayı 15 Ara 2026). Bugünkü faiz elle güncellenir (TCMB PPK / EVDS).
MODLAR = {'saglam': 'saglam', 'dengeli': 'dengeli', 'agresif': 'agresif_abd', 'doviz_altin': 'doviz_altin'}
FAIZ_BUGUN = dict(politika=36.0, mevduat_1ay=41.8, mevduat_ay='2026-11')
ALAN = ('yillik', 'en_buyuk_dusus', 'en_kotu_1y', 'zarar_olasiligi_3y', 'en_kotu_3y_yillik')

def oku(p, d=None):
    try: return json.load(open(p))
    except Exception: return d

def sektorler(T):
    S = oku(SEK_P, {}); eksik = [t for t in T if t not in S]
    if eksik:
        try:
            import yfinance as yf
            for t in eksik[:60]:
                try: S[t] = SEK_TR.get((yf.Ticker(t).info or {}).get('sector') or '', 'diger')
                except Exception: pass
            json.dump(S, open(SEK_P, 'w'), ensure_ascii=False, indent=0, sort_keys=True)
        except Exception as e: print('  sektör alınamadı:', type(e).__name__)
    return S

# Para kuralı (erdem 18 Ara 2026): fiyat ve kur hesabı Decimal ile, yuvarlama ROUND_HALF_EVEN (banker's rounding).
# Fiyatlar 2 hane (cent/kuruş), kur 4 hane. Geçersiz değer (yok, NaN, sıfır, negatif) yazılmaz: None döner, uygulama o kalemi atlar.
from decimal import Decimal, ROUND_HALF_EVEN, InvalidOperation
ONS_GRAM = Decimal('31.1034768')   # 1 troy ons = 31,1034768 gram

def dec(v):
    try:
        d = Decimal(str(v))
        return d if d.is_finite() and d > 0 else None
    except (InvalidOperation, TypeError, ValueError):
        return None

def yuv(d, hane):
    return None if d is None else float(d.quantize(Decimal(1).scaleb(-hane), rounding=ROUND_HALF_EVEN))

def fiyatlar():
    try:
        import yfinance as yf
        d = yf.download(['IEF', 'SGOV', 'SPY', 'GC=F', 'SI=F', 'TRY=X'], period='10d', auto_adjust=False, progress=False)['Close'].ffill().iloc[-1]
    except Exception as e:
        print('  fon fiyatları alınamadı:', type(e).__name__); return None
    kur, ons = dec(d.get('TRY=X')), dec(d.get('GC=F'))
    gram = ons * kur / ONS_GRAM if kur and ons else None
    gum = dec(d.get('SI=F')); gram_g = gum * kur / ONS_GRAM if kur and gum else None   # gümüş (erdem 18 Ara)
    o = dict(IEF=yuv(dec(d.get('IEF')), 2), SGOV=yuv(dec(d.get('SGOV')), 2), SPY=yuv(dec(d.get('SPY')), 2), gram_altin_tl=yuv(gram, 2), gram_gumus_tl=yuv(gram_g, 2), usdtry=yuv(kur, 4))
    eksik = [k for k, v in o.items() if v is None]
    if eksik: print('  fiyat yok ya da geçersiz:', ','.join(eksik))
    return o if any(v is not None for v in o.values()) else None

def main(out):
    A = oku(os.path.join(out, 'summary.json'), {}) or {}; B = oku(os.path.join(out, 'bist', 'summary.json'), {}) or {}
    LA = [m for m in ((A.get('longterm') or {}).get('members') or [])]; LB = [m for m in ((B.get('longterm') or {}).get('members') or [])]
    S = sektorler([m['t'] for m in LA + LB])
    ad = lambda Sm, t: next((r.get('name') for r in (Sm.get('rows') or []) if r.get('t') == t and r.get('name')), '')
    liste = lambda L, Sm: [dict(t=m['t'], ad=(ad(Sm, m['t']) or '').split(' (')[0][:40], sek=S.get(m['t'], 'diger'), px=m.get('close'),
                                kademe=[z[0] for z in (m.get('zones') or [])][:3], stop=m.get('stop'),
                                hedef=[x for x in (m.get('targets') or []) if isinstance(x, (int, float))][:2]) for m in L]   # uzun vade hedefleri (denetim #8, 20 Ara)
    eski = oku(os.path.join(out, 'portfoy_araci.json'), {}) or {}
    F = fiyatlar() or eski.get('fon')
    bt = oku(os.path.join(ENG, 'buyume_trend.json'), {}) or {}
    SN = oku(os.path.join(BURA, 'sonuc.json'), {}) or {}
    prof = dict(abd={k: {a: SN['karisim_1991'][v][a] for a in ALAN} for k, v in ABD_K.items()} if SN.get('karisim_1991') else None,
                bist={k: {a: SN['bist_2005'][v][a] for a in ALAN} for k, v in BIST_K.items()} if SN.get('bist_2005') else None,
                abd_donem=SN.get('donem'), bist_donem=(SN.get('bist_2005') or {}).get('donem'),
                kaldirac_2x=(SN.get('kaldirac_2x_1990') or {}).get('sp500_2x_gunluk'))
    o = dict(tarih=dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%MZ'), fon=F,
             kural=dict(durum=bt.get('durum'), tarih=bt.get('tarih'), cik=str(bt.get('durum') or '').upper().startswith('ÇIK')) if bt else None,
             liste=dict(abd=liste(LA, A), bist=liste(LB, B)), profil=prof)
    MD = oku(os.path.join(BURA, 'modlar.json'), {}) or {}
    if MD.get('modlar'):
        K = ('yillik', 'en_buyuk_dusus', 'en_kotu_1y', 'mevduati_gecti_1y', 'mevduati_gecti_3y', 'mevduati_gecti_5y')
        o['modlar'] = dict(donem=MD.get('donem'), faiz_bugun=FAIZ_BUGUN, mevduat={a: MD['mevduat'][a] for a in K},
                           mevduat_usd={a: MD['mevduat_usd'][a] for a in K} if MD.get('mevduat_usd') else None,
                           liste={k: dict(agirlik=MD['modlar'][v]['agirlik'], usd=MD['modlar'][v].get('usd'), **{a: MD['modlar'][v][a] for a in K}) for k, v in MODLAR.items()})
    # süre + beklenti seçimi için ızgara (izgara.py, 286 karışım; erdem onayı 18 Ara 2026)
    IZ = oku(os.path.join(BURA, 'izgara.json'), {}) or {}
    if IZ.get('ızgara'): o['izgara'] = dict(alanlar=IZ['alanlar'], donem=IZ.get('donem'), k=IZ['ızgara'], olas=IZ.get('olas'))
    json.dump(o, open(os.path.join(out, 'portfoy_araci.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    print(f"portföy aracı: ABD {len(LA)} · BIST {len(LB)} hisse · kural {o['kural'] and o['kural']['durum']} · fon {'var' if F else 'yok'}")

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '../docs/data')
