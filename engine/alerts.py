# Portföy arka plan alarmı: GitHub Actions (alerts.yml) çalıştırır.
# PORTFOLIO gizli değişkeni (secret) = {"topic": ntfy konusu, "pos": [...], "al": [...], "ozet": true}
#   pos: {id,t,side,kind,entry,qty,stop,t1,t2,zones}   al: {id,t,p,yon:'ust'|'alt'} (pozisyondan bağımsız fiyat alarmı)
# SINCE = son başarılı çalışmanın başlangıcı (ISO). STATE = durum dosyası (Actions cache'te durur, depoya yazılmaz).
# Depo herkese açık olduğundan günlüğe ve durum dosyasına HİSSE ADI YAZILMAZ: yalnız sayılar ve özetler (hash).
import os, sys, io, json, time, hashlib, contextlib, logging, datetime as dt
import requests

LOOKBACK_MAX = dt.timedelta(hours=6)      # zamanlayıcı geciktiğinde en çok bu kadar geriye bak
REARM = 0.015                             # seviyeden %1,5 uzaklaşınca alarm yeniden kurulur
OZET_SAAT_UTC = 21                        # gün sonu özeti: hafta içi 21:00 UTC (TR 00:00) sonrası ilk çalışma
STATE = os.environ.get('STATE', '.alarm_state.json')


def h(topic, *parts):
    return hashlib.sha256('|'.join([topic, *map(str, parts)]).encode()).hexdigest()[:16]


def load_state():
    try:
        return json.load(open(STATE))
    except Exception:
        return {}


def save_state(st):
    with open(STATE, 'w') as f:
        json.dump(st, f)


def send(topic, title, msg, tags, prio, click=None):
    """ntfy'ye gönder; 3 deneme. Başarısızsa False (alarm kurulu kalır, sonraki çalışmada tekrar denenir)."""
    for i in range(3):
        try:
            body = {'topic': topic, 'title': title, 'message': msg, 'tags': tags, 'priority': prio}
            if click and os.environ.get('APP_URL'):
                body['click'] = os.environ['APP_URL'] + click      # bildirime dokununca uygulamada hisse / Bildirimler açılır
            r = requests.post('https://ntfy.sh/', json=body, timeout=15)
            if r.ok:
                return True
        except Exception:
            pass
        time.sleep(2 * (i + 1))
    return False


def fmt(v):
    """Türkçe sayı biçimi: 1.234,56"""
    x = f'{v:,.2f}' if abs(v) >= 5 else f'{v:,.4f}'
    return x.replace(',', '_').replace('.', ',').replace('_', '.')


def pct(v):
    return f"{'+' if v >= 0 else '−'}%{abs(v):.1f}".replace('.', ',')


def levels(p):
    L = p.get('side') != 'SHORT'
    lv = []
    if p.get('stop') is not None: lv.append(('stop', 'Stop', float(p['stop']), not L))
    if p.get('t1') is not None: lv.append(('t1', 'Hedef 1', float(p['t1']), L))
    if p.get('t2') is not None: lv.append(('t2', 'Hedef 2', float(p['t2']), L))
    for i, z in enumerate(p.get('zones') or []):
        if z is not None: lv.append((f'a{i}', f'Alım noktası A{i + 1}', float(z), not L))
    return lv


def frames(tick):
    logging.getLogger('yfinance').setLevel(logging.CRITICAL)
    import yfinance as yf
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        df = yf.download(tick, period='5d', interval='5m', prepost=True, group_by='ticker', progress=False,
                         auto_adjust=False, threads=True)
    out = {}
    for t in tick:
        try:
            d = (df[t] if len(tick) > 1 else df).dropna(subset=['Close'])
        except Exception:
            continue
        if d.empty: continue
        idx = d.index.tz_convert('UTC') if d.index.tz is not None else d.index.tz_localize('UTC')
        out[t] = d.set_axis(idx)
    return out


