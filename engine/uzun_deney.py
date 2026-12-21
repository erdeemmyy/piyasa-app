"""ABD uzun vade araştırması. python engine/uzun_deney.py docs/data
Yalnız anlık gözlem. Bilanço revizyonları nedeniyle geçmişe uygulanmaz.
"""
import json
import math
import re
import sys
import statistics as st
from datetime import datetime, timedelta
from pathlib import Path

WEIGHT = dict(quality=30, growth=20, trend=15, events=15, market=10, value=10)
POS = r'\b(raises? (?:its )?(?:guidance|outlook|forecast)|beats? (?:earnings|estimates|expectations)|wins? (?:a |new )?contract|upgrades?)\b'
NEG = r'\b(cuts? (?:its )?(?:guidance|outlook|forecast)|misses (?:earnings|estimates|expectations)|downgrades?|bankruptcy|restatement|accounting fraud)\b'

def valid(v):
    return type(v) in (float, int) and math.isfinite(v)

def scale(x, low, high):
    return max(0, min(100, 100*(x-low)/(high-low))) if valid(x) else None

def mean(*vals):
    return st.mean(vals) if all(valid(v) for v in vals) else None

def events(items, now):
    seen, hits = set(), []
    for item in sorted(items or [], key=lambda j:j['ts'] if valid(j.get('ts')) else 0, reverse=True):
        ts=item.get('ts')
        title=' '.join(re.findall(r'\w+', (item.get('title') or '').lower()))
        if not title or title in seen or not valid(ts) or not 0 <= now-ts <= 30*86400:
            continue
        seen.add(title)
        if re.search(r'\b(may|could|might|not|rumor|expected to)\b',title):
            continue
        sign=int(bool(re.search(POS,title)))-int(bool(re.search(NEG,title)))
        if sign:
            hits.append(sign*2**(-(now-ts)/(7*86400)))
    # Tanınmayan haberleri olumlu veya nötr sayma.
    return (round(50+50*math.tanh(sum(hits)/2),2) if hits else None,len(hits))

def score(f, closes, news, market, now):
    fd=f.get('fd') or {}
    qs=sorted(f.get('Q') or [],key=lambda r:r.get('q') or '',reverse=True)
    quality=mean(scale(fd.get('roe'),0,30),scale(fd.get('om'),0,30),
                 scale(fd.get('nm'),0,25))
    growth=None
    if len(qs)>=2:
        a,b=[v.get('yoy') for v in qs[:2]]
        if valid(a) and valid(b):
            growth=mean(scale(a,-10,40),scale(a-b,-15,15))
    pe,pc=fd.get('pe'),fd.get('pfcf')
    value=mean(scale(pe,50,10),scale(pc,50,10)) if all(valid(x) and x>0 for x in (pe,pc)) else None
    trend=None
    if len(closes)>=200 and all(valid(x) and x>0 for x in closes[-200:]):
        slow=st.mean(closes[-200:])
        trend=mean(scale(closes[-1]/slow-1,-.2,.2),
                   scale(st.mean(closes[-50:])/slow-1,-.12,.12),
                   scale(closes[-22]/closes[-127]-1,-.25,.25))
    tone,n=events(news,now)
    factors=dict(quality=quality,growth=growth,trend=trend,events=tone,market=market,value=value)
    missing=[k for k,v in factors.items() if not valid(v)]
    total=None if missing else round(sum(WEIGHT[k]*v for k,v in factors.items())/100,2)
    base=None if set(missing)-{'events'} else round(sum(
        WEIGHT[k]*v for k,v in factors.items() if k!='events')/85,2)
    group=None
    if base is not None:
        if growth>=75 and quality>=50:
            group='hızlı büyüme'
        elif quality>=70 and growth>=45:
            group='istikrarlı büyüme adayı'
        elif value>=60 and a>b and trend>=50:
            group='toparlanma adayı'
    return dict(base_without_news=base,score=total, factors=factors, missing=missing, events=n, group=group)

def build(root):
    summary=json.loads((root/'summary.json').read_text())
    built=datetime.fromisoformat(summary['built'].replace('Z','+00:00'))
    date=summary['close_date']
    regime=summary.get('regime') or {}
    q,fast,slow=[regime.get(k) for k in ('qqq','s50','s200')]
    market=None
    if all(valid(v) and v>0 for v in (q,fast,slow)):
        market=mean(scale(q/slow-1,-.15,.15),scale(fast/slow-1,-.1,.1))
    rows={}
    for path in sorted((root/'t').glob('*.json')):
        data=json.loads(path.read_text())
        bars=data.get('bars') or []
        if not bars or bars[-1][0]!=date:
            continue
        f=data.get('fund') or {}
        latest=max((x.get('q') or '' for x in f.get('Q') or []),default='')
        try:
            age=built.date()-datetime.strptime(latest,'%Y-%m').date()
        except ValueError:
            age=None
        if age is None or not timedelta(0)<=age<=timedelta(days=210):
            f={}
        rows[path.stem]=score(f,[b[4] for b in bars],data.get('news'),market,built.timestamp())
    # İki ayrı aylık sanal sepet. Eşit ağırlık, en fazla %5, eksik kısım nakit.
    def basket(field,paired=False):
        eligible=[t for t,r in rows.items() if (not paired or r["score"] is not None) and r[field] is not None and r[field]>=65]
        best=sorted(eligible,key=lambda t:(-rows[t][field],t))[:20]
        return dict(weights={t:0.05 for t in best},cash=round(1-.05*len(best),2))
    snapshots={k:basket(k) for k in ('base_without_news','score')}
    snapshots['same_news_universe_without_news']=basket('base_without_news', True)
    result=dict(candidate_baskets=snapshots,experimental=True,built=summary['built'],close=date,weights=WEIGHT,rows=rows)
    (root/'uzun_deney.json').write_text(json.dumps(result,ensure_ascii=False,allow_nan=False),encoding='utf8')
    print('Gözlem',len(rows),'tam skor',sum(r['score'] is not None for r in rows.values()))

if __name__=='__main__':
    build(Path(sys.argv[1]))
