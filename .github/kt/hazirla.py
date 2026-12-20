import json, re, ast
s = json.load(open('/tmp/canli.json'))
s['longterm'].setdefault('agresif', {})['radar'] = json.load(open('.github/kt/radar_canli.json'))
src = open('engine/uzun_agr_ref.py').read(); ref = ast.literal_eval(src[src.index('{'):src.rindex('}') + 1])
for x in (s['longterm']['agresif'].get('liste') or []):
    r = ref.get(x['t'])
    if r and x.get('close'):
        x['ref_tarih'], x['ref_fiyat'] = r; p = x['p'] / 100; bek = p * x['up'] + (1 - p) * x['dn']; x['bek'] = round(bek, 2); x['bek_bugun'] = round(bek * r[1] / x['close'], 2)
json.dump(s, open('/tmp/yamali.json', 'w'), ensure_ascii=False)
print('radar', len(s['longterm']['agresif']['radar']['liste']), 'built', s.get('built'))
