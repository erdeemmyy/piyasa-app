# Günlük güvenlik koşusu (kol/guvenlik)
1. git fetch origin main kol/guvenlik; kol/guvenlik dalına geç, origin/kol/guvenlik ile eşitle.
2. python3 -I guvenlik/tara.py .  → YENİ / KAPANDI satırları.
3. git log/diff $(cat guvenlik/son_main.txt)..origin/main → docs/*.js, index.html, .github/workflows, engine/members.py, owner.json değişikliklerini elle gözden geçir (innerHTML'e kaçışsız dış metin, yeni dış adres, izin/tetik değişikliği, sır).
4. Yeni bulgu varsa guvenlik/gunluk/<tarih>.md yaz; son.json → bilinen.json; son_main.txt güncelle; commit + push kol/guvenlik.
5. Thread'e: yeni/değişen bulgu yoksa tek satır; varsa kısa liste. Sır/kişisel veri değerini asla yazma, yalnız yerini.