def check(v, up, before, win, armed, now_ts):
    """Durumlu seviye kontrolü. armed: None (durum yok) | False (bildirildi) | kurulma zamanı (epoch sn).
    Dönüş: (vuruldu mu, yeni durum)."""
    last = float(win['Close'].iloc[-1])
    if armed is None:                     # durum yok (ilk çalışma / önbellek silinmiş): yalnız pencere içi geçiş say
        ref = float(before['Close'].iloc[-1]) if not before.empty else last
        hit = (ref < v <= float(win['High'].max())) if up else (ref > v >= float(win['Low'].min()))
        if hit: return True, False
        return False, (now_ts if ((last < v) if up else (last > v)) else False)   # zaten geçilmişse kurma
    if armed is False:                    # daha önce bildirildi: seviyeden yeterince uzaklaşınca yeniden kur
        away = last < v * (1 - REARM) if up else last > v * (1 + REARM)
        return False, (now_ts if away else False)
    w = win[win.index >= dt.datetime.fromtimestamp(float(armed) - 300, dt.timezone.utc)]   # kurulmadan önceki mumlar sayılmaz
    if w.empty: return False, armed
    hit = float(w['High'].max()) >= v if up else float(w['Low'].min()) <= v
    return (True, False) if hit else (False, armed)


def main():
    raw = os.environ.get('PORTFOLIO', '').strip()
    if not raw:
        print('PORTFOLIO secret yok – atlandı'); return 0
    cfg = json.loads(raw); topic = cfg.get('topic'); pos = cfg.get('pos') or []; al = cfg.get('al') or []
    if not topic:
        print('konu yok'); return 0
    st0 = load_state(); kir = kirilim(topic, cfg, st0) + agresif(topic, cfg, st0); save_state(st0)   # gün sonu kırılım bildirimi (pozisyondan bağımsız)
    if not (pos or al):
        print(f'pozisyon/alarm yok · kırılım bildirimi {kir}'); return 0
    now = dt.datetime.now(dt.timezone.utc)
    try: since = dt.datetime.fromisoformat(os.environ.get('SINCE', '').replace('Z', '+00:00'))
    except Exception: since = now - dt.timedelta(minutes=30)
    since = max(since, now - LOOKBACK_MAX) - dt.timedelta(minutes=5)
    st = load_state(); arm = st.setdefault('arm', {})   # (kırılım durumu yukarıda kaydedildi)
    tick = sorted({p['t'] for p in pos} | {a['t'] for a in al})
    F = frames(tick)
    if tick and not F:
        print('fiyat verisi alınamadı'); return 1
    sent = fail = checked = 0
    jobs = []   # (key, t, label, level, up, title, tags, prio, extra)
    for p in pos:
        for k, lab, v, up in levels(p):
            tags = ['rotating_light'] if k == 'stop' else ['dart'] if k.startswith('t') else ['shopping_cart']
            jobs.append((h(topic, p.get('id'), k, v), p['t'], lab, v, up, 5 if k == 'stop' else 4, tags, p))
    for a in al:
        if a.get('p') is None: continue
        up = a.get('yon', 'ust') == 'ust'
        jobs.append((h(topic, 'al', a.get('id'), a['p']), a['t'], 'Fiyat alarmı', float(a['p']), up, 4, ['bell'], None))
    seen = set()
    for key, t, lab, v, up, prio, tags, p in jobs:
        seen.add(key)
        d = F.get(t)
        if d is None: continue
        win = d[d.index >= since]; before = d[d.index < since]
        if win.empty: continue
        checked += 1
        hit, new_arm = check(v, up, before, win, arm.get(key), now.timestamp())
        if hit:
            last = float(win['Close'].iloc[-1]); e = (p or {}).get('entry')
            pl = kz_yuzde(p.get('side'), e, last) if e else None
            ad = t.replace('.IS', '')
            yon = '' if p else (' (yukarı)' if up else ' (aşağı)')
            kz = f" · K/Z {pct(pl)}" if pl is not None else ''
            # metinler uygulamadaki durum satırıyla aynı (takip.py kuralı: 1. hedefte yarısı satılır, stop yerinde kalır)
            if p and lab == 'Stop': bas, msg = 'Sat · stop geldi', f"Stop {fmt(v)} görüldü: kalanın hepsini sat. Şimdi {fmt(last)}{kz}"
            elif p and lab == 'Hedef 1': bas, msg = 'Yarısını sat · kalanı tut', f"1. hedef ({fmt(v)}) geldi. Kalanı 2. hedefe" + (f" {fmt(float(p['t2']))}" if p.get('t2') is not None else '') + " kadar tut; stop yerinde" + (f": {fmt(float(p['stop']))}" if p.get('stop') is not None else '') + f".{kz}"
            elif p and lab == 'Hedef 2': bas, msg = 'Sat · 2. hedef geldi', f"{fmt(v)} görüldü: kalanı sat.{kz}"
            else: bas, msg = lab, f"{ad} {lab[0].lower() + lab[1:]}{yon} {fmt(v)} seviyesine geldi · şimdi {fmt(last)}{kz}"
            if send(topic, f'{ad} · {bas}', msg, tags, prio, f'#t={t}'): sent += 1
            else: fail += 1; new_arm = arm.get(key) or since.timestamp()   # gönderilemedi: kurulu kalsın, sonra tekrar
        arm[key] = new_arm
    for k in [k for k in arm if k not in seen]:      # silinen pozisyon/alarmların durumu
        del arm[k]
    # gün sonu özeti (hafta içi, günde bir)
    oz = ''
    if cfg.get('ozet', True) and pos and now.weekday() < 5 and now.hour >= OZET_SAAT_UTC:
        day = now.date().isoformat()
        if st.get('ozet') != h(topic, day):
            txt = summary(pos, F)
            if txt and send(topic, 'Portföy · gün sonu', txt, ['bar_chart'], 3):
                st['ozet'] = h(topic, day); oz = ' · özet gönderildi'
    save_state(st)
    print(f'pozisyon {len(pos)} · alarm {len(al)} · kontrol {checked} · bildirim {sent} · hata {fail}{oz} · kırılım {kir}')
    return 1 if fail else 0


