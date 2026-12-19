# Algoritma sınama kolu (18 Ara 2026)

## Yapılan
- erdem: "ilk 4'ünü dene, model analizi yap, paper trading yaptır".
- Sınama (rapor: proje dosyaları algoritma-sinama/rapor.md): yürüyen ileri, Monte Carlo (400 geçmiş), ayar duyarlılığı, dönem ayrımı, model analizi. Kurulumlar islemler_topn.csv.gz, canlı kullanım = taramada hacim sırasına göre ilk 3.
  - Gerçekçi portföy (1% risk, nakit sınırı) 1993-2026: 2 haftalık yıllık %7,4 / düşüş −%64; 2 aylık %11,9 / −%53; SPY %10,5-10,7 / −%55.
  - SPY<200'de yeni işlem yok: 2 haftalık %10,6 / −%27, 2 aylık %13,8 / −%26 (2010-2026'da getiri 1,4-1,5 puan düşük, düşüş az).
  - Hacim sırası ezber değil (yürüyen ileri seçimle aynı). Eski puan (beklenti) ters çalışıyor. Listedeki 3. hisse zayıf.
- Kâğıt üzerinde işlem: engine/paper.py (+ run_all.sh satırı, paper.json git add listesinde). İki sanal hesap 100.000 $, günde ilk 3 AL, %1 risk, takip.json sonucuyla.

- 18 Ara ikinci tur (erdem: "yıllık %50'ye çıkar, değiştirmeden haber ver"): 192 kural birleşimi, 1993-2009'da seç / 2010-2026'da dene. En iyisi "odaklı kural" (SPY<200'de alım yok, her taramada yalnız 1. hisse, 60 gün, hedef x1,5, yarı satış yok, %2 risk): yıllık %27,7 / düşüş −%32 (görmediği dönemde %26,6). %50 bulunamadı; risk artırma, endeks shortu, hisse shortu, kaldıraçlı endeks kötüleştirdi. Rapor eki: algoritma-sinama/rapor.md. Uygulamaya ALINMADI; paper.py'de üçüncü sanal hesap 'odakli' olarak izleniyor (SPY 200 altında olduğu sürece alım yapmaz).

## Bekleyen
- Koordinatör: dalı main'e birleştir (paper.py + run_all.sh).
- Tasarım: docs/data/paper.json'u gösteren bölüm (hesap değeri, açık pozisyonlar, son kapananlar, SPY karşılaştırması).
- Motor ABD: "kazananı daha uzun tut" ayarları (2 haftalıkta 20 gün tutma, yarı satış yok, %50 uzak hedef) iki yarıda da daha iyi; portföy düzeyinde sınanmadan bağlanmasın.
- erdem kararı: SPY<200 filtresi (açık A/B sorusuyla aynı konu).

## Diğer kollara
- run_all.sh'ye tek satır eklendi (portfoy_araci satırından sonra); başka satıra dokunulmadı.

## 18 Ara: sanal odaklı hesap canlı kurala eşitlendi
- paper.py 'odakli' hesabı artık kendi yeniden oynatmasını yapmıyor: summary.odak.secilen (abd_liste.odak_isaretle, kol/motor-abd 4894a51) ve o hissenin 2 aylık takip kaydı (odak: 60 gün, hedef x1,5, h1sat:false) ile alır/kapatır; %2 risk, tek işlem en çok %50.
- summary.odak.acik iken 2 aylık hesap yeni alım yapmaz (seçilmeyenler izleme, takibe girmez); açıkları kapanana kadar izlenir. summary'de odak yoksa eski davranış.
- Tasarım'a not: "Sanal hesap" sekmesinde 2 aylık hesap bundan sonra alım yapmayabilir; atlanan nedeni "2 aylıkta odaklı kural geçerli: alım odaklı hesapta". Üçüncü hesabın adı aynı ('Odaklı kural (sınama önerisi)').
- Motor ABD tanımıyla sınama farkı (değiştirilmedi): takipte süre sonu uzatmasında 2. hedef görülünce devam (EMA20) bakılmadan hedefte çıkılıyor; sınamada (oyna4) devam kuralı uzatmada da işliyordu. Etkisi küçük.

## 19 Ara: sürekli sınama ve izleme raporu (engine/izleme.py)
- Her gece (run_all.sh'ye Koordinatör ekleyecek: paper.py'den sonra `python izleme.py $CUT`): kapanan 2h/2a işlemler (giriş, çıkış, %, R, neden), kural başlangıcından (19 Ara) beri kurulum türü sonuçları vs sınama, son 6 ay canlı kural yeniden sınaması (ger_kirilim_sinama.hisse, wl_daily.pkl), uzun vade Ana liste vs SPY, sanal hesap özeti → engine/izleme.json (mesaj_gunluk, mesaj_haftalik).
- Beklenti: engine/izleme_beklenti.json (islemler_gerkirilim 1993-2026, canlı seçim). Alarm: yeniden sınamada tarihsel 6 aylık pencerelerin <%5'i daha kötüyse (işlemler kümeli, iid p yanıltıcı); canlıda n≥20 ve iid p<0,05 (kaba).
- Zamanlanmış görev 01:47 TR Salı-Cumartesi Koordinatör'e iletir.
- İlk bulgu: son 6 ay zayıf (2a odaklı −0,52R, tarihin en kötü %8'i; 2h tüm −0,18R, %12), alarm sınırı altında değil.
- Kural (KURAL_T, beklenti) değişirse izleme_beklenti.json yeniden üretilmeli.
