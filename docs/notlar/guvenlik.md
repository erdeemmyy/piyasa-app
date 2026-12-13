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

## 2026-12-13 Üyelik düzeltmesi incelendi (kol/uyelik bbce109)
- Bulgu 4 (davet kodu) KAPANDI: 16 karakter, sapmasız rastgele (~78 bit); açık tuzla bile tahmin edilemez. Gizli tuz önerisi geri çekildi (Üyelik haklı: istemci tuzu bilmek zorunda).
- Bulgu 3 (sahte kayıt) büyük ölçüde KAPANDI: kod harcamak için kodun kendisi gerekiyor; sahte kayıtlar artık kod bağlamıyor; telefon bağlama yalnız tek telefonlu kayıtta kendiliğinden. Kalan küçük risk: sahte kayıt kendiliğinden bağlamayı durdurup yöneticiyi elle "Son telefona bağla"ya düşürebilir (yönetici hangi telefon olduğuna bakmalı).
- Yeni küçük not (DÜŞÜK): kod harcama bildirimi kodu açık metin olarak herkese açık ntfy kanalına yazıyor. İlk gelen kazandığı için kod çalınamaz; ama uyeler.yml'in bir sonraki koşusuna kadar (≤2 saat) kanalı izleyen biri aynı kodla geçici olarak girebilir, bağlama yapılınca dışarı düşer. İstenirse bildirim owner pk ile şifrelenebilir ya da uyeler.yml sıklığı artırılabilir.

## 2026-12-13 "piyasa-koordinator" commit'leri incelendi
- 68cf93e + 13 dalda "Direktör: organizasyon talimatı" (11:16–11:19 UTC). Yalnız docs/notlar/*.md; kod, iş akışı, owner.json yok. Anahtar isteme, main'e yazma, dış adrese veri gönderme talimatı yok.
- Push yolu: o aralıkta hiç Actions koşusu yok, yani iş akışı değil; erdeemmyy yetkisiyle dışarıdan push. Saat dilimi +03:00 (bulut oturumları UTC yazar), tek seferde betikle 13 dal. En olası: erdem'in kendi bilgisayarındaki ya da başka bir Claude oturumu. Kesin pusher API'den görülemedi.
- Kural farkı: "müdürlük içi çakışmayı lider kol çözer" maddesi erdem'in anlaşmazlık kuralıyla çelişiyor; müdürlük yapısı proje talimatındakinden farklı; Güvenlik kolu yok. Karar erdem'in.
