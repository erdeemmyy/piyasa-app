import json
import sys
import tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'engine'))
from uzun_deney import build, events, score

now=1797754059
good=dict(title='Company raises guidance',ts=now)
bad=dict(title='Company cuts guidance',ts=now)
assert events([good,good,bad],now)==(50,2)
assert events([good],now-1)==(None,0)
assert events([good],now+31*86400)==(None,0)
assert 50<events([good],now+7*86400)[0]<events([good],now)[0]
fund=dict(fd=dict(roe=28,om=29,nm=24,pe=12,pfcf=14),
          Q=[dict(q='2026-09',yoy=42),dict(q='2026-06',yoy=22)])
prices=list(range(100,320))
r=score(fund,prices,[],90,now)
assert r['score'] is None and r['base_without_news']>65
assert score({},prices,[good],90,now)['base_without_news'] is None
assert score(fund,prices[:120],[good],90,now)['score'] is None
with tempfile.TemporaryDirectory() as d:
    p=Path(d)
    (p/'t').mkdir()
    (p/'summary.json').write_text(json.dumps(dict(built='2026-12-20T14:00Z',close_date='2026-12-18',regime=dict(qqq=115,s50=110,s200=100))))
    for i in range(23):
        data=dict(fund=fund,bars=[['2026-12-18',0,0,0,v] for v in prices],news=[good] if i<2 else [])
        (p/'t'/f'T{i}.json').write_text(json.dumps(data))
    build(p)
    result=json.loads((p/'uzun_deney.json').read_text())
    a=result['candidate_baskets']
    assert a['score']['cash']==.9 and a['base_without_news']['cash']==0
    assert len(a['base_without_news']['weights'])==20
print('OK')
