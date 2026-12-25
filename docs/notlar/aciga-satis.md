# Açığa satış sınaması (25 Aralık 2026)

**Durum:** bitti, uygulamada değişiklik yok. Rapor: `engine/sinama_aciga/RAPOR.md`.
- Açığa satış getiri seçtirmiyor (uzun vade ve kırılım). Büyük düşüş uyarısı olarak iş görüyor.

**Bekleyen (erdem'in kararı):** uzun vade kartında "açığa satış yüksek" uyarısı; haber etiketi yamasının yayını.

**Diğer kollara**
- Motor (engine/market_news.py): `sentiment()` kelime parçası eşliyor ("Bargain" içinde "gain" olumlu sayılıyor). Hazır yama `engine/sinama_aciga/haber_etiketi.patch`, `git apply --check` geçti. Dosyaya dokunulmadı.
- Uzun vade (engine/uzun_akis.py `temel_puan`): `aciga` için −2, getiri verisiyle ne doğrulandı ne çürütüldü; değişiklik önerilmiyor.

## Uygulamaya hazırlanan (25 Aralık 2026, erdem onayladı: "6-7 yi geç diğerleri yayınla", 3. madde)
- `engine/aciga.py`: her analizde FINRA'nın son raporunu çeker, oranı %20'yi geçen hisselerin `t/<KOD>.json` dosyasına `aciga={oran,tarih}` yazar. Yalnız sınamanın yapıldığı liste (`wl_fund.pkl`), SEC hisse sayısı 200 günden yeni olanlar. FINRA'ya ulaşılamazsa `engine/aciga.json` (son iyi sonuç, en çok 45 günlük) kullanılır; hata analizi durdurmaz.
- `docs/app.js` `acigaHTML`: hisse ve işlem sayfasında Plan başlığının altında uyarı kutusu, TR/EN, rapor tarihiyle. AL-SAT ve puan aynı.
- `engine/market_news.py`: haber etiketi artık kelimenin parçasına bakmıyor (dosya Motor ABD'nin; onaylı düzeltme).
- **Koordinatör'e:** `git apply docs/notlar/aciga-kanca.patch` (run_all.sh'a bir satır + aciga.json'ın kaydı). Bu olmadan uyarı görünmez. APPV/sw.js'e dokunulmadı.
- Sınama: `engine/test_aciga.py`, `tests/aciga_ui.cjs`.
- Denenmedi: FINRA'nın GitHub Actions'tan açılması. İlk analizde günlükte "açığa satış uyarısı: N hisse … (yeni)" yazmalı; "(önbellek)" yazarsa ulaşılamamıştır.
- Sınır: rapordan sonra ileri bölünen hissede oran bir sonraki rapora kadar düşük kalabilir (uyarı eksik çıkar, yanlış çıkmaz).
