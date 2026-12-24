#!/usr/bin/env python3
"""Çelişki taraması 2. adım: topla.js'in durum.json çıktısını kurallardan geçirir.
Kullanım: python3 kontrol.py durum.json bilinen.json rapor.md
bilinen.json: daha önce raporlanmış bulgu kimlikleri (yalnız yeniler raporlanır)."""
import json, re, sys, os, datetime
D = json.load(open(sys.argv[1])); BIL = sys.argv[2]; OUT = sys.argv[3]
P = D['pazar']; B = []  # (kimlik, önem 1-3, metin)
AD = {'abd': 'ABD', 'bist': 'BIST', 'kripto': 'Kripto', 'genel': 'Genel'}
POS = {'AL'}; NEG = {'ALMA', 'SAT', 'STOP', 'SHORT'}
def ek(k, o, m): B.append((k, o, m))
def kaynak(s):
    if s in ('genel', 'arama'): return 'arama/hisse sayfası'
    if s == 'uzun': return 'uzun vade listesi'
    if s == 'key': return 'KEY portföyü'
    w = {'gunluk': 'günlük', 'haftalik': 'haftalık', 'aylik': 'aylık'}.get(s.split('.')[0], s)
    g = s.split('.')[1] if '.' in s else ''
    return f"{w} {'Riskli' if g=='risk' else g.upper() if g=='etf' else 'liste'}"
for mk in ['abd', 'bist', 'kripto']:
    v = P.get(mk + '_tr', {}).get('veri')
    if not v: ek(f'{mk}:veri-yok', 1, f'{AD[mk]}: uygulama verisi yüklenemedi.'); continue
    k = v.get('karar'); kl = k[0] if k else ''
    olumlu = kl.startswith('Olumlu'); olumsuz = kl.startswith('Olumsuz')
    sw = v.get('swing') or {}; L = v.get('liste', {})
    longs = sum(n for x, n in L.items() if x.endswith('.long')); shorts = sum(n for x, n in L.items() if x.endswith('.short'))
    if v.get('ktrend') and v['ktrend'].get('kapali') and olumlu:
        ek(f'{mk}:baslik-olumlu-kapi-kapali', 1, f'{AD[mk]}: üstte "Piyasa: {kl}" yazıyor, hemen altında BTC kuralı "NAKİT" diyor ve kurulumlar "rejim olumsuz" diye listeden çıkarılmış.')
    ek_tr = P.get(mk + '_tr', {}).get('ekran', {})
    if 'Ayı rejimi' in ek_tr.get('gunluk', '') and olumlu:
        ek(f'{mk}:baslik-olumlu-swing-ayi', 1, f'{AD[mk]}: üstte "Piyasa: {kl}", trade sekmelerinde ise "Ayı rejimi: yeni long açma" yazıyor; aynı satırda "Piyasa yönü: {sw.get("durum")}" ve listede {longs} long var.')
    if 'Ayı rejimi' in ek_tr.get('gunluk', '') and re.search(r'Piyasa yönü[^:\n]*: (AL|FIRSAT)', ek_tr.get('gunluk', '')):
        ek(f'{mk}:swing-ici-celiski', 2, f'{AD[mk]}: trade sekmelerindeki rejim satırı kendi içinde çelişiyor: "Ayı rejimi … yeni long açma" ile "Piyasa yönü: {sw.get("durum")}" yan yana.')
    if sw.get('mod') == 'firsat' and shorts:
        ek(f'{mk}:firsat-short', 2, f'{AD[mk]}: rejim satırı "Fırsat rejimi … short yok" diyor ama listelerde {shorts} short kurulumu var.')
    longs_al = sum(1 for Ls in v.get('rozet', {}).values() for x in Ls if x[0].endswith('.long.LONG') and x[1] == 'AL')
    hm = ek_tr.get('home', '')
    if 'SPY 200 günlük ortalamanın üstünde' in hm and '200 günlüğün altında' in (ek_tr.get('haftalik', '') + ek_tr.get('aylik', '')):
        ek(f'{mk}:spy200-metin-ters', 1, f'{AD[mk]}: ana sayfa "SPY 200 günlük ortalamanın üstünde: AL var" diyor, işlem sekmelerindeki rejim satırı "Ayı rejimi (SPY 200 günlüğün altında)" diyor. İkisinden biri yanlış.')
    if 'Piyasa: Olumlu' in hm: olumsuz = False  # ekrandaki başlık esas
    if olumsuz and longs_al:
        ek(f'{mk}:olumsuz-long', 2, f'{AD[mk]}: piyasa "Olumsuz" iken AL listelerinde {longs_al} long kurulum "AL" rozetiyle duruyor.')
    # (önbellek sürüm şartı 102 · Hızlı Açılış'ta kalktı; o kural silindi)
    if v.get('appver') and v.get('APPV') and int(v['appver'] or 0) > int(v['APPV'] or 0):
        ek(f'{mk}:appver', 2, f'Veri sürümü ({v["appver"]}) uygulama sürümüyle ({v["APPV"]}) aynı değil: bir sonraki tam analize kadar uygulama her açılışta "Yeni sürüm yükleniyor…" deyip kendini bir kez yeniden yükler ve önbellekteki veriyi kullanmaz.')
    for t, Ls in v.get('rozet', {}).items():
        # arayüz artık hisse sayfasında tek karar (birincil) gösteriyor: varsa onunla karşılaştır
        ara = [x for x in Ls if x[0] == 'arama']
        pos = [s for s, r, a in Ls if r in POS and not s.startswith('takip') and s not in ('genel', 'arama')] if ara else [s for s, r, a in Ls if r in POS and not s.startswith('takip')]
        neg = [(s, a) for s, r, a in (ara if ara else Ls) if r in NEG and not s.startswith('takip')]
        if pos and neg:
            ad = t.replace('.IS', '').replace('-USD', '')
            ek(f'{mk}:rozet:{t}', 3 if all(p.split('.')[1:2] == ['risk'] for p in pos) else 2,
               f'{AD[mk]} {ad}: {kaynak(pos[0])} "AL" diyor, {kaynak(neg[0][0])} "{neg[0][1]}" diyor. Hisseye nereden girildiğine göre farklı karar görünüyor.')
