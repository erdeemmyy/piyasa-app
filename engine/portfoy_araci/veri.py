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

def fiyatlar():
    try:
        import yfinance as yf
        d = yf.download(['IEF', 'SGOV', 'SPY', 'GC=F', 'TRY=X'], period='10d', auto_adjust=False, progress=False)['Close'].ffill().iloc[-1]
        g = float(d['GC=F']) * float(d['TRY=X']) / 31.1035
        return dict(IEF=round(float(d['IEF']), 2), SGOV=round(float(d['SGOV']), 2), SPY=round(float(d['SPY']), 2), gram_altin_tl=round(g, 2), usdtry=round(float(d['TRY=X']), 4))
    except Exception as e:
        print('  fon fiyatları alınamadı:', type(e).__name__); return None

def main(out):
    A = oku(os.path.join(out, 'summary.json'), {}) or {}; B = oku(os.path.join(out, 'bist', 'summary.json'), {}) or {}
    LA = [m for m in ((A.get('longterm') or {}).get('members') or [])]; LB = [m for m in ((B.get('longterm') or {}).get('members') or [])]
    S = sektorler([m['t'] for m in LA + LB])
    ad = lambda Sm, t: next((r.get('name') for r in (Sm.get('rows') or []) if r.get('t') == t and r.get('name')), '')
    liste = lambda L, Sm: [dict(t=m['t'], ad=(ad(Sm, m['t']) or '').split(' (')[0][:40], sek=S.get(m['t'], 'diger'), px=m.get('close'),
                                kademe=[z[0] for z in (m.get('zones') or [])][:3], stop=m.get('stop')) for m in L]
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
    json.dump(o, open(os.path.join(out, 'portfoy_araci.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    print(f"portföy aracı: ABD {len(LA)} · BIST {len(LB)} hisse · kural {o['kural'] and o['kural']['durum']} · fon {'var' if F else 'yok'}")

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '../docs/data')
