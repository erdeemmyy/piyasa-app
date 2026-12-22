#!/usr/bin/env python3
"""Günlük güvenlik taraması (yalnız okur). origin/main üzerinde çalışır.
Kullanım: python3 -I guvenlik/tara.py <repo_kökü>
Çıktı: guvenlik/son.json (bulgular), ekrana yeni/kapanan bulgular.
Sır değerlerini ASLA yazmaz, yalnız dosya:satır yazar."""
import json, os, re, subprocess, sys, hashlib
R = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')
REF = 'origin/main'
def git(*a): return subprocess.run(['git', '-C', R, *a], capture_output=True, text=True).stdout
def dosya(p): return git('show', f'{REF}:{p}')
F = []
def bul(kod, onem, yer, ozet): F.append(dict(id=kod + ':' + yer, kod=kod, onem=onem, yer=yer, ozet=ozet))

# 1) Sır kalıpları (main'deki tüm izlenen dosyalar)
SIR = re.compile(r'(ghp_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,}|gh[ousr]_[A-Za-z0-9]{30,}|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{35}|-----BEGIN [A-Z ]*PRIVATE KEY|sk-ant-[A-Za-z0-9-]{20,}|xox[bp]-[0-9A-Za-z-]{20,}|"ownerSK"\s*:|"kodlarim"\s*:)')
for l in git('grep', '-nIE', SIR.pattern, REF, '--', '.', ':!*.pkl').splitlines():
    p = l.split(':')
    bul('SIR', 'ACİL', f'{p[1]}:{p[2]}', 'Sızmış anahtar/sır kalıbı')
# 2) Kişisel veri: yayınlanan docs/ altında açık e-posta / telefon
for l in git('grep', '-nIoE', r'[A-Za-z0-9._%+-]+@(gmail|hotmail|outlook|yahoo|icloud|yandex)\.[a-z.]+', REF, '--', 'docs').splitlines():
    p = l.split(':'); e = p[-1]
    if e.split('@')[0] in ('ad', 'ornek', 'example', 'isim', 'kullanici'): continue
    bul('KISISEL', 'ACİL', f'{p[1]}:{p[2]}', 'Yayınlanan dosyada açık e-posta')
oj = dosya('docs/owner.json')
try:
    o = json.loads(oj or '{}')
    for k in ('sk', 'ownerSK', 'kodlarim', 'emails', 'uyeler'):
        if k in o and (k != 'uyeler' or '@' in json.dumps(o[k])): bul('OWNER_ALAN', 'ACİL', f'docs/owner.json:{k}', 'owner.json içinde gizli kalması gereken alan')
    if not o.get('davet'): bul('DAVET_KAPALI', 'BİLGİ', 'docs/owner.json', 'Davet kodu zorunluluğu kapalı')
    if not o.get('onay'): bul('ONAY_KAPALI', 'BİLGİ', 'docs/owner.json', 'Yönetici onayı kapalı')
except Exception: bul('OWNER_BOZUK', 'ORTA', 'docs/owner.json', 'owner.json okunamadı')
for l in (dosya('docs/members.jsonl') or '').splitlines():
    if '@' in l and '"c"' not in l: bul('UYE_ACIK', 'ACİL', 'docs/members.jsonl', 'Şifresiz üye kaydı'); break

# 3) İş akışları
for wf in git('ls-tree', '--name-only', f'{REF}:.github/workflows').split():
    t = dosya('.github/workflows/' + wf); y = '.github/workflows/' + wf
    dis = re.search(r'^\s+(pull_request_target|issue_comment|repository_dispatch|issues):', t, re.M)
    if re.search(r'^\s+pull_request:', t, re.M) and (re.search(r'secrets\.|contents:\s*write', t) or 'persist-credentials: false' not in t): dis = True
    wr = re.search(r'^\s+workflow_run:', t, re.M) and (re.search(r'secrets\.|contents:\s*write', t))
    if dis or wr:
        bul('WF_DIS_TETIK', 'YÜKSEK', y, 'Dışarıdan tetiklenebilen olay')
    if re.search(r'permissions:\s*write-all', t) or 'permissions:' not in t:
        bul('WF_IZIN', 'ORTA', y, 'İzinler sınırlanmamış')
    for i, s in enumerate(t.splitlines(), 1):
        if re.search(r'\$\{\{\s*github\.event\.(inputs|issue|comment|pull_request\.(title|body|head)|head_commit)', s) and 'env' not in s.split(':')[0]:
            if not re.match(r'\s*[A-Z_]+:\s', s):
                bul('WF_ENJEKSIYON', 'DÜŞÜK', f'{y}:{i}', 'Kullanıcı girdisi doğrudan betiğe yazılıyor')
        if re.search(r'curl[^|]*(drive\.google|drive\.usercontent)', s): bul('WF_DIS_PAKET', 'DÜŞÜK', f'{y}:{i}', 'Doğrulanmamış dış paket indirilip kuruluyor')
        if re.search(r'echo .*secrets\.|set -x', s): bul('WF_SIR_LOG', 'YÜKSEK', f'{y}:{i}', 'Sır günlüğe düşebilir')
        m = re.search(r'uses:\s*([^@\s]+)@(\S+)', s)
        if m and not m.group(1).startswith('actions/'): bul('WF_3P_ACTION', 'ORTA', f'{y}:{i}', f'Üçüncü taraf action: {m.group(1)}')