WN = {'gunluk': 'Günlük trade', 'haftalik': 'Haftalık trade', 'aylik': 'Aylık trade'}


TEKRAR_GUN = 5   # aynı hisse + pencere + yön için bu kadar gün içinde ikinci kırılım bildirimi gitmez (gece ve gün içi aynı kurulum)


def _json(url):
    try:
        return requests.get(url, params={'t': int(time.time())}, timeout=30).json() or {}
    except Exception:
        return {}


def kirilim(topic, cfg, st):
    """Kırılım bildirimi: BEKLE -> AL olan kurulumlar. İki kaynak:
    - gün sonu: yayımlanmış summary.json -> takip.tetiklenen (Motor-ABD takip.py)
    - hedefte devam: takip.guncellenen (H2 aşıldı, stop yükseltildi, takip uzadı)
    Aynı kurulum için tek bildirim (TEKRAR_GUN), pencere başına tek mesaj; liste boşsa hiçbir şey gitmez. Dönüş: bildirilen kurulum sayısı."""
    if not cfg.get('kirilim', True):
        return 0
    K = []; D = []
    if os.environ.get('SUMMARY_URL'):
        TK = _json(os.environ['SUMMARY_URL']).get('takip') or {}
        D = [k for k in (TK.get('guncellenen') or []) if k.get('t') and k.get('stop') is not None]
        for k in (TK.get('tetiklenen') or []):
            K.append(dict(w=k.get('w'), t=k.get('t'), side=k.get('side'), giris=k.get('giris'), stop=k.get('stop'), t1=k.get('t1'), kay='gece'))
    K = [k for k in K if k['t'] and k['giris'] is not None and k['stop'] is not None and k['t1'] is not None]
    if not K and not D:
        return 0
    seen = st.setdefault('kir', {}); today = dt.date.today()
    for k in [k for k, v in seen.items() if (today - dt.date.fromisoformat(v)).days > TEKRAR_GUN]:
        del seen[k]
    key = lambda k: h(topic, 'kir', k['w'], k['t'], k['side'])
    yeni = []; ks = set()
    for k in K:
        if key(k) in seen or key(k) in ks: continue
        ks.add(key(k)); yeni.append(k)
    n = 0
    for w, ad in WN.items():                          # hedefte devam (yeni stop seviyesi başına bir kez)
        M = [k for k in D if k.get('w') == w and h(topic, 'dev', w, k['t'], k['stop']) not in seen]
        if not M: continue
        sat = lambda k: f"{str(k['t']).replace('.IS', '')} · H2 aşıldı, stop {fmt(k['stop'])}’e yükseldi" + (f" · takip {k['bitis'][8:10]}.{k['bitis'][5:7]}’e uzadı" if k.get('bitis') else '')
        title = f"{str(M[0]['t']).replace('.IS', '')} · {ad}: hedefte devam" if len(M) == 1 else f'{ad}: {len(M)} hedefte devam'
        if send(topic, title, '\n'.join(sat(k) for k in M[:8]), ['dart'], 3, f"#t={M[0]['t']}&w={w}" if len(M) == 1 else '#bildirim'):
            n += len(M)
            for k in M: seen[h(topic, 'dev', w, k['t'], k['stop'])] = today.isoformat()
    for w, ad in WN.items():
        L = [k for k in yeni if k['w'] == w]
        if not L: continue
        sat = lambda k: (f"{str(k['t']).replace('.IS', '')} {'SHORT' if k['side'] == 'SHORT' else 'AL'} · giriş {fmt(k['giris'])}"
                         f" · stop {fmt(k['stop'])} · H1 {fmt(k['t1'])}")
        gi = ' (gün içi)' if all(k['kay'] == 'gün içi' for k in L) else ''
        title = f"{str(L[0]['t']).replace('.IS', '')} · {ad}: kırılım{gi}" if len(L) == 1 else f'{ad}: {len(L)} kırılım{gi}'
        msg = '\n'.join(sat(k) for k in L[:8]) + (f'\n+{len(L) - 8} daha · uygulamada Takip' if len(L) > 8 else '')
        if send(topic, title, msg, ['chart_with_upwards_trend'], 4, f"#t={L[0]['t']}&w={w}" if len(L) == 1 else '#bildirim'):
            n += len(L)
            for k in L: seen[key(k)] = today.isoformat()
    return n


