#!/bin/bash
# Günlük çelişki taraması (kol/celiski). Bulut oturumundan çalıştırılır.
# 1) celiski/tetik.txt'yi değiştirip push eder -> "Celiski veri" iş akışı canlı siteden veriyi celiski/veri/'ye yazar
# 2) veriyi çeker, main'deki arayüzü bu veriyle yerelde açar (topla.js), kurallardan geçirir (kontrol.py)
# 3) yalnız yeni bulguları celiski/rapor.md'ye yazar, bilinen.json'u günceller, commit + push
set -e
cd "$(git rev-parse --show-toplevel)"
git fetch -q origin main kol/celiski && git checkout -q kol/celiski && git merge -q --ff-only origin/kol/celiski || true
ESKI=$(cat celiski/veri/zaman.txt 2>/dev/null || echo yok)
date -u > celiski/tetik.txt && git add celiski/tetik.txt && git commit -qm "Çelişki: tarama tetik" && git push -q origin kol/celiski
for i in $(seq 1 40); do sleep 15; git fetch -q origin kol/celiski; Y=$(git show origin/kol/celiski:celiski/veri/zaman.txt 2>/dev/null || echo yok); [ "$Y" != "$ESKI" ] && break; done
git merge -q --ff-only origin/kol/celiski
[ "$(cat celiski/veri/zaman.txt)" = "$ESKI" ] && { echo "VERI GELMEDI"; exit 2; }
S=/tmp/celiski_site; rm -rf $S; mkdir -p $S; git archive origin/main docs | tar -x -C $S --strip-components=1
V=celiski/veri; mkdir -p $S/data/bist/uzun $S/data/kripto $S/data/uzun
cp $V/data_summary.json $S/data/summary.json; cp $V/data_bist_summary.json $S/data/bist/summary.json; cp $V/data_kripto_summary.json $S/data/kripto/summary.json
for x in all; do cp $V/data_$x.json $S/data/$x.json; cp $V/data_bist_$x.json $S/data/bist/$x.json; cp $V/data_kripto_$x.json $S/data/kripto/$x.json; done
cp $V/data_uzun__liste.json $S/data/uzun/_liste.json 2>/dev/null || true; cp $V/data_opsiyon.json $S/data/opsiyon.json 2>/dev/null || true
cmp -s $V/app.js $S/app.js || echo "UYARI: canlı app.js main ile aynı değil (yayın bekliyor olabilir)"
(cd $S && python3 -m http.server 8766 >/dev/null 2>&1 & echo $! > /tmp/celiski_http.pid); sleep 1
node celiski/topla.js http://localhost:8766/ /tmp/celiski_durum.json; kill $(cat /tmp/celiski_http.pid) || true
python3 celiski/kontrol.py /tmp/celiski_durum.json celiski/bilinen.json celiski/rapor.md
mkdir -p celiski/gecmis && cp celiski/rapor.md celiski/gecmis/$(date -u +%F).md
git add celiski/bilinen.json celiski/rapor.md celiski/gecmis && git commit -qm "Çelişki taraması $(date -u +%F)" && git push -q origin kol/celiski || true
cat celiski/rapor.md
