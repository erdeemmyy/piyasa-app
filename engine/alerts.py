# Portföy arka plan alarmı: GitHub Actions her 15 dk çalıştırır.
# PORTFOLIO gizli değişkeni (secret) = {"topic": ntfy konusu, "pos": [...]}; SINCE = son başarılı çalışma (ISO).
# Depo herkese açık olduğundan günlüğe HİSSE ADI YAZILMAZ; yalnız sayılar.
import os, sys, io, json, contextlib, logging, datetime as dt
import requests

def main():
    raw = os.environ.get('PORTFOLIO', '').strip()
    if not raw:
        print('PORTFOLIO secret yok – atlandı'); return
    cfg = json.loads(raw); topic = cfg.get('topic'); pos = cfg.get('pos') or []
    if not topic or not pos:
        print('konu veya pozisyon yok'); return
    now = dt.datetime.now(dt.timezone.utc)
    try: since = dt.datetime.fromisoformat(os.environ.get('SINCE', '').replace('Z', '+00:00'))
    except Exception: since = now - dt.timedelta(minutes=20)
    since = max(since, now - dt.timedelta(minutes=90)) - dt.timedelta(minutes=5)   # en çok 90 dk geriye bak
    tick = sorted({p['t'] for p in pos})
    logging.getLogger('yfinance').setLevel(logging.CRITICAL)
    import yfinance as yf
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        df = yf.download(tick, period='5d', interval='5m', prepost=True, group_by='ticker', progress=False, auto_adjust=False, threads=True)
    sent = 0; checked = 0
    for p in pos:
        t = p['t']
        try:
            d = (df[t] if len(tick) > 1 else df).dropna(subset=['Close'])
        except Exception:
            continue
        if d.empty: continue
        idx = d.index.tz_convert('UTC') if d.index.tz is not None else d.index.tz_localize('UTC')
        d = d.set_axis(idx)
        before = d[d.index < since]; win = d[d.index >= since]
        if win.empty or before.empty: continue
        ref = float(before['Close'].iloc[-1]); hi = float(win['High'].max()); lo = float(win['Low'].min()); last = float(win['Close'].iloc[-1])
        checked += 1
        L = p.get('side') != 'SHORT'
        lv = []
        if p.get('stop') is not None: lv.append(('Stop', p['stop'], not L))
        if p.get('t1') is not None: lv.append(('Hedef 1', p['t1'], L))
        if p.get('t2') is not None: lv.append(('Hedef 2', p['t2'], L))
        for i, z in enumerate(p.get('zones') or []):
            if z is not None: lv.append((f'Alım noktası A{i+1}', z, not L))
        for lab, v, up in lv:
            hit = (ref < v <= hi) if up else (ref > v >= lo)      # pencere içinde seviyeye ilk kez gelindi
            if not hit: continue
            e = p.get('entry'); pl = ((last / e - 1) * 100 * (1 if L else -1)) if e else None
            msg = f"{t} {lab.lower()} {v:,.2f} seviyesine geldi · şimdi {last:,.2f}" + (f" · K/Z {pl:+.1f}%" if pl is not None else '')
            tags = ['rotating_light'] if lab == 'Stop' else ['dart'] if lab.startswith('Hedef') else ['shopping_cart']
            try:
                r = requests.post('https://ntfy.sh/', json={'topic': topic, 'title': f'{t} · {lab}', 'message': msg, 'tags': tags,
                                                            'priority': 5 if lab == 'Stop' else 4}, timeout=15)
                sent += r.ok
            except Exception:
                pass
    print(f'pozisyon {len(pos)} · kontrol {checked} · bildirim {sent}')

if __name__ == '__main__':
    main()
