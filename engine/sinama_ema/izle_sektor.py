"""Sektör süzgeci ileri izlemesi (erdem 28 Aralık 2026: "Alınsın"). YALNIZ ÖLÇÜM: AL-SAT kuralına, takip.json'a ve ekrana dokunmaz.

Soru: canlı AL'larda, sektör ETF'i sinyal günü kapanışında kendi 50 günlük EMA'sının ÜSTÜNDE olan hisseler, ALTINDA olanlardan daha mı iyi gidiyor?
Ölçütler sonuç görülmeden yazıldı (28 Aralık 2026) ve değiştirilmez:
- Örneklem: sinyal günü 2026-12-28 ve sonrası olan canlı ABD hisse AL'ları (takip.json, LONG, iki liste; aynı gün aynı hisse bir kez). ETF ve sektörü bilinmeyen hisse yok.
- Sektör: SEC SIC kodu → 9 SPDR sektör ETF'i (sinama_abd/sektor_sinama.sic_etf, sınamadaki eşleme). Bayrak ilk görüldüğünde kaydedilir, sonra değişmez.
- Birincil ölçü: ertesi açılıştan 10 işlem günü getirisi, aynı gün (güçlü sektör ortalaması − zayıf sektör ortalaması), gün ağırlığı n1·n2/(n1+n2), t Newey-West (gecikme 10 gün).
- İkincil (karar vermez): aynı fark 60 işlem gününde; kapanan kayıtların R ortalaması, liste liste.
- Karar: en erken 2027-06-28 ve en az 60 karşılaştırılabilir gün; en geç 2027-12-28. fark > 0 ve t ≥ 1,64 → erdem'e "kural olarak sınansın mı" diye sorulur;
  fark ≤ 0 → izleme biter; arada → en geç tarihe kadar sürer, o gün "kanıt yok" yazılır. Hiçbir sonuç kuralı kendiliğinden değiştirmez.
Kullanım (engine/sinama_ema içinden): python izle_sektor.py <takip.json yolu> [defter.json]"""
import gzip, json, math, os, sys, tempfile, time, urllib.request
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); ABD = os.path.join(os.path.dirname(HERE), 'sinama_abd')
BASLA, EN_ERKEN, EN_GEC, EN_AZ_GUN, T_ESIK = os.environ.get('IZLE_BASLA', '2026-12-28'), '2027-06-28', '2027-12-28', 60, 1.64
ETFLER = ('XLB', 'XLE', 'XLF', 'XLI', 'XLK', 'XLP', 'XLU', 'XLV', 'XLY')


def nw(f, w, L=10):
    """Ağırlıklı ortalama ve Newey-West t; f, w gün sırasında."""
    f, w = np.asarray(f, float), np.asarray(w, float); n = len(f)
    if n < 3: return (float((f * w).sum() / w.sum()) if n else None), None
    m = (f * w).sum() / w.sum(); u = (f - m) * w; v = u @ u + sum(2 * (1 - k / (L + 1)) * (u[k:] @ u[:-k]) for k in range(1, min(L, n - 1) + 1)); return float(m), (float(m * w.sum() / math.sqrt(v)) if v > 0 else None)


def gunluk_fark(X, h):
    """X: gun, ust, r{h}. Yalnız iki tarafta da hisse olan günler."""
    y = X.dropna(subset=[f'r{h}']); L = []
    for g, q in y.groupby('gun'):
        a, b = q[q.ust][f'r{h}'], q[~q.ust][f'r{h}']
        if len(a) and len(b): L.append((a.mean() - b.mean(), len(a) * len(b) / (len(a) + len(b))))
    m, t = nw(*zip(*L)) if L else (None, None); return dict(gun=len(L), hisse=len(y), fark_yuzde=None if m is None else round(100 * m, 2), t=None if t is None else round(t, 2))


def karar(bugun, d10):
    if bugun < EN_ERKEN or (d10['gun'] < EN_AZ_GUN and bugun < EN_GEC): return 'sürüyor'
    if d10['fark_yuzde'] is not None and d10['fark_yuzde'] <= 0: return 'bitti: süzgeç işe yaramıyor, izleme kapanır'
    if d10['gun'] >= EN_AZ_GUN and d10['t'] is not None and d10['t'] >= T_ESIK: return "bitti: işe yarıyor görünüyor, kural olarak sınansın mı erdem'e sorulur"
    return 'bitti: kanıt yok' if bugun >= EN_GEC else 'sürüyor'


def sic_bul(T, S):
    """Bilinmeyenlerin SIC kodu SEC'ten; bulunamayan None (bir sonraki koşuda yeniden denenir)."""
    with open(os.path.join(os.path.dirname(HERE), 'cik_all.json')) as f: cik = {v['ticker']: v['cik_str'] for v in json.load(f).values()}
    for t in T:
        c = cik.get(t) or cik.get(t.replace('.', '-'))
        if not c: continue
        try:
            r = urllib.request.urlopen(urllib.request.Request(f'https://data.sec.gov/submissions/CIK{int(c):010d}.json', headers={'User-Agent': 'Mozilla/5.0 (research-bot)', 'Accept-Encoding': 'gzip'}), timeout=20).read()
            s = json.loads(gzip.decompress(r) if r[:2] == b'\x1f\x8b' else r).get('sic')
            if s: S[t] = int(s)
        except Exception as e: print('SIC alınamadı', t, type(e).__name__)
        time.sleep(.15)
    return S