# Genel sekmesi ile ABD sekmesi aynı piyasa için farklı karar
ga = P.get('genel_tr', {}).get('ekran', {}).get('home', ''); aa = P.get('abd_tr', {}).get('ekran', {}).get('home', '')
m1 = re.search(r'Piyasa: ([^\n]+)', ga); m2 = re.search(r'Piyasa: ([^\n]+)', aa)
if m1 and m2 and m1.group(1).split()[0] != m2.group(1).split()[0]:
    ek('genel:abd-karar-farkli', 1, f'Genel sekmesinde "Piyasa: {m1.group(1)}", ABD sekmesinde "Piyasa: {m2.group(1)}" yazıyor (ikisi de ABD için). Genel trende, ABD modele bakıyor.')
for mk in ['abd']:
    h = P.get(mk + '_tr', {}).get('ekran', {}).get('home', '')
    if 'çünkü faiz, kur ve piyasa genişliği' in h:
        alt = re.search(r'Piyasa yönü modeli: ([^\n]+)', h)
        ek(f'{mk}:aciklama-gosterge', 3, f'{AD[mk]}: açıklama "model faiz, kur ve piyasa genişliğine de bakıyor" diyor ama model satırı "{alt.group(1) if alt else "?"}" diyor; bu pazarın modeli o göstergeleri kullanmıyor olabilir.')
# Opsiyon kartı: "Kâr olasılığı" ile "Geçmişte bu tipte: kârda" farklı oranlar
op = P.get('abd_tr', {}).get('ekran', {}).get('opsiyon', '')
ko = re.findall(r'Kâr olasılığı %(\d+)', op); kg = re.findall(r'kârda %(\d+)', op)
if ko and kg and any(a != b for a, b in zip(ko, kg)):
    ek('opsiyon:kar-olasiligi-iki-oran', 2, f'Opsiyon önerilerinde aynı kartta "Kâr olasılığı %{ko[0]}" ve "Geçmişte bu tipte: kârda %{kg[0]}" yazıyor; hangisinin neyi ölçtüğü (vadede mi, takip kuralıyla mı) yazmıyor.')
