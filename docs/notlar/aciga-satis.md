# Açığa satış sınaması (25 Aralık 2026)

**Durum:** bitti, uygulamada değişiklik yok. Rapor: `engine/sinama_aciga/RAPOR.md`.
- Açığa satış getiri seçtirmiyor (uzun vade ve kırılım). Büyük düşüş uyarısı olarak iş görüyor.

**Bekleyen (erdem'in kararı):** uzun vade kartında "açığa satış yüksek" uyarısı; haber etiketi yamasının yayını.

**Diğer kollara**
- Motor (engine/market_news.py): `sentiment()` kelime parçası eşliyor ("Bargain" içinde "gain" olumlu sayılıyor). Hazır yama `engine/sinama_aciga/haber_etiketi.patch`, `git apply --check` geçti. Dosyaya dokunulmadı.
- Uzun vade (engine/uzun_akis.py `temel_puan`): `aciga` için −2, getiri verisiyle ne doğrulandı ne çürütüldü; değişiklik önerilmiyor.