def fiyat(T):
    import yfinance as yf
    bas = (pd.Timestamp(BASLA) - pd.Timedelta(days=500)).strftime('%Y-%m-%d'); D = {}
    for i in range(0, len(T), 80):
        x = yf.download([t.replace('.', '-') for t in T[i:i + 80]], start=bas, auto_adjust=True, group_by='ticker', progress=False, threads=4)
        for t in T[i:i + 80]:
            try: d = x[t.replace('.', '-')][['Open', 'Close']].dropna()
            except KeyError: continue
            if len(d): D[t] = d
    bugun = pd.Timestamp.now(tz='America/New_York'); son = bugun.normalize().tz_localize(None) if bugun.hour < 17 else None   # kapanmamış mumu alma
    return {t: d[d.index < son] if son is not None else d for t, d in D.items()}


def main(takip, defter):
    sys.path.insert(0, ABD); from sektor_sinama import sic_etf
    with open(takip) as f: K = json.load(f)['kayit']
    try:
        with open(defter) as f: S = json.load(f)
    except FileNotFoundError: S = dict(baslangic=BASLA, sinyal={})
    V = S['sinyal']   # 'HISSE|GÜN' -> {t, gun, etf, ust, R: {liste: R}}
    aday = [k for k in K if k.get('side') == 'LONG' and k.get('grp') in ('risk', 'long') and str(k.get('sinyal', '')) >= BASLA]
    SIC = pd.read_csv(os.path.join(ABD, 'sektor_sic.csv.gz')).set_index('t').sic.to_dict(); SIC.update(S.get('sic', {})); eksik = sorted({k['t'] for k in aday} - SIC.keys()); once = set(SIC); SIC = sic_bul(eksik, SIC); S['sic'] = {**S.get('sic', {}), **{t: SIC[t] for t in SIC.keys() - once}}
    P = fiyat(sorted({k['t'] for k in aday} | {v['t'] for v in V.values()} | set(ETFLER) | {'SPY'})); yok = [e for e in ETFLER if e not in P]
    if yok: raise SystemExit(f'sektör ETF fiyatı alınamadı: {yok}; defter değişmedi')
    alt = {e: P[e].Close < P[e].Close.ewm(span=50, adjust=False).mean() for e in ETFLER}; bilinmeyen = set()
    for k in aday:
        e = sic_etf(SIC.get(k['t'])); i = f"{k['t']}|{k['sinyal']}"
        if not e: bilinmeyen.add(k['t']); continue
        g = pd.Timestamp(k['sinyal'])
        if i not in V:
            if g not in alt[e].index: continue   # o günün ETF kapanışı henüz yok; sonraki koşuda
            V[i] = dict(t=k['t'], gun=k['sinyal'], etf=e, ust=not bool(alt[e][g]), R={})
        if k.get('R') is not None: V[i]['R'][k['w']] = k['R']
    L = []
    for v in V.values():
        d = P.get(v['t']); r = dict(gun=v['gun'], ust=v['ust'])
        if d is not None:
            i = d.index.searchsorted(pd.Timestamp(v['gun']), side='right')
            for h in (10, 60): r[f'r{h}'] = float(d.Close.iloc[i + h - 1] / d.Open.iloc[i] - 1) if i + h - 1 < len(d) else np.nan
        L.append(r)
    X = pd.DataFrame(L, columns=['gun', 'ust', 'r10', 'r60']).astype({'ust': bool}); bugun = str(P['SPY'].index[-1].date()); d10, d60 = gunluk_fark(X, 10), gunluk_fark(X, 60)
    R = {w: {('güçlü' if u else 'zayıf'): (lambda z: dict(n=len(z), ort_R=round(float(np.mean(z)), 3) if z else None))([v['R'][w] for v in V.values() if w in v['R'] and v['ust'] == u]) for u in (True, False)} for w in ('haftalik', 'aylik')}
    S['ozet'] = dict(tarih=bugun, karar=karar(bugun, d10), sinyal=len(V), guclu_sektor=int(X.ust.sum()), zayif_sektor=int((~X.ust).sum()), sektoru_bilinmeyen=sorted(bilinmeyen), fark_10gun=d10, fark_60gun=d60, kapanan_R=R,
                     zayif_sektor_simdi=[e for e in ETFLER if bool(alt[e].iloc[-1])])
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(os.path.abspath(defter)), suffix='.tmp')
    with os.fdopen(fd, 'w') as f: json.dump(S, f, ensure_ascii=False, indent=1)
    os.replace(tmp, defter); print(json.dumps(S['ozet'], ensure_ascii=False, indent=1))


if __name__ == '__main__': main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'izle_sektor.json'))
