# Güvenlik kolu (kol/guvenlik)

## 2026-12-13 ilk denetim
- Yalnız okuma. Depo + tüm dalların geçmişi sır kalıpları için tarandı: bulgu yok. Yayınlanan dosyalarda açık kişisel veri yok (üye kayıtları şifreli).
- Rapor: guvenlik/rapor-2026-12-13.md (önem sırasıyla 9 bulgu, öneriler ve ilgili kol).
- Günlük tarama: guvenlik/tara.py + guvenlik/GUNLUK.md, her gün 08:47 TR zamanlanmış görev.

## Diğer kollara notlar (Genel Müdür iletir)
- Üyelik: kilit istemci tarafında; gerçek kilit için sunucu tarafı erişim denetimi (erdem kararı). Üye kanalından gelen kayıtları kendiliğinden owner.json'a işleme; davet kodlarını uzat ya da gizli tuz kullan.
- Tasarım: index.html'e CSP; haber linklerinde yalnız http(s).
- Koordinatör: piyasa.yml'deki eski Drive paket yolunu kaldır; arayuz.yml yayınından docs/notlar/'ı çıkarmayı düşün; pip sürümlerini sabitle.
- Herkes: GitHub anahtarına bitiş tarihi; yalnız yönetici telefonunda.

## Bekleyen
- Bulguların düzeltmeleri ilgili kollarda; düzeltildikçe günlük tarama "KAPANDI" yazar.