# 4) Arayüz: dış betikler, bağlanılan adresler, CSP, URL şeması
idx = dosya('docs/index.html')
for m in re.finditer(r'<script[^>]+src="(https?:[^"]+)"', idx): bul('DIS_BETIK', 'YÜKSEK', 'docs/index.html', 'Dış kaynaktan betik: ' + m.group(1).split('/')[2])
if 'Content-Security-Policy' not in idx: bul('CSP_YOK', 'ORTA', 'docs/index.html', 'İçerik güvenlik politikası (CSP) yok')
hosts = set()
js = {}
for f in git('ls-tree', '--name-only', f'{REF}:docs').split():
    if f.endswith('.js'):
        js[f] = dosya('docs/' + f)
        if f != 'lw.js': hosts |= set(re.findall(r'(?:https|wss)://([a-z0-9.-]+)', js[f]))
for h in sorted(hosts): bul('HOST', 'BİLGİ', 'docs/*.js', h)
app = js.get('app.js', '')
if "href=\"${esc(n.url)}\"" in app or 'href="${esc(x.url)}"' in app:
    if not re.search(r'safeUrl|/\^https\?:', app[app.find('function newsHTML'):app.find('function newsHTML') + 400]):
        bul('URL_SEMA', 'DÜŞÜK', 'docs/app.js newsHTML/nrow', 'Haber linkinde http(s) şema denetimi yok')
for f, s in js.items():
    if f == 'lw.js': continue
    for i, line in enumerate(s.splitlines(), 1):
        if re.search(r'\beval\(|new Function\(|document\.write\(', line): bul('TEHLIKELI_API', 'ORTA', f'docs/{f}:{i}', 'eval/new Function/document.write')
        if re.search(r'localStorage\.setItem\([^)]*(ghtok|ownerSK)', line): pass
if re.search(r"g\.hidden=true;return;", app[app.find('async function gate'):app.find('async function gate') + 200]):
    bul('KAPI_KAPALI', 'ORTA', 'docs/app.js gate()', 'Üyelik kapısı kapatılmış')
m16 = re.search(r'while\(raw\.length<(\d+)\)', app)
if re.search(r"'kod:'", app) and '"kodlar"' in oj and not (m16 and int(m16.group(1)) >= 12): bul('KOD_KARMA', 'ORTA', 'docs/owner.json kodlar', 'Davet kodu karmaları herkese açık; kısa kodlar çevrimdışı çözülebilir')
if 'topic' in oj: bul('NTFY_ACIK', 'ORTA', 'docs/owner.json topic', 'Üye kayıt kanalı (ntfy) herkese açık; sahte kayıt gönderilebilir')

# 5) Bağımlılıklar sabitlenmemiş
for wf in git('ls-tree', '--name-only', f'{REF}:.github/workflows').split():
    t = dosya('.github/workflows/' + wf)
    if re.search(r'pip install(?![^\n]*==)(?![^\n]*-r )', t): bul('PIP_SABIT_DEGIL', 'DÜŞÜK', '.github/workflows/' + wf, 'pip paketleri sürüm sabitlenmeden kuruluyor')

out = os.path.join(R, 'guvenlik', 'son.json')
eski = {}
bp = os.path.join(R, 'guvenlik', 'bilinen.json')
if os.path.exists(bp): eski = {x['id']: x for x in json.load(open(bp))}
yeni = [x for x in F if x['id'] not in eski]
kapanan = [x for x in eski.values() if x['id'] not in {y['id'] for y in F}]
json.dump(F, open(out, 'w'), ensure_ascii=False, indent=1)
print('main', git('rev-parse', '--short', REF).strip(), '· bulgu', len(F), '· yeni', len(yeni), '· kapanan', len(kapanan))
for x in yeni: print('YENİ', x['onem'], x['yer'], '-', x['ozet'])
for x in kapanan: print('KAPANDI', x['onem'], x['yer'], '-', x['ozet'])