AG_TEKRAR_GUN = 30   # Agresif portföy: aynı hisse için bu kadar gün içinde ikinci alım uyarısı gitmez


def agresif(topic, cfg, st):
    """Portföy sekmesi uyarısı (Agresif + Tema, erdem 23 Ara): etiketi BEKLE'den alıma geçen hisse ve tezi bozulan hisse, hisse başına bir kez.
    Kaynak: yayımlanmış summary.json -> agresif_pf.uye[].et (engine/agresif_pf.py). Dönüş: bildirilen hisse sayısı."""
    if not cfg.get('kirilim', True) or not os.environ.get('SUMMARY_URL'):
        return 0
    A = _json(os.environ['SUMMARY_URL']).get('agresif_pf') or {}; U = A.get('uye') or []
    U = U + [dict(t=t, et=e) for t, e in (A.get('tema') or {}).items() if t not in {m.get('t') for m in U}]   # Portföy sekmesi: Agresif + Tema
    elde = {p.get('t') for p in cfg.get('pos') or [] if p.get('side') != 'SHORT' and p.get('kind') not in ('gunluk', 'haftalik', 'aylik')}   # uzun vadeli elindeki hisse TUT: alım uyarısı gitmez
    seen = st.setdefault('agr', {}); today = dt.date.today()
    for k in [k for k, v in seen.items() if (today - dt.date.fromisoformat(v)).days > AG_TEKRAR_GUN]:
        del seen[k]
    AD = {'AL': 'AL', 'KADEMELI': 'KADEMELİ AL'}; Y = []
    for m in U:
        t, E, B = m.get('t'), m.get('et') or {}, m.get('boz')
        if not t: continue
        if B:
            k, satir = h(topic, 'agb', t, B.get('gun')), f"{t} · TEZ BOZULDU · {B.get('tr')}"
        elif E.get('yeni') and E.get('e') in AD and E.get('px') and t not in elde:
            k, satir = h(topic, 'aga', t), f"{t} · {AD[E['e']]} · fiyat {fmt(E['px'])}" + (' · 1/3 şimdi, kalan iki parça birer ay arayla' if E['e'] == 'KADEMELI' else f" · 200 günlük ortalama {fmt(E['s200'])}")
        else: continue
        if k not in seen: Y.append((k, satir, t))
    if not Y: return 0
    title = f'{Y[0][2]} · Portföy uyarısı' if len(Y) == 1 else f'Portföy: {len(Y)} uyarı'
    msg = '\n'.join(x[1] for x in Y[:10]) + (f'\n+{len(Y) - 10} daha · Portföy sekmesi' if len(Y) > 10 else '')
    if not send(topic, title, msg, ['shopping_cart'], 4, f'#t={Y[0][2]}&w=uzun' if len(Y) == 1 else '#bildirim'):
        return 0
    for k, _, _ in Y: seen[k] = today.isoformat()
    return len(Y)