# EN sayı biçimi bozuk (ör. "50,%")
for k, v in P.items():
    if not k.endswith('_en'): continue
    for w, txt in v.get('ekran', {}).items():
        m = re.search(r'\d+,%', txt)
        if m: ek(f'en-sayi-bicimi:{w}', 3, f'İngilizce {w} ekranında bozuk yüzde biçimi: "{txt[max(0,m.start()-20):m.end()+5]}"'); break
# EN: sınama kartı her pazarda "US stocks"
for mk in ['bist', 'kripto']:
    e = P.get(mk + '_en', {}).get('ekran', {}); t_ = P.get(mk + '_tr', {}).get('ekran', {})
    for w in ['gunluk', 'haftalik', 'aylik']:
        if re.search(r'\d+ US stocks', e.get(w, '')):
            m = re.search(r'(\d+) US stocks[^\n]*?followed for ([^\n]*?) after', e[w]); mt = re.search(r'(\d+ [^,\n]+), [^;\n]+; her kurulum girişten sonra ([^\n]+?) izlendi', t_.get(w, ''))
            ek(f'{mk}:en-us-stocks:{w}', 2, f'{AD[mk]} İngilizce: sınama kartı "{m.group(1) if m else "?"} US stocks, {m.group(2) if m else "?"}" diyor; Türkçesi "{mt.group(1) if mt else "?"}, {mt.group(2) if mt else "?"}". Varlık türü ve süre çeviride sabit yazılmış.')
# EN ekranda Türkçe kalan satırlar (haber/şirket adı hariç)
trw = re.compile(r'\b\w*[ğışçĞİŞÇ]\w*\b'); say = {}
for mk in ['abd', 'bist', 'kripto']:
    for w, txt in P.get(mk + '_en', {}).get('ekran', {}).items():
        if w in ('news', 'cpf', 'kirilim', 'gurus') or (w == 'opsiyon' and mk != 'abd'): continue  # haber/şirket metinleri kaynakta Türkçe
        if w == 'home': txt = txt.split('\nHeadlines\n')[0]  # ana sayfada haber başlıklarından öncesi
        n = sum(1 for l in txt.split('\n') if trw.search(l) and len(l) > 12 and 'version' not in l)
        if n: say[f'{AD[mk]}/{w}'] = n
if say:
    ek('en-turkce-kalan', 3, 'İngilizce modda Türkçe kalan uzun satırlar var: ' + ', '.join(f'{k} {n}' for k, n in sorted(say.items())) + '.')
for k, v in P.items():
    for h in v.get('hata', [])[:2]: ek(f'js-hata:{k}:{h[:60]}', 2, f'{k}: sayfada JavaScript hatası: {h}')
# yalnız yenileri raporla
_g = set(); B = [b for b in B if not (b[0] in _g or _g.add(b[0]))]
bil = json.load(open(BIL)) if os.path.exists(BIL) else {}
yeni = [b for b in B if b[0] not in bil]; giden = [k for k in bil if k not in {b[0] for b in B}]
bugun = datetime.date.today().isoformat()
for b in B: bil.setdefault(b[0], bugun)
for k in giden: bil.pop(k, None)
json.dump(bil, open(BIL, 'w'), ensure_ascii=False, indent=0)
ON = {1: 'Önemli', 2: 'Orta', 3: 'Küçük'}
with open(OUT, 'w') as f:
    f.write(f'# Çelişki taraması {bugun}\n\nToplam {len(B)} bulgu, {len(yeni)} yeni, {len(giden)} düzelmiş.\n\n')
    for o in (1, 2, 3):
        X = [b for b in sorted(yeni) if b[1] == o]
        if not X: continue
        rz = [b for b in X if ':rozet:' in b[0]]; dz = [b for b in X if ':rozet:' not in b[0]]
        f.write(f'## {ON[o]}\n')
        for b in dz: f.write(f'- {b[2]}\n')
        for b in rz[:15]: f.write(f'- {b[2]}\n')
        if len(rz) > 15: f.write(f'- … ve {len(rz)-15} hisse daha (aynı tür)\n')
        f.write('\n')
    if giden: f.write('## Düzelmiş\n' + ''.join(f'- {k}\n' for k in giden))
print(json.dumps({'toplam': len(B), 'yeni': len(yeni), 'duzelen': len(giden)}))