from decimal import Decimal, ROUND_HALF_UP
def _D(v):
    """Para hesabı Decimal ile (float yok). Girdi str(sayı) üzerinden çevrilir; geçersiz/≤0 → None."""
    try:
        d = Decimal(str(v))
        return d if d.is_finite() and d > 0 else None
    except Exception:
        return None
def kz_yuzde(side, giris, son):
    """Giriş tutarına göre yüzde K/Z (uygulamadaki kzYuz ile aynı): LONG (son−giriş)/giriş, SHORT ters. 2 hane, yarım sıfırdan uzağa."""
    e, l = _D(giris), _D(son)
    if e is None or l is None: return None
    r = (l - e) / e * 100 * (-1 if side == 'SHORT' else 1)
    return float(r.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))


def summary(pos, F):
    """Para birimine göre toplam K/Z ve günlük değişim; en iyi/kötü pozisyon."""
    tot = {}; rows = []; yok = 0
    for p in pos:
        d = F.get(p['t']); e = _D(p.get('entry'))
        if e is None: continue
        if d is None or d.empty: yok += 1; continue
        last = _D(float(d['Close'].iloc[-1])); sg = -1 if p.get('side') == 'SHORT' else 1
        if last is None: yok += 1; continue
        days = sorted({i.date() for i in d.index})
        prev = d[d.index.date < days[-1]] if len(days) > 1 else d.iloc[:0]
        pc = _D(float(prev['Close'].iloc[-1])) if not prev.empty else None
        rows.append((kz_yuzde(p.get('side'), e, last), p['t'].replace('.IS', '')))
        q = _D(p.get('qty'))
        if q:
            cu = '₺' if p['t'].endswith('.IS') else '$'
            T = tot.setdefault(cu, [Decimal(0), Decimal(0), Decimal(0)])
            T[0] += e * q; T[1] += (last - e) * q * sg
            if pc: T[2] += (last - pc) * q * sg
    if not rows: return ''
    rows.sort()
    tam = lambda v: f"{int(v.quantize(Decimal('1'), rounding=ROUND_HALF_UP)):+,}".replace(',', '.')
    parts = [f"{cu} K/Z {tam(v[1])} ({pct(float((v[1] / v[0] * 100).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)))}) · bugün {tam(v[2])}" for cu, v in tot.items() if v[0]]
    parts.append(f"En iyi {rows[-1][1]} {pct(rows[-1][0])} · en kötü {rows[0][1]} {pct(rows[0][0])}")
    if yok: parts.append(f"{yok} pozisyonun fiyatı alınamadı, toplama girmedi")
    return '\n'.join(parts)


if __name__ == '__main__':
    sys.exit(main())
