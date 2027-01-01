"""Uzun vade listesi: hisse grupları, "ne yapıyor / neden seçildi" açıklaması ve haftalık düşüş notu (kol/uzun-vade, 16 Ara 2026).

İstek (erdem): uzun vade portföyüne (1) temeli sağlam, düşüşlerde az düşen ve sonra yükselebilecek, (2) çığır açabilecek çalışmalar yapan,
(3) değerinin altında ama temeli bozulmamış hisseler; her hisseye neden seçildiği ve ne yaptığı; haftalık tarama (açıklama / bilanço sonrası
gereksiz düşenler). Yapı bozulmayacak, yalnız seçim yeniden ele alınacak.

Sınama (Claude Science defteri, 16 Ara 2026; 512 ABD hissesi, 2011-06 – 2026-11 ay sonları, SEC'te o gün dosyalanmış veriyle; evren bugünün
izleme+tarama listesi → hayatta kalma yanlılığı, mutlak getiriler şişik). "Fark" = grup medyanı − evren medyanı, SPY'ye göre 12 ay fazla getiri.
  G1 SAĞLAM: fs2 ≥ 70 + kalite (gelir büyümesi ≥ %10, net marj ≥ %10, serbest nakit marjı ≥ %5, net nakit ya da borç/özkaynak < 1)
     + son 2 yılda düşüş yakalama oranı evrenin alt yarısında. 12 ay +14,1 puan (2011-18 +8,3 · 2019-26 +20,4), ayda ortalama 4,9 hisse.
     SPY'nin %15+ düştüğü 4 dönemde (2018, 2020, 2022, 2025) ortalama düşüş evrenden az: −21/−31/−14/−16 % (evren −23/−35/−24/−25).
     Toparlanmada evrenin gerisinde kaldı; "az düşer" kanıtlı, "sonra çok yükselir" kanıtlı değil.
  G3 DEĞERİNİN ALTINDA: Fiyat/Satış evrenin en ucuz %30'unda + temel sağlam (yıllık ve son çeyrek gelir büyümesi ≥ 0, brüt marj bir yılda
     3 puandan fazla düşmemiş, net kâr ya da serbest nakit artıda) + gelir büyümesi ≥ %10. 12 ay +11,2 puan (+6,6 · +16,3), ayların %70'inde
     artıda; 24 ay +14,7 (+15,8 · +13,2). Kendi 5 yıllık F/S ortalamasının altında olmak tek başına işe yaramadı (−1,5).
  G2 ÇIĞIR AÇICI: tema evreni (KEY portföyü araştırması + Claude portföyünün uzay/biyotek/robotik kovaları) + gelir büyümesi ≥ %30.
     12 ay +3,3 (+0,5 · +6,3) ama ayların yalnız %46'sında artıda: KANITLANMIŞ ÜSTÜNLÜK YOK, araştırma seçimi olarak etiketlenir.
  Bilanço sonrası sert düşüş (8-K 2.02 günü ve ertesi ≤ −%10, temel sağlam): 714 olay, sonraki 12 ay medyan −3,2 puan (geri dönmüyor);
     ucuz yarıdaysa 243 olay +3,0 (iki dönemde de artı). Bu yüzden düşüş tek başına alım nedeni değil; yalnız nota yazılır.
  Liste düzeyinde (ilk 25, eşit ağırlık): mevcut fs2 kuralı 12 ay +8,2 / 24 ay +11,8 puan; mevcut + 5 G1 yeri +7,3 / +10,7;
     tamamen 3 grup +7,6 / +9,2. 2020 çöküşünde mevcut −39,2 %, mevcut + 5 G1 −36,4 %.
16 Ara 2026 (2. istek, erdem): "Çığır açıcı hisseleri geçmişle düşünme, işleri olursa çok büyük getiri getirebilecek hisselerden seç."
  → G2 artık geriye dönük filtre değil: KEY portföyünün elle yazılmış ileriye dönük tezinden (key_pf.RESEARCH; tez + katalizör + riskler)
     her temadan en yüksek ağırlıklı hisse, G2_YER kadar. Geçmiş sınamaya dayanmaz; "araştırma seçimi" etiketi ve risk cümlesiyle gösterilir.
  Yıllık %50 hedefi sınaması (aynı veri, aylık yenilenen eşit ağırlık, 2011-06 – 2026-10; hayatta kalma yanlılığı ~9 puan şişirir):
     mevcut 25 hisse %31,4/yıl (en büyük düşüş −24) · 15 hisse %32,7 (−31) · 10 hisse %35,2 (−34) · 5 hisse %38,8 (−39);
     fs2 içinde momentum ilk 5 %39,5 (−55); 25 içinde 8 çığır açıcı %29,2 (−30); yalnız çığır açıcı 10 %27,5 (−53).
     Hiçbir düzen %50'ye ulaşmadı; yoğunlaştıkça getiri birkaç puan artıyor, düşüş hızla büyüyor. 2026'da yoğun listeler eksi (5 hisse −%20).
16 Ara 2026 (3. istek, erdem): "Değerlemesi düşük, ilerde çok yüksek getiri sağlayabilecek, SanDisk gibi; biyoteknoloji, robotik…"
  G4 UCUZ YENİLİKÇİ: yenilikçi sektör evreni (tema_evreni) + F/S evrenin ucuz yarısında + son çeyrek gelir büyümesi ≥ %10, çeyrek ivmesine göre sıralı.
     12 ay medyan fark +5,7 puan (2011-18 +0,5 · 2019-26 +20,7), ayların %62'si artıda, ayda ~4 hisse. Yalnız ilk 10: %38,7/yıl, düşüş −41.
     Liste: mevcut 15 + 5 G1 + 5 G4 → %31,3/yıl, en büyük düşüş −21,2 (mevcut 25: %31,4 / −24,2; mevcut + 5 G1: %31,1 / −23,3).
     Denenen diğer "SanDisk profili" (ucuz + çeyrek ivmesi + brüt marj artışı) dönemler arasında tutarsız (2011-18 −8, 2019-26 +33) → alınmadı.
     Uyarı: yenilikçi evren bugünün bilgisiyle seçildi (geriye bakış yanlılığı), fark iyimser olabilir.
16 Ara 2026 (4. istek, erdem): "hisse sayısını biraz azalt, iyiler ve sektörler kalsın, istediğim tipleri ekle" → liste 20 (longterm.LISTE_N):
  G1 4 + G4 4 + G2 4 yer, kalan ana kural (fs2), ana kural bir sektörden en çok 3 ekler. Sınama (G2 hariç, ileriye dönük olduğu için sınanamaz):
     ana 25: %31,4/yıl, düşüş −24,2, en kötü yıl −8,9 · ana 12 + G1 4 + G4 4 (20): %33,5, −23,7 · ana 10 + 5 + 5 (20): %33,7, −21,3
     · ana 8 + 4 + 4 (16): %35,4, −22,7 · ana 6 + 3 + 3 (12): %37,9, −24,2, en kötü yıl −17. 20 hissede iki dönemde de ana kuraldan iyi.
16 Ara 2026 (5. istek): çığır açıcılar her temadan en ağırlıklı yerine Claude'un başarı/getiri tahminine (TAHMIN, beklenen kat) göre seçilir.
Bu modül seçim kuralını değiştirmez; longterm.update hangi seçeneğin uygulanacağını SECENEK ile alır (kullanıcı kararı)."""
import json, os, re, numpy as np, pandas as pd

TEMA_FN = 'uzun_aciklama.json'        # Türkçe şirket açıklaması önbelleği {t: {'tr': ..., 'kaynak': ...}}
G1_YER = 4                            # mevcut + 5 sağlam seçeneğinde G1'e ayrılan yer
G2_YER = 4                            # araştırma seçimi yeri: TAHMIN'deki beklenen kata göre
ROBOT_YER = 2                         # robotik yeri (erdem 16 Ara 19:00, Anthropic–Arm robot filosu haberi): TAHMIN'de robot temalı en yüksek beklenen
G4_YER = 4                            # ucuz yenilikçi (SanDisk tipi) yeri: yenilikçi sektör + F/S ucuz yarıda + son çeyrek büyümesi ≥ %10

def _n(v):
    try: v = float(v)
    except Exception: return np.nan
    return v if np.isfinite(v) else np.nan

def arastirma():
    try:
        import key_pf; return key_pf.RESEARCH
    except Exception: return {}

def tema_evreni():
    """Yenilikçi sektör evreni: KEY araştırması + Claude portföyünün yenilik (uzay, biyotek, robotik, yapay zekâ, enerji) kovaları."""
    T = set(arastirma())
    try:
        import claude_pf
        for k, ad, n, tur, ev in claude_pf.BUCKETS:
            if tur == 'inov': T |= set(ev.split())
    except Exception: pass
    return T

# Çığır açıcı seçimi (erdem 16 Ara 2026: "yaptıkları çalışmalarda ne kadar başarılı olacaklarını, hayata geçtiğinde büyük getiri sağlayıp
# sağlamayacağını tahmin et, ona göre seç"). Her hisse için Claude'un tahmini (KEY araştırması 9 Ara 2026 verisiyle, 16 Ara 2026):
#   t: (kritik iş, başarı olasılığı, başarıda 3-5 yılda fiyat katı, başarısızlıkta fiyat katı)
# Beklenen kat = p × başarı katı + (1 − p) × başarısızlık katı. Sınanmış değil, tahmindir; araştırma tezi değişince güncellenmeli.
TAHMIN = {
 'RKLB': ('Neutron roketinin uçması ve orta sınıf fırlatma pazarına girmesi (ilk uçuş 2027\'ye kaldı: yakıt tankı kubbesinde boşluklar bulundu, testler 2027 ilk çeyrekte bitince tarih verilecek)', 0.65, 3.0, 0.5),
 'ASTS': ('uydudan doğrudan telefona ağın kurulup operatör gelirine dönmesi', 0.50, 4.0, 0.25),
 'RVMD': ('RAS ilacının birinci basamak pankreas ve akciğer kanserine genişlemesi', 0.60, 3.0, 0.7),
 'OUST': ('robot ve otomasyonda sensör standardı olup kâra geçmesi', 0.45, 4.0, 0.3),
 'LEU':  ('yeni nesil reaktör yakıtında (HALEU) tek ABD üreticisi olarak ölçeklenmesi', 0.50, 3.5, 0.35),
 'MDGL': ('siroz çalışmasının başarılı olup hasta havuzunun büyümesi', 0.65, 2.5, 0.7),
 'NTRA': ('kan testiyle kanser takibinin standart olması ve geri ödemenin artması', 0.75, 2.2, 0.6),
 'NTLA': ('vücut içi gen düzenlemenin onay alıp ticari başarıya ulaşması', 0.50, 3.0, 0.4),
 'ALAB': ('yeni müşteriler ve ürünlerle yapay zekâ bağlantı çiplerinde büyümenin sürmesi', 0.60, 2.5, 0.45),
 'TEM':  ('kanser verisi lisanslarının büyüyüp şirketin kâra geçmesi', 0.60, 2.5, 0.4),
 'MP':   ('ABD mıknatıs tedarik zincirinde Çin\'e alternatif olması', 0.60, 2.5, 0.4),
 'KRMN': ('füze savunma programlarında alt sistem tedarikinin büyümesi', 0.75, 2.0, 0.6),
 'IONQ': ('kuantum bilgisayarın ticari fayda sağlaması', 0.30, 5.0, 0.2),
 'BWXT': ('ABD\'de yeni reaktör siparişlerinin başlaması', 0.60, 2.2, 0.75),
 'CRDO': ('optik bağlantı ürünlerinde milyar dolarlık iş', 0.65, 2.2, 0.45),
 'KTOS': ('insansız savaş uçağı siparişlerinin kesinleşmesi', 0.50, 2.5, 0.5),
 'MU':   ('bellek kıtlığının 2027-28 boyunca sürmesi', 0.65, 2.0, 0.5),
 'TER':  ('Universal Robots kollarının yapay zekâ ajanlarıyla yönetilmesi (Anthropic Model Hardware Standard ortağı, 16 Ara 2026) ve çip testi büyümesinin sürmesi', 0.70, 2.2, 0.6),
 'ISRG': ('kalp cerrahisi ve yeni robot nesliyle büyümenin canlanması', 0.80, 1.6, 0.8),
 'SYM':  ('Walmart dışı müşterilerle depo robotlarının yayılması', 0.60, 2.0, 0.5),
 'VRT':  ('veri merkezi güç ve soğutma siparişlerinin sürmesi', 0.70, 1.8, 0.55),
 'GEV':  ('gaz türbini ve şebeke sipariş defterinin 250 milyar $\'a çıkması', 0.75, 1.7, 0.6),
 'CEG':  ('nükleer elektriğin veri merkezlerine uzun vadeli satışı', 0.75, 1.6, 0.7),
 'SPCX': ('Starlink büyümesinin çok yüksek değerlemeyi taşıması', 0.80, 1.6, 0.5),
 'ARM':  ('robot ve yapay zekâ ajanı cihazlarında standart çip mimarisi olması (Anthropic ile robot filosu iş birliği)', 0.60, 2.2, 0.55),
}
TEMA_AZAMI = 2                        # araştırma seçiminde bir temadan en çok 2 hisse

# Agresif çığır açıcılar (erdem 16 Ara 2026: "başka hisseler de bul, sektörel ayır, agresif olsun, değerlemesi düşük çığır açacak hisseler").
# KEY araştırması dışındaki yenilik evreninden, fiyat/satışı düşük ya da büyümesine göre ucuz ve başarırsa birkaç kat getirebilecek hisseler.
# Seçim ve tahmin Claude'un (16 Ara 2026, Kasım 2026 SEC verisi: F/S, gelir büyümesi). Uzun vade listesine girmez, ayrı bölümde gösterilir.
#   t: (sektör, ne yapıyor, kritik iş, başarı olasılığı, başarıda 3-5 yıllık kat, başarısızlıkta kat)
AGR_SEKTOR = [('biyotek', 'Biyoteknoloji'), ('robot', 'Robotik ve otonom'), ('uzay', 'Uzay'), ('ai', 'Yapay zekâ altyapısı'), ('enerji', 'Enerji ve savunma'), ('dalga', 'Sıradaki dalga (öngörü)'), ('kucuk', 'Küçük şirketler (para girişi)')]
AGRESIF = {
 # Sıradaki dalga (erdem 16 Ara 19:13: "dünya nereye gidiyor, SNDK/MU/NBIS/MRVL/AAOI gibi sıradakini bul"): bellekten sonra darboğaz paketleme,
 # alt taban (substrat), optik bağlantı ve test olarak görülüyor (IDC, Deloitte 2027, Morgan Stanley 2027 görünümü); yazılım "yapay zekâyı kullananlar" aşaması.
 'S': ('dalga', 'SentinelOne: yapay zekâ tabanlı siber güvenlik (uç nokta, bulut, kimlik); yapay zekâ ajanlarının güvenliğine yöneliyor.', "şirketlerde yapay zekâ ajanları yayıldıkça güvenlik harcamasının artması ve kalıcı kâra geçiş: 3. mali çeyrek (Eki 2026) gelir 314,7 M$ (+%22), yıllık tekrar eden gelir 1,276 milyar $ (+%21), düzeltilmiş faaliyet marjı %14,4 (GAAP −%13,1); hacim 2,5 kat ve %64'ü yükselen günlerde, en büyük 10 kurumun 8'i ekledi. Hisse 16 Aralık'tan beri +%24, Google'ın yapay zekâ kodu çalınınca (30 Aralık) bir yılın zirvesine çıktı; bu haber şirkete doğrudan satış getirmiş değil, F/S ~12 ve fiyat ortalama analist hedefinin üstünde. Risk: içeriden alım yok, 6 ayda 28 satış (~28,5 M$); 1,41 milyar $ hisseye çevrilebilir borç", 0.50, 2.0, 0.44),
 'AMKR': ('dalga', 'Amkor: çip paketleme ve test; yapay zekâ çiplerinin gelişmiş paketlemesinde ABD\'nin en büyük şirketi.', 'gelişmiş paketleme (ara katman) kapasitesinin NVIDIA siparişleriyle katlanması; paketleme darboğazının 2027-28\'de sürmesi', 0.60, 2.5, 0.6),
 'ONTO': ('dalga', 'Onto Innovation: gelişmiş paketleme ve panel düzeyi paketleme için ölçüm/denetim cihazları.', 'panel düzeyi paketlemenin seri üretime geçmesi (yönetim bu geliri 2026\'da iki katından fazla bekliyor)', 0.55, 2.3, 0.6),
 'FORM': ('dalga', 'FormFactor: çip ve yüksek bant genişlikli bellek (HBM) testinde kullanılan prob kartları.', 'HBM ve yapay zekâ çipi test hacminin bellek kıtlığıyla birlikte büyümesi', 0.55, 2.3, 0.6),
 'POET': ('dalga', 'POET Technologies: lazer, dedektör ve modülatörü tek yonga üstünde birleştiren optik ara katman (çipe gömülü optik).', 'çipe gömülü optiğin (CPO) yaygınlaşıp şirketin seri üretim siparişi alması; geliri çok küçük, ikili sonuç', 0.25, 6.0, 0.15),
 'GLW': ('dalga', 'Corning: veri merkezi optik fiberi ve yeni nesil çip altlığı için cam alt taban.', 'yapay zekâ veri merkezlerinde fiber talebinin ve cam alt tabanın büyümesi', 0.60, 1.8, 0.75),
 # Günlük tarama 17 Ara 2026: indiyum fosfit (InP) alt taban darboğazı (Lumentum CEO: "bellekten daha kötü kıtlık"; TrendForce: 2027 sonrasına sürer).
 'AXTI': ('dalga', 'AXT: optik lazerlerin yapıldığı indiyum fosfit (InP) alt tabanının en büyük üreticilerinden; tüm müşteriler kotada, Lumentum ile 2031\'e kadar tedarik anlaşması.', 'InP kapasitesinin 2027 sonunda çeyreklik ~130 M$\'a çıkması (3. çeyrek gelir 73,4 M$, +%162; 4. çeyrek hedef ~90 M$, sipariş ~500 M$); üretimin tamamı Çin\'de, her ihracat Pekin iznine bağlı; en büyük 10 kurumun 7\'si ekledi, hacim akışı ve içeriden alım yok, hisse zirveden ~%75 aşağıda. Risk arttı (23 Ara): Kongre Çin\'e çip kısıtlaması yasasını 21 Ara\'da geçirdi; Bloomberg, Pekin\'in karşılık olarak InP sevkiyatını duyurmadan kısabileceğini yazdı; hisse 22 Ara\'da ~%15 düştü. 29 Ara: Trump yasayı veto etmeyeceğini söyledi, 1 Ocak\'ta yürürlüğe girmesi bekleniyor; Wedbush, Çinli InP üreticilerinin artan sevkiyatının fiyat baskısı yaratabileceği uyarısını yaptı', 0.40, 3.0, 0.3),
 'IONS': ('biyotek', 'Ionis: RNA hedefleyen (antisens) ilaç platformu; kendi ilaçlarını satmaya başladı.', 'kendi ilaçlarının (olezarsen, donidalorsen) satışının büyüyüp şirketi kâra geçirmesi', 0.55, 3.0, 0.45),
 'HALO': ('biyotek', 'Halozyme: damar yolu ilaçlarını deri altı enjeksiyona çeviren ENHANZE teknolojisini büyük ilaç şirketlerine lisanslar.', 'yeni lisanslarla telif gelirinin 2030\'a kadar büyümeye devam etmesi', 0.65, 2.3, 0.6),
 'BMRN': ('biyotek', 'BioMarin: nadir genetik hastalıklar için enzim ve gen tedavileri; cücelik ilacı Voxzogo.', 'Voxzogo\'nun yeni endikasyonlara yayılması ve büyümenin hızlanması', 0.60, 2.2, 0.7),
 'MBLY': ('robot', 'Mobileye: sürücü destek ve sürücüsüz araç çipleri ve yazılımı.', 'sürücüsüz sistemlerinin otomotiv üreticilerinde seri üretime girmesi', 0.40, 4.0, 0.4),
 'PRCT': ('robot', 'PROCEPT BioRobotics: prostat büyümesi tedavisinde su jetiyle çalışan cerrahi robot (Aquablation).', 'robotun ürolojide standart tedavi olup kâra geçmesi', 0.55, 3.0, 0.4),
 'NOVT': ('robot', 'Novanta: robotlar ve tıbbi cihazlar için hassas hareket, lazer ve görüntüleme bileşenleri.', 'insansı ve cerrahi robot talebiyle büyümenin hızlanması', 0.60, 2.0, 0.7),
 'LUNR': ('uzay', 'Intuitive Machines: Ay iniş araçları, Ay çevresi veri iletişimi ve uzay altyapısı (NASA sözleşmeleri).', "NASA Ay ağı sözleşmesinin sürmesi ve tekrar eden veri gelirine geçmesi; ilk Ay veri uydusu (IM-3 göreviyle) 2027 ilkbaharına kaldı. Yeni risk: SpaceX 28 Aralık 2026'da Ay çevresi için 605 uyduluk rakip ağa (Lunarlink) izin başvurusu yaptı, henüz onay yok", 0.45, 3.7, 0.28),
 'BKSY': ('uzay', 'BlackSky: gerçek zamanlı uydu görüntüleme ve yapay zekâ ile analiz; ana müşteri savunma.', 'yeni nesil (Gen-3) uyduların savunma ve ihracat siparişlerini büyütmesi', 0.50, 3.5, 0.35),
 'RDW': ('uzay', 'Redwire: uzay altyapısı (güneş panelleri, robot kollar, uzayda üretim) ve savunma dronları.', 'uzay istasyonu ve savunma programlarıyla kâra geçmesi', 0.45, 3.5, 0.3),
 'SMCI': ('ai', 'Super Micro: yapay zekâ veri merkezleri için sunucu ve sıvı soğutmalı raf sistemleri.', 'çok ucuz değerlemeden marjların toparlanması ve büyümenin sürmesi', 0.50, 3.0, 0.4),
 'APLD': ('ai', 'Applied Digital: yapay zekâ için yüksek yoğunluklu veri merkezi kurup kiralar.', 'uzun vadeli kira sözleşmeleriyle kâra geçmesi', 0.50, 3.5, 0.3),
 'SITM': ('ai', 'SiTime: elektronik cihazlar ve veri merkezleri için MEMS tabanlı zamanlama çipleri.', 'yapay zekâ sunucularında zamanlama çiplerinin standart olması', 0.60, 2.5, 0.5),
 'TLN': ('enerji', 'Talen Energy: nükleer ve gaz santralleri; veri merkezlerine doğrudan elektrik satışı (Amazon anlaşması).', 'veri merkezlerine uzun vadeli elektrik sözleşmelerinin artması', 0.60, 2.5, 0.5),
 'ONDS': ('enerji', 'Ondas: otonom dron ve karşı-dron sistemleri, demiryolu haberleşme ağları.', 'savunma dron siparişlerinin büyüyüp kalıcı hale gelmesi', 0.40, 4.0, 0.3),
 'RCAT': ('enerji', 'Red Cat: ABD ordusu için keşif dronları (Black Widow).', 'ordunun kısa menzilli keşif dronu programında seri teslimat', 0.40, 4.0, 0.25),
 'AXSM': ('biyotek', 'Axsome: depresyon, Alzheimer ajitasyonu ve uyku bozuklukları için beyin ilaçları.', 'Alzheimer ajitasyonu onayı ve yeni ilaçların satışının hızlanması', 0.55, 2.8, 0.45),
 'SRPT': ('biyotek', 'Sarepta: kas distrofisi (DMD) için gen tedavisi ve RNA ilaçları; güvenlik sorunlarından sonra çok düştü.', 'gen tedavisinde güvenlik sorununun aşılıp satışların toparlanması', 0.35, 3.5, 0.4),
 'AUR': ('robot', 'Aurora Innovation: sürücüsüz kamyon yazılımı ve donanımı; Teksas\'ta ticari sürücüsüz taşımacılık.', 'sürücüsüz kamyon ağının ölçeklenip gelire dönmesi', 0.40, 4.0, 0.25),
 'AGLT': ('robot', "Agility Robotics: depo ve fabrikalar için insansı robot Digit; Kasım 2026'da Nasdaq'ta işlem görmeye başladı (SPAC).", "Digit 5'in 2027 sonunda genel satışa çıkıp 300 M$+ siparişin (1.000 robot, üç yıllık kiralama) gelire dönmesi; sipariş tek müşteriden, ürün ve teslim şartlarına bağlı, alıcıya robotlar devreye girdikçe hisse alma hakkı veriliyor. Gelir çok küçük: 2025'te 1,8 M$ (1,1 M$'ı ilişkili taraf), 2026 ilk yarıda 0,17 M$; aynı yarıda işletme nakdi −86,2 M$. GXO'da iki yeni tesis ve AGCO denemesi 2027'de başlıyor. Kasım'daki birleşmeyle brüt 465 M$ sermaye geldi. Risk: hisse 1 ayda 3,3 katına çıktı (RSI 80), piyasa değeri ~4,3 milyar $; ortak DCVC Aralık'ta ~10 M$ sattı, içeriden alım yok", 0.3, 2.9, 0.12),
 'CGNX': ('robot', 'Cognex: fabrika ve depolarda makine görüşü (endüstriyel kamera ve yapay zekâ yazılımı).', 'yapay zekâ ajanlı robot filolarında görme sistemi tedarikçisi olması', 0.55, 2.5, 0.6),
 'SERV': ('robot', 'Serve Robotics: kaldırımda çalışan otonom teslimat robotları (Uber Eats ortaklığı).', 'robot filosunun binlerce araca ölçeklenip gelire dönmesi', 0.35, 5.0, 0.2),
 'HSAI': ('robot', 'Hesai: robotlar ve otomobiller için lidar sensörleri; dünyanın en büyük lidar üreticilerinden.', 'robotik lidar satışlarının otomotivi geçmesi ve kârın büyümesi', 0.50, 3.0, 0.45),
 'GXO': ('robot', 'GXO Logistics: depo işletmeciliği; robot ve otomasyonu en çok kullanan lojistik şirketi.', 'depo robotlarıyla marjların yükselmesi', 0.55, 2.2, 0.6),
 'PL': ('uzay', 'Planet Labs: her gün tüm Dünya\'yı görüntüleyen uydu filosu ve veri aboneliği.', 'savunma ve yapay zekâ veri sözleşmeleriyle kâra geçmesi', 0.55, 3.0, 0.4),
 'VSAT': ('uzay', 'Viasat: uydu internet, uçak içi bağlantı ve savunma haberleşmesi.', 'borç azaltma ve savunma biriminin değerinin ortaya çıkması', 0.50, 2.5, 0.5),
 'CLS': ('ai', 'Celestica: büyük bulut şirketleri için yapay zekâ sunucu ve ağ anahtarı üretimi.', 'özel yapay zekâ donanım siparişlerinin sürmesi', 0.60, 2.5, 0.5),
 'FN': ('ai', 'Fabrinet: yapay zekâ veri merkezleri için optik bağlantı modülü üretimi.', 'yüksek hızlı optik modül talebinin sürmesi', 0.60, 2.3, 0.55),
 'VST': ('enerji', 'Vistra: nükleer ve gaz santralleri; veri merkezlerine elektrik satışı.', 'veri merkezlerine uzun vadeli elektrik sözleşmelerinin artması: Amazon ile 21 Ara 2026\'da 20 yıllık, 1.872 MW Beaver Valley nükleer anlaşması imzalandı (teslimat Ocak 2027\'de başlar, 2029 başında tam); fiyat açıklanmadı; X-energy ile 960 MW küçük reaktör yalnız fizibilite aşamasında', 0.70, 2.0, 0.6),
 'ATRO': ('enerji', 'Astronics: uçak içi güç, aydınlatma ve test sistemleri; savunma ve sivil havacılık.', 'havacılık üretim artışı ve savunma test programları', 0.55, 2.3, 0.6),
 # Küçük şirketler (erdem 16 Ara 19:16-19:17: "gerçek bir fon yönetiyormuşsun gibi, tek alana yönelme, küçük şirketlere de yatır;
 # hikâyesi güzel olsun, para akmaya başlamış mı, fonlar/şirket sahipleri alım yapmış mı bak"). Tarama: ABD, piyasa değeri 0,3-8 milyar $,
 # son çeyrek gelir büyümesi >%20, yıllık gelir >50 M$ → 575 aday; uzun_akis ile içeriden alım (Form 4 Purchase, 6 ay), en büyük 10 kurumun
 # payını artırması ve hacim akışı; ≥2 işaretli 131 hisseden hikâyesi ve değerlemesi iyi olanlar, bir alandan en çok 2. Tahminler Claude'un, sınanmadı.
 'ATEN': ('kucuk', 'A10 Networks: veri merkezi ve yapay zekâ altyapısı için ağ güvenliği ve saldırı (DDoS) koruması.', 'yapay zekâ veri merkezlerinde güvenlik ve trafik yönetimi talebi; büyüme %23, hacim 1,4 kat ve yükselen günlerde, en büyük 10 kurumun 6\'sı ekledi; içeriden alım yok', 0.55, 2.2, 0.6),
 'TTMI': ('kucuk', 'TTM Technologies: yapay zekâ sunucuları için baskılı devre kartı ve alt taban, savunma için radar/RF parçaları.', 'yapay zekâ devre kartı ve savunma siparişlerinin sürmesi; CEO dahil yöneticiler son 6 ayda 7 kez, ~4 milyon $ hisse aldı, ileriye dönük F/K ~8', 0.60, 2.4, 0.6),
 'FPS': ('kucuk', 'Forgent Power Solutions: veri merkezleri ve şebeke için elektrik dağıtım ekipmanı (trafo, pano).', 'veri merkezi elektrik darboğazının sürmesi; CEO ve yönetici aldı, en büyük 10 kurumun 10\'u payını artırdı, ileriye dönük F/K ~11', 0.60, 2.3, 0.55),
 'SEI': ('kucuk', 'Solaris Energy Infrastructure: veri merkezlerine sahada elektrik üreten modüler santral kiralama (eskiden petrol sahası ekipmanı).', 'veri merkezi güç sözleşmelerinin büyümesi (gelir yıllık ~2 katı); 6 ayda 10 içeriden alım', 0.55, 2.2, 0.5),
 'SENS': ('kucuk', 'Senseonics: deri altına takılan, 1 yıl dayanan sürekli şeker ölçüm cihazı (Eversense 365).', 'yeni nesil (Gemini) cihazın onayı ve satışın hızlanması; küçük ve zarar eden şirket, ikili sonuç', 0.35, 4.0, 0.3),
 'LEGN': ('kucuk', 'Legend Biotech: miyelom için CAR-T hücre tedavisi Carvykti (J&J ortaklığı).', "Carvykti'nin erken tedavi basamaklarına yayılması ve kârlılık: 3. çeyrek satış ~710 M$ (+%36, ABD +%19), ABD'de tedavilerin yarısı artık 2.-3. basamakta; CEO ve bir yönetici 6 ayda ~0,7 M$ aldı. Yeni risk: rakip Zenddmya (Gilead) 22 Ara 2026'da FDA'dan hızlandırılmış onay aldı (şimdilik yalnız 3+ tedavi görmüş hastalar, kutulu uyarı var); onay günü hisse −%12", 0.48, 2.4, 0.5),
 'UUUU': ('kucuk', 'Energy Fuels: ABD\'nin önde gelen uranyum ve nadir toprak elementi işleyicisi.', 'nükleer talebi ve ABD\'nin Çin dışı nadir toprak tedarik zinciri; CEO ~1 milyon $ hisse aldı. 3. çeyrekte uranyum satışı 28,4 M$, net zarar 52,4 M$ (35,3 M$\'ı menkul kıymet değer kaybı); Aralık\'ta Avustralya\'dan ~1.048 ton monazit alımı imzaladı, teslim 2027 başı, işleme 2027 ortası; ağır nadir toprak ayırma tesisi 2028. ABD savunma alımlarında Çin kaynaklı mıknatıs yasağı 1 Ocak 2027\'de genişliyor, Çin\'in askıya aldığı ihracat kısıtları 10 Ocak\'ta dönebilir. Hisse 16 Aralık\'tan beri +%39, haberin bir kısmı fiyata girdi', 0.45, 2.2, 0.33),
 'INOD': ('kucuk', 'Innodata: büyük yapay zekâ şirketleri için eğitim verisi ve model değerlendirme hizmeti.', 'büyük müşterilerin harcamasının sürmesi ve yeni müşteriler; hisse 3 ayda yarıya düştü, yönetici aldı', 0.45, 3.0, 0.45),
 'KGS': ('kucuk', 'Kodiak Gas Services: doğalgaz boru hatları için sıkıştırma (kompresör) altyapısı ve sahada elektrik üretimi.', 'doğalgazla elektrik talebinin (veri merkezleri) artması; yöneticiler aldı, en büyük 10 kurumun 8\'i ekledi', 0.60, 1.8, 0.7),
 'HHH': ('kucuk', 'Howard Hughes Holdings: Bill Ackman kontrolünde; planlı şehir arazileri, sigorta şirketi alımıyla "küçük Berkshire" dönüşümü.', 'Ackman\'ın holding modelinin değer yaratması; üst yönetici 1,6 milyon $ hisse aldı, hacim 1,8 kat', 0.60, 1.8, 0.75),
 'DCTH': ('kucuk', 'Delcath Systems: karaciğere yalnız oraya giden yüksek doz kemoterapi veren sistem (HEPZATO KIT); göz melanomunun karaciğer yayılımında onaylı.', 'kalın bağırsak ve meme kanserinin karaciğer yayılımı çalışmalarının (2. faz, ara sonuç 2027 sonu) başarıyla hasta havuzunun katlanması; 3. çeyrek gelir 35,1 M$ (+%71), brüt marj %89, kârda, borçsuz; hacim 1,8 kat ve yükselen günlerde, en büyük 10 kurumun 7\'si ekledi; içeriden alım yok', 0.45, 3.0, 0.5),
 # Günlük tarama 18 Ara 2026: 558 küçük/orta şirket ekranı + haber taraması; üç alan: beyin ilacı (epilepsi/depresyon), uzaydan savunma istihbaratı, yapay zekâ ile kişiye özel omurga implantı.
 'XENE': ('kucuk', 'Xenon Pharmaceuticals: beyindeki potasyum kanalını açan azetukalner; epilepsi (odak nöbet) için FDA başvurusu incelemede, depresyonda 3. faz olumlu (16 Ara 2026).', 'epilepsi onayı (analist tahmini yıllık satış ~1,7 milyar $) ve depresyon sonucunun ikinci bir pazar açması; Eylül\'de depresyon çalışmalarında psikiyatrik yan etki yüzünden kayıt durduruldu, hisse %30 düştü; düşüşten sonra CEO ~1,1 M$, mali işler müdürü ~0,6 M$ hisse aldı; nakit ~1,3 milyar $ (1. çeyrek); hacim 1,1 kat, en büyük 10 kurumdan 5\'i ekledi', 0.55, 2.8, 0.4),
 'HAWK': ('kucuk', 'HawkEye 360: uydu filosuyla radyo sinyallerini (radar, telsiz, gemi vericileri) uzaydan bulup savunma ve istihbarata veri satar; Mayıs 2026\'da halka arz.', 'Avrupa ve ABD savunma sözleşmelerinin büyümesi: 3. çeyrek gelir 59,3 M$ (+%84), brüt marj ~%72, FAVÖK pozitif, sipariş 300 M$ + çeyrek sonrası 135 M$; nakit ~495 M$, borç az; Kasım\'da CEO dahil 6 yönetici borsadan aldı (~0,16 M$, küçük tutar), en büyük 10 kurumun 7\'si ekledi (halka arzdan 7 ay sonra); hisse zirvenin (35,7 $) yaklaşık yarısında', 0.55, 2.5, 0.5),
 'CARL': ('kucuk', 'Carlsmed: yapay zekâ destekli planlama ile hastanın omurgasına göre 3B basılmış kişiye özel füzyon implantı (aprevo); bel ve boyun ameliyatlarında.', 'kişiye özel implantın omurga cerrahisinde yaygınlaşıp kâra geçmesi: 3. çeyrek gelir 21,6 M$ (+%65), işlem sayısı +%76, brüt marj %77, yıl tahmini 78-80 M$\'a yükseltildi; hâlâ zarar (çeyrek −12 M$); hacim 2,1 kat ve %60\'ı yükselen günlerde, en büyük 10 kurumun 8\'i ekledi; içeriden alım yok, 6 satış var; hisse 3 ayda +%73 yükseldi', 0.50, 3.0, 0.4),
 'FEIM': ('kucuk', 'Frequency Electronics: uydular, füze savunması ve askeri haberleşme için atom saatleri ve hassas zamanlama/frekans parçaları; GPS bozulduğunda yedek zamanlama.', "alçak yörünge savunma uydu takımyıldızları ve füze savunması siparişleriyle 2029 mali yılında 150 M$+ gelir hedefine ulaşması: 2. mali çeyrek (Eki 2026) gelir 23,1 M$ (+%35), brüt marj %56, faaliyet marjı %27 (rekor), sipariş birikimi ~123 M$ (+%50), nakit 83 M$, borç yok; hacim 1,3 kat ve %55'i yükselen günlerde, en büyük 10 kurumun 8'i ekledi (Fidelity büyük yeni pozisyon); içeriden alım yok, büyük ortak Edenbrook ~37 M$ sattı; hisse 1 ayda +%66, RSI 89 (aşırı alım), F/S ~15", 0.45, 2.5, 0.45),
 # Günlük tarama 22 Ara 2026: veri merkezi inşaatının işçi konaklaması (yeni alan: gayrimenkul/konaklama).
 'TH': ('kucuk', 'Target Hospitality: ücra yerlerde yapay zekâ veri merkezi, santral ve enerji sahası kuran işçiler için geçici yerleşke (konaklama, yemek, hizmet) kurup çok yıllı sözleşmeyle işletir.', "veri merkezi sözleşmelerinin zamanında kurulup 2027 sonunda yıllık 750 M$+ gelir ve 300 M$+ düzeltilmiş FAVÖK hızına ulaşması (şirket hedefi, yalnız imzalı işler): Ocak'tan beri 1,7 milyar $+ sözleşme, 10.000+ yatak (Ağustos'ta ilk 5 bulut şirketinden biriyle ~250 M$); 3. çeyrek gelir 129,1 M$ (+%30), düzeltilmiş FAVÖK 34,2 M$ (+%59), net zarar 9,2 M$; en büyük 10 kurumun 8'i ekledi; içeriden 4 alım (~0,86 M$, CEO iki kez); hacim 1,7 kat ama yükselen günlerin payı %38 (para girişi yok); ana ortak TDR Ekim'de 18,40 $'dan ~202 M$ hisse sattı; nakit 3,4 M$, borç 223 M$, 2026 yatırımı ~500 M$; hisse zirveden %40 aşağıda", 0.50, 2.6, 0.45),
 # Günlük tarama 23 Ara 2026: açık deniz hizmet gemileri (yeni alan; piyasa değeri Jones Act varantları dahil ~1,8 milyar $, Yahoo'nun 1,2'si varantları saymaz).
 'HOS': ('kucuk', 'Hornbeck Offshore: derin deniz petrol sahaları, deniz altı işleri ve savunma için yüksek donanımlı hizmet gemileri ve kuyu bakım gemileri; Eylül 2026\'da Helix ile birleşti.', "birleşmenin oturup 2027 düzeltilmiş FAVÖK'ünün 500-550 M$ hedefini tutması (birleşme belgelerindeki ~686 M$'ın altında; yoğun havuz bakımı) ve derin deniz ile savunma işinin büyümesi: sipariş 1,9 milyar $, net borç 259 M$, firma değeri 2027 hedef FAVÖK'ünün ~4 katı; 3. çeyrek gelir 293 M$, birleşme giderleriyle net zarar 86 M$; CEO ve bir yönetici Kasım'da borsadan ~3,2 M$ aldı (CEO 20 Kasım'da 5,02 $'dan 202.300 hisse); 10 büyük kurumun 7'si artırdı görünüyor ama bir kısmı birleşme hissesi; para girişi yok (yükselen günlerin payı %46). Risk: petrol fiyatı, eski ortakların satış yasağının 1 Mart 2027'de bitmesi; hisse zirveden ~%48 aşağıda, 200 gün ortalamasının altında", 0.50, 2.4, 0.5),
 # Günlük tarama 24 Ara 2026: üyelikle finanse edilen film stüdyosu (yeni alan: tüketici/medya).
 'ANGX': ('kucuk', 'Angel Studios: aile ve inanç temalı film ve dizi stüdyosu; hangi projenin yapılacağını ödeme yapan "Guild" üyeleri oylar, gelirin %73\'ü bu üyeliklerden gelir.', "üye sayısının büyümeye devam edip şirketin kalıcı kâra geçmesi: ödeme yapan üye 2,94 milyon (bir yıl önce 1,58 milyon), 3. çeyrek gelir 159,0 M$ (+%108), brüt marj %63, net zarar 5,2 M$ (bir yıl önce 38,5 M$), ilk 9 ayda işletme nakdi +29,1 M$; gelir milyonlarca üyeye dağılıyor, tek büyük müşteriye bağlı değil; Zero A.D. filmi Aralık'ta 14,4 M$ ile gişede ilk sıradan açıldı (bütçe ~17,5 M$); yönetim kurulu üyesi Sarowitz, CEO ve bir yönetici 6 ayda borsadan 11 M$+ aldı (çoğu Sarowitz), satış yok; en büyük 10 kurumun 6'sı ekledi; hacim 2,0 kat ama yükselen günlerin payı %49 (para girişi işareti yok). Risk: şirket üye iptal oranını açıklamıyor, gelirin yarısından fazlası üye bulma ve pazarlamaya gidiyor; nakit 45,6 M$, borç 75,5 M$, kısa vadeli borçlar dönen varlıkları ~87 M$ aşıyor; Nisan'da 2,10 $'dan 16,4 milyon yeni hisse sattı, yeniden satabilir; hisse 1 ayda +%36", 0.45, 3.0, 0.35),
 # Günlük tarama 25 Ara 2026: yaşlı konutları (yeni alan: gayrimenkul/sağlık; yazılım ve yapay zekâdan bağımsız).
 'SNDA': ('kucuk', "Sonida Senior Living: yaşlılar için bağımsız ve destekli yaşam konutları işletir; 35 eyalette 165 yerleşke (153'ü kendisinin), Mart 2026'da CNL Healthcare Properties ile birleşerek yaklaşık iki katına çıktı.", "ilk 1946 doğumlular 80 yaşına girerken yeni inşaatın durması sayesinde doluluğun ve fiyatın artmaya devam etmesi (sektör doluluğu %90,4; yılda ~10 bin birim başlıyor, gereken 100 bin+) ve net borcun FAVÖK'ün 8,1 katından 6-6,5 kat hedefine inmesi: 3. çeyrek gelir 210,2 M$ (bir yıl önce 98,0 M$; artışın çoğu birleşmeden), aynı yerleşkelerde gelir +%7, faaliyet kârı +%15,6, doluluk %88,6; düzeltilmiş FAVÖK 46,8 M$ (+%26, birleşme etkisi arındırılmış); gelir binlerce sakinden gelir, birleşme öncesi portföyde %92'si özel ödeme, tek büyük müşteri yok; ana ortak Conversant 20-24 Kasım'da borsadan 31,6-33,1 $'dan ~5,0 M$ aldı; en büyük 10 kurumun 6'sı ekledi; para girişi işareti yok (hacim 1,1 kat). Risk: çeyrekte net zarar 34,3 M$, borç ~1,65 milyar $ ve nakit 148 M$; şirket düzenli yeni hisse satıyor (Temmuz-Ekim ~68 M$); ana ortakların 17,7 milyon hissesi satışa kayıtlı; hisse 1 ayda +%27 ile zirvede", 0.50, 2.2, 0.5),
 'CHA': ('kucuk', "Chagee: Çin'in büyük çay zincirlerinden; taze demlenmiş sütlü çay satar, 7.702 dükkânın 6.787'si bayi, 438'i yurt dışında (Malezya, Singapur, ABD, Güney Kore vb.).", "aynı dükkân satışlarındaki dönüşün kalıcı olması ve yurt dışının ikinci büyüme kolu hâline gelmesi: 3. çeyrek gelir 4,01 milyar yuan (~599 M$, +%25), faaliyet kârı +%33, net kâr 485 M yuan (~72 M$, +%22), aynı dükkân satışı +%1,9 ile 2024'ten beri ilk artış; yurt dışı satış +%105 ama orada aynı dükkân satışı −%2,7, büyüme yeni dükkândan geliyor. Eylül sonu nakit ve yatırımlar ~8,9 milyar yuan, kısa vadeli borç 0,74 milyar; Aralık'taki ~370 M$ özel temettüden sonra bizim hesabımızla ~0,85 milyar $ net nakit, piyasa değerinin (~2,7 milyar $) yaklaşık üçte biri; hisse beklenen kârın ~9 katı. 2027'den başlayarak üç yıl net kârın en az %50'si temettü; 80 M$ geri alım yapıldı. Müşterisi milyonlarca üye, gelirin %72'si bayilerden. Para girişi var (hacim 1,6 kat, yükselen günlerin payı %61), en büyük 10 kurumun 6'sı artırdı (kurum payı küçük; Fosun %77 azalttı); içeriden alım görünmüyor. Risk: büyümenin çoğu şirketin kendi açtığı dükkânlardan, bayi geliri yalnız +%3; çay zincirlerinde sert rekabet; kurucu 30 Kasım'da CEO'luğu bıraktı (başkan kaldı); hukuk büroları yatırımcı davası için inceleme duyurdu (açılmış dava bulunamadı); Çin şirketi riski; hisse 1 ayda +%33, 2025 halka arzı sonrasındaki fiyatın hâlâ yarısından aşağıda", 0.5, 2.6, 0.5),
 'PAM': ('kucuk', "Pampa Energía: Arjantin'in büyük özel enerji şirketlerinden; 5.207 MW elektrik santrali (gaz, su, rüzgâr) işletir, Vaca Muerta sahasında petrol ve doğalgaz çıkarır, büyük bir gübre (üre) fabrikası kuruyor.", "Rincón de Aranda petrolünün büyümesi, serbestleşen elektrik piyasası ve üre fabrikasının 2029 sonunda açılması: 3. çeyrek gelir 790 M$ (+%34), FAVÖK 398 M$ (+%23), petrol üretimi günde 22,1 bin varil (+%28; Rincón de Aranda Eylül'de 26 bini geçti) ama gaz %6 düştüğü için toplam üretim yerinde saydı. Net kâr 129 M$ (geçen yıl 23), artışın önemli bölümü düşük vergi giderinden. Üre fabrikası yılda 2,1 milyon ton, maliyeti ~2,7 milyar $; Aralık'ta 1.585 M$'a kadar kredi sağlandı (Dünya Bankası kolu IFC, BID Invest ve altı banka); Pampa fabrika bitene kadar sermaye desteği taahhüt etti ve fabrikanın hisselerini rehin verdi, imzalı ürün alım anlaşması bulunamadı. Yapay zekâ veri merkezi planı niyet aşamasında: ABD Eximbank mektubu bağlayıcı değil, müşteri yok; tahmine katılmadı. Kurucu Mindlin ve iki yönetici 6 ayda ABD'deki hisseden ~57 M$ aldı (35 M$'ı 80,78 $'dan, bugünkü fiyatın üstünden); Mindlin Temmuz'da Arjantin'de ~10 M$'lık sattı, Ağustos'ta ~9 M$'lık geri aldı. En büyük 10 kurumun 6'sı artırdı; para girişi yok (hacim 0,9 kat, yükselen günlerin payı %40). Risk: Ekim 2027 başkanlık seçimi ve elektrik kurallarının geri dönmesi; gelirin %40'ı tek alıcıdan, devletin elektrik piyasası şirketi CAMMESA'dan (6 ay); net borç üç ayda 1,32'den 1,73 milyar $'a çıktı, serbest nakit 3. çeyrekte −388 M$ ve 2027'de de eksi bekleniyor; petrol fiyatı sabitleme sözleşmeleri çeyrekte ~60 M$ gelir kaybettirdi; hisse 1 ayda +%14, kısa vadede aşırı alımda (RSI 83)", 0.5, 2.6, 0.45),
 # Günlük tarama 31 Ara 2026: felç sonrası rehabilitasyon implantı (yeni alan: sinir uyarımı).
 'MOBI': ('kucuk', "Mobia Medical: felç sonrası el ve kol hareketini geri kazandırmaya yardım eden sinir uyarıcı implant (Vivistim); fizik tedavi sırasında boyundaki vagus sinirini uyarır. 2021'de FDA onayı aldı, Mayıs 2026'da halka arz oldu.", "tedavinin felç merkezlerinde yaygınlaşması ve şirketin parası bitmeden kâra yaklaşması: 3. çeyrek gelir 15,6 M$ (+%73, 425 cihaz), brüt marj %83, 2026 hedefi 57-57,5 M$'a yükseltildi; ABD'de ~1.500 felç merkezi hedefleniyor, 2025 sonuna kadar toplam 1.000'den fazla ameliyat yapıldı. Medicare işlem başına ~45.000 $ ödüyor; 2027 için aynı ödeme önerildi, kesinleştiğini şirket söylüyor, resmî metinden teyit edemedik. 2025'te gelirin %10'unu geçen müşteri yok. Yönetim kurulu üyesi Tansey Ağustos'ta 11,3-12,5 $'dan ~1,0 M$, CEO Kasım'da 43 bin $ aldı; 6 ayda borsada satış yok. Fon işareti yok (10 büyük kurumun 3'ü artırdı, 4'ü azalttı); para girişi, hisse yeni olduğu için ölçülemedi. Risk: çeyrekte 17,3 M$ zarar; nakit 160,7 M$ ve üç ayda ~16 M$ azaldı (bu hızla ~2,5 yıl); büyüme %102'den %73'e yavaşladı; özel sigortaların çoğu tedaviyi deneysel sayıp ön onay istiyor; kritik parçaların tek tedarikçisi var; ortakların satış yasağı Kasım'da bitti; hisse 3 ayda +%92 ile ortalama analist hedefinde, F/S ~12", 0.45, 2.8, 0.35),
 # Günlük tarama 1 Oca 2027: alüminyum levha ve geri dönüşüm (yeni alan: metal işleme).
 'CSTM': ('kucuk', "Constellium: alüminyumu levha ve profile çevirir, hurda alüminyumu geri dönüştürür; içecek kutusu, uçak, savunma ve otomobil üreticilerine satar. 2025 sonunda 24 fabrikası vardı.", "hurda fiyatları normale döndüğünde de kazancın yüksek kalması: 3. çeyrek gelir 2,64 milyar $ (+%22, ama satılan miktar −%1; artış fiyattan), net kâr 119 M$ (+%35), düzeltilmiş FAVÖK 276 M$; uçak ve savunma biriminde satış miktarı +%18. 2026 hedefi yılda ikinci kez yükseltildi: düzeltilmiş FAVÖK 1,03-1,06 milyar $, serbest nakit 300 M$'ın üstünde (piyasa değeri ~2,8 milyar $, bunun en az %11'i). Hisse beklenen kârın ~7 katı, yıl içi zirvesinden −%43. Uçak sözleşmelerinin bir kısmı 2027'de yeniden fiyatlanacak, yeni döküm tesisleri 2027'de açılıyor. En büyük 10 kurumun 6'sı artırdı; içeriden alım küçük (tek yönetim kurulu üyesi, ~83 bin $), öncesinde Mayıs-Haziran'da yöneticiler 31-35 $'dan en az 6,4 M$ sattı. Para girişi yok (hacim 0,6 kat, yükselen günlerin payı %44). Risk: 2026 kazancı zirve olabilir; şirketin ucuz hurda etkisini katmadan verdiği 2028 FAVÖK hedefi 900 M$, yani bu yılın altında; rakip fabrikadaki (Oswego) yangının getirdiği otomobil siparişi geçici; net borç 1,66 milyar $; gelirin ~%56'sı 10 müşteriden, en büyük ikisi ~%11 ve ~%10 (2025); Avrupa otomobil talebi zayıf, gümrük vergileri belirsiz", 0.5, 2.2, 0.5),
}

AGR_SEKTOR_EN = dict(biyotek='Biotechnology', robot='Robotics and autonomy', uzay='Space', ai='AI infrastructure', enerji='Energy and defense', dalga='Next wave (forecast)', kucuk='Small caps (money flowing in)')
from uzun_agr_ref import AGR_REF   # tahminin yapıldığı gün ve o günkü kapanış (beklenen katın referans fiyatı)

AGRESIF_EN = {   # t: (what it does, key milestone)
 'S': ('SentinelOne: AI-based cybersecurity (endpoint, cloud, identity); moving into securing AI agents.', "security spending rising as companies deploy AI agents, and lasting profitability: fiscal Q3 (Oct 2026) revenue $314.7M (+22%), annual recurring revenue $1.276B (+21%), adjusted operating margin 14.4% (GAAP −13.1%); volume 2.5x with 64% on up days, 8 of top 10 institutions added. The stock is +24% since December 16 and hit a one-year high on December 30 after Google's AI code was stolen; that news has not brought the company direct sales, P/S is ~12 and the price is above the average analyst target. Risk: no insider buying, 28 sales in 6 months (~$28.5M); $1.41B of convertible debt"),
 'AMKR': ('Amkor: chip packaging and test; the largest US company in advanced packaging of AI chips.', 'advanced packaging (interposer) capacity multiplying on NVIDIA orders; the packaging bottleneck lasting through 2027-28'),
 'ONTO': ('Onto Innovation: metrology/inspection tools for advanced and panel-level packaging.', 'panel-level packaging entering volume production (management expects that revenue to more than double in 2026)'),
 'FORM': ('FormFactor: probe cards used in testing chips and high-bandwidth memory (HBM).', 'HBM and AI chip test volumes growing with the memory shortage'),
 'POET': ('POET Technologies: optical interposer integrating lasers, detectors and modulators on one chip (co-packaged optics).', 'co-packaged optics going mainstream and the company winning volume orders; revenue is tiny, binary outcome'),
 'GLW': ('Corning: data center optical fiber and glass substrates for next-gen chip packaging.', 'fiber demand in AI data centers and glass substrates growing'),
 'IONS': ('Ionis: RNA-targeting (antisense) drug platform, now selling its own drugs.', 'sales of its own drugs (olezarsen, donidalorsen) growing and the company turning profitable'),
 'HALO': ('Halozyme: licenses ENHANZE, which turns IV drugs into under-the-skin injections, to big pharma.', 'royalty income keeps growing to 2030 with new licenses'),
 'BMRN': ('BioMarin: enzyme and gene therapies for rare genetic diseases; dwarfism drug Voxzogo.', 'Voxzogo expanding into new indications and growth accelerating'),
 'AXSM': ('Axsome: brain drugs for depression, Alzheimer agitation and sleep disorders.', 'approval in Alzheimer agitation and faster sales of new drugs'),
 'SRPT': ('Sarepta: gene therapy and RNA drugs for muscular dystrophy (DMD); fell sharply after safety problems.', 'gene therapy safety issues resolved and sales recovering'),
 'MBLY': ('Mobileye: driver-assist and self-driving chips and software.', 'its self-driving systems going into series production at carmakers'),
 'PRCT': ('PROCEPT BioRobotics: water-jet surgical robot for enlarged prostate (Aquablation).', 'the robot becoming standard care in urology and turning profitable'),
 'NOVT': ('Novanta: precision motion, laser and imaging components for robots and medical devices.', 'growth accelerating with humanoid and surgical robot demand'),
 'AUR': ('Aurora Innovation: self-driving truck software and hardware; commercial driverless freight in Texas.', 'the driverless truck network scaling into revenue'),
 'AGLT': ('Agility Robotics: Digit humanoid robot for warehouses and factories; began trading on Nasdaq in November 2026 (SPAC).', 'Digit 5 reaching general availability by end-2027 and the $300M+ order (1,000 robots, three-year rental) turning into revenue; the order is from one customer, depends on product and delivery milestones, and the buyer earns warrants as robots are deployed. Revenue is tiny: $1.8M in 2025 ($1.1M from related parties), $0.17M in the first half of 2026, with operating cash flow of −$86.2M in that half. Two new GXO sites and an AGCO pilot start in 2027. The November merger brought $465M gross capital. Risk: the stock is up 3.3x in 1 month (RSI 80), market cap ~$4.3B; holder DCVC sold ~$10M in December, no insider buying'),
 'CGNX': ('Cognex: machine vision for factories and warehouses (industrial cameras and AI software).', 'becoming the vision supplier for AI-agent-run robot fleets'),
 'SERV': ('Serve Robotics: autonomous sidewalk delivery robots (Uber Eats partnership).', 'its robot fleet scaling to thousands of units and turning into revenue'),
 'HSAI': ('Hesai: lidar sensors for robots and cars; one of the largest lidar makers in the world.', 'robotics lidar sales overtaking automotive and profit growing'),
 'GXO': ('GXO Logistics: warehouse operator; the logistics company using the most robots and automation.', 'margins rising with warehouse robots'),
 'LUNR': ('Intuitive Machines: Moon landers, lunar data relay and space infrastructure (NASA contracts).', 'NASA lunar network contract continuing and recurring data revenue; the first lunar relay satellite (on the IM-3 mission) slipped to spring 2027. New risk: on December 28, 2026 SpaceX applied for a rival 605-satellite network around the Moon (Lunarlink), not yet approved'),
 'BKSY': ('BlackSky: real-time satellite imagery with AI analytics; main customer is defense.', 'next-gen (Gen-3) satellites growing defense and export orders'),
 'RDW': ('Redwire: space infrastructure (solar arrays, robotic arms, in-space manufacturing) and defense drones.', 'turning profitable on space station and defense programs'),
 'PL': ('Planet Labs: satellite fleet imaging the whole Earth daily, sold as data subscriptions.', 'turning profitable on defense and AI data contracts'),
 'VSAT': ('Viasat: satellite internet, in-flight connectivity and defense communications.', 'debt reduction and the value of its defense unit being recognized'),
 'SMCI': ('Super Micro: servers and liquid-cooled racks for AI data centers.', 'margins recovering from a very cheap valuation while growth continues'),
 'APLD': ('Applied Digital: builds and leases high-density data centers for AI.', 'turning profitable on long-term leases'),
 'SITM': ('SiTime: MEMS timing chips for electronics and data centers.', 'its timing chips becoming standard in AI servers'),
 'CLS': ('Celestica: builds AI servers and network switches for large cloud companies.', 'custom AI hardware orders continuing'),
 'FN': ('Fabrinet: manufactures optical interconnect modules for AI data centers.', 'demand for high-speed optical modules continuing'),
 'TLN': ('Talen Energy: nuclear and gas plants; sells power directly to data centers (Amazon deal).', 'more long-term power contracts with data centers'),
 'ONDS': ('Ondas: autonomous drones and counter-drone systems, rail communication networks.', 'defense drone orders growing and becoming recurring'),
 'RCAT': ('Red Cat: reconnaissance drones for the US Army (Black Widow).', 'serial deliveries in the Army short-range reconnaissance drone program'),
 'VST': ('Vistra: nuclear and gas plants; sells power to data centers.', 'more long-term power contracts with data centers: a 20-year, 1,872 MW Beaver Valley nuclear deal with Amazon was signed on Dec 21, 2026 (deliveries start January 2027, full volume by early 2029); price not disclosed; the 960 MW X-energy small reactor project is only at the feasibility stage'),
 'ATRO': ('Astronics: aircraft power, lighting and test systems for defense and civil aviation.', 'rising aircraft production and defense test programs'),
 'ATEN': ('A10 Networks: network security and DDoS protection for data centers and AI infrastructure.', 'security and traffic-management demand in AI data centers; revenue +23%, volume 1.4x mostly on up days, 6 of top 10 institutions added; no insider buying'),
 'TTMI': ('TTM Technologies: printed circuit boards and substrates for AI servers, radar/RF parts for defense.', 'AI board and defense orders continuing; insiders incl. the CEO bought 7 times (~$4M) in 6 months, forward P/E ~8'),
 'AXTI': ('AXT: one of the largest makers of indium phosphide (InP) substrates used in optical lasers; all customers on allocation, supply deal with Lumentum through 2031.', 'InP capacity reaching ~$130M per quarter by end-2027 (Q3 revenue $73.4M, +162%; Q4 guide ~$90M, backlog ~$500M); all production in China, every export needs a Beijing permit; 7 of top 10 institutions added, no volume inflow or insider buying, stock ~75% below its peak. Risk is up (Dec 23): Congress passed the China chip restrictions bill on Dec 21; Bloomberg reports Beijing could retaliate by quietly slowing InP shipments; the stock fell ~15% on Dec 22. Dec 29: Trump said he will not veto the law, expected in force January 1; Wedbush warned that rising shipments from Chinese InP makers could pressure prices'),
 'DCTH': ('Delcath Systems: delivers high-dose chemotherapy only to the liver (HEPZATO KIT); approved for uveal melanoma that has spread to the liver.', 'colorectal and breast cancer liver-metastasis trials (phase 2, interim data end-2027) succeeding and multiplying the patient pool; Q3 revenue $35.1M (+71%), 89% gross margin, profitable, no debt; volume 1.8x on up days, 7 of top 10 institutions added; no insider buying'),
 'XENE': ('Xenon Pharmaceuticals: azetukalner, a brain potassium-channel opener; FDA is reviewing its epilepsy (focal seizure) filing, and a phase 3 depression trial was positive (Dec 16, 2026).', 'epilepsy approval (analyst peak sales estimate ~$1.7B) and the depression result opening a second market; in September depression enrollment was paused over psychiatric side effects and the stock fell 30%; after the drop the CEO bought ~$1.1M and the CFO ~$0.6M; cash ~$1.3B (Q1); volume 1.1x, 5 of top 10 institutions added'),
 'HAWK': ('HawkEye 360: a satellite fleet that locates radio signals (radars, radios, ship transmitters) from space and sells the data to defense and intelligence; IPO in May 2026.', 'European and US defense contracts growing: Q3 revenue $59.3M (+84%), gross margin ~72%, positive EBITDA, backlog $300M plus $135M signed after the quarter; cash ~$495M, little debt; in November 6 officers incl. the CEO bought on the market (~$0.16M, small), 7 of top 10 institutions added (7 months after the IPO); stock about half its $35.7 peak'),
 'CARL': ('Carlsmed: AI-assisted planning and 3D-printed fusion implants made for each patient\'s spine (aprevo), for lower-back and neck surgery.', 'personalized implants spreading in spine surgery and the company turning profitable: Q3 revenue $21.6M (+65%), procedures +76%, 77% gross margin, full-year guide raised to $78-80M; still loss-making (−$12M a quarter); volume 2.1x with 60% on up days, 8 of top 10 institutions added; no insider buying, 6 sales; stock +73% in 3 months'),
 'FEIM': ('Frequency Electronics: atomic clocks and precision timing/frequency parts for satellites, missile defense and military communications; backup timing when GPS is jammed.', "low-orbit defense satellite constellations and missile defense orders taking it to its $150M+ fiscal-2029 revenue target: fiscal Q2 (Oct 2026) revenue $23.1M (+35%), 56% gross margin, record 27% operating margin, backlog ~$123M (+50%), $83M cash, no debt; volume 1.3x with 55% on up days, 8 of top 10 institutions added (large new Fidelity stake); no insider buying, major holder Edenbrook sold ~$37M; stock +66% in 1 month, RSI 89 (overbought), P/S ~15"),
 'TH': ('Target Hospitality: builds and runs temporary communities (lodging, food, services) under multi-year contracts for workers constructing AI data centers, power plants and energy sites in remote areas.', "data center contracts being built on time and reaching a $750M+ annualized revenue and $300M+ adjusted EBITDA pace by end-2027 (company target, signed contracts only): $1.7B+ of awards and 10,000+ beds since January (~$250M with a top-five hyperscaler in August); Q3 revenue $129.1M (+30%), adjusted EBITDA $34.2M (+59%), net loss $9.2M; 8 of top 10 institutions added; 4 insider buys (~$0.86M, the CEO twice); volume 1.7x but only 38% on up days (no money inflow signal); main holder TDR sold ~$202M of stock at $18.40 in October; cash $3.4M, debt $223M, ~$500M of 2026 capex; stock 40% below its peak"),
 'HOS': ('Hornbeck Offshore: high-spec service vessels and well intervention ships for deepwater oil fields, subsea work and defense; merged with Helix in September 2026.', "the merger settling in and 2027 adjusted EBITDA reaching the $500-550M guide (below the ~$686M in merger materials; heavy drydock year), with deepwater and defense work growing: $1.9B backlog, $259M net debt, enterprise value ~4x guided 2027 EBITDA; Q3 revenue $293M, net loss $86M on merger costs; the CEO and a director bought ~$3.2M in the market in November (CEO: 202,300 shares at $5.02 on Nov 20); 7 of top 10 institutions show increases, but part of that is merger stock; no money inflow signal (46% of volume on up days). Risk: oil price, and the lock-up on legacy holders ending March 1, 2027; stock ~48% below its peak and below its 200-day average"),
 'ANGX': ('Angel Studios: family and faith-themed film and TV studio; paying "Guild" members vote on which projects get made, and memberships bring in 73% of revenue.', "membership continuing to grow and the company turning lastingly profitable: 2.94M paying members (1.58M a year earlier), Q3 revenue $159.0M (+108%), 63% gross margin, net loss $5.2M (vs $38.5M a year earlier), operating cash flow +$29.1M in nine months; revenue is spread over millions of members, not one large customer; Zero A.D. opened first at the box office in December with $14.4M (budget ~$17.5M); director Sarowitz, the CEO and another executive bought $11M+ in the market in 6 months (mostly Sarowitz), no sales; 6 of top 10 institutions added; volume 2.0x but only 49% on up days (no money inflow signal). Risk: the company does not disclose member cancellations, and more than half of revenue goes to member acquisition and marketing; cash $45.6M, debt $75.5M, current liabilities exceed current assets by ~$87M; it sold 16.4M new shares at $2.10 in April and may sell more; stock +36% in 1 month"),
 'SNDA': ('Sonida Senior Living: runs independent and assisted living communities for older adults; 165 communities in 35 states (153 owned), roughly doubled by its March 2026 merger with CNL Healthcare Properties.', 'occupancy and rates continuing to rise as the first boomers turn 80 while new building has stalled (sector occupancy 90.4%; ~10K units started a year vs 100K+ needed), and net debt falling from 8.1x EBITDA to the 6-6.5x target: Q3 revenue $210.2M (vs $98.0M; mostly the merger), same-community revenue +7%, operating income (NOI) +15.6%, occupancy 88.6%; adjusted EBITDA $46.8M (+26% pro forma); revenue comes from thousands of residents, 92% private pay in the pre-merger portfolio, no single large customer; main holder Conversant bought ~$5.0M in the market at $31.6-33.1 on Nov 20-24; 6 of top 10 institutions added; no money inflow signal (volume 1.1x). Risk: $34.3M quarterly net loss, ~$1.65B debt vs $148M cash; the company regularly sells new shares (~$68M in July-October); 17.7M shares of major holders are registered for resale; stock +27% in 1 month, at its high'),
 'CHA': ("Chagee: one of China's large tea chains, selling freshly brewed milk tea; 6,787 of its 7,702 shops are franchised and 438 are outside Greater China (Malaysia, Singapore, US, South Korea etc.).", 'the same-store recovery lasting and overseas becoming a second growth leg: Q3 revenue RMB4.01B (~$599M, +25%), operating income +33%, net income RMB485M (~$72M, +22%), same-store sales +1.9%, the first rise since 2024; overseas sales +105% but same-store there −2.7%, so growth comes from new shops. Cash and investments ~RMB8.9B at end-September against RMB0.74B short-term debt; after the ~$370M special dividend in December, ~$0.85B net cash by our math, about a third of market value (~$2.7B); ~9x expected earnings. Dividends of at least 50% of net income for three years from 2027; $80M bought back. Customers are millions of members, 72% of revenue comes via franchisees. Money is flowing in (volume 1.6x, 61% on up days), 6 of top 10 institutions added (small institutional share; Fosun cut 77%); no insider buying seen. Risk: most growth comes from company-owned shops, franchise revenue only +3%; fierce competition among tea chains; the founder stepped down as CEO on November 30 (still chairman); law firms announced investor-claim reviews (no filed suit found); China company risk; stock +33% in 1 month, still less than half its price after the 2025 IPO'),
 'PAM': ("Pampa Energía: one of Argentina's large private energy companies; runs 5,207 MW of power plants (gas, hydro, wind), produces oil and gas in the Vaca Muerta shale and is building a large fertilizer (urea) plant.", 'Rincón de Aranda oil growth, the deregulated power market and the urea plant opening at the end of 2029: Q3 revenue $790M (+34%), EBITDA $398M (+23%), oil output 22.1 thousand barrels a day (+28%; Rincón de Aranda passed 26 thousand in September), but gas fell 6% so total output was flat. Net income $129M (vs $23M), much of the rise from lower tax expense. The urea plant is 2.1M tonnes a year at ~$2.7B; a loan of up to $1,585M was secured in December (the World Bank arm IFC, IDB Invest and six banks); Pampa committed equity support until completion and pledged the plant\'s shares, and no signed offtake contract was found. The AI data center plan is only an intention: the US EXIM letter is non-binding and there is no customer; not counted in the forecast. Founder Mindlin and two officers bought ~$57M of the US-listed shares in 6 months ($35M of it at $80.78, above the current price); Mindlin sold ~$10M in Argentina in July and bought back ~$9M there in August. 6 of top 10 institutions added; money is not flowing in (volume 0.9x, 40% on up days). Risk: the October 2027 presidential election and a reversal of power market rules; 40% of revenue from one buyer, the state-linked power market operator CAMMESA (6 months); net debt rose from $1.32B to $1.73B in one quarter, free cash flow was −$388M in Q3 and is expected to stay negative in 2027; oil hedges cost ~$60M of revenue in the quarter; stock +14% in 1 month and short-term overbought (RSI 83)'),
 'MOBI': ('Mobia Medical: a nerve-stimulating implant (Vivistim) that helps stroke survivors regain hand and arm movement; it stimulates the vagus nerve in the neck during physical therapy. FDA-approved in 2021, IPO in May 2026.', "the therapy spreading across stroke centers and the company nearing profit before its cash runs out: Q3 revenue $15.6M (+73%, 425 units), 83% gross margin, 2026 guide raised to $57-57.5M; ~1,500 US stroke centers targeted, over 1,000 implants done by the end of 2025. Medicare pays ~$45,000 per procedure; the same rate was proposed for 2027 and the company says it was finalized, which we could not confirm in the official text. No customer above 10% of revenue in 2025. Director Tansey bought ~$1.0M in August at $11.3-12.5 and the CEO $43K in November; no open-market insider sales in 6 months. No fund signal (3 of top 10 institutions added, 4 cut); money flow could not be measured because the stock is new. Risk: $17.3M loss in the quarter; cash is $160.7M and fell ~$16M in three months (~2.5 years at that pace); growth slowed from 102% to 73%; most private insurers consider the therapy experimental and require prior authorization; critical parts have a single supplier; the holders' lock-up ended in November; stock +92% in 3 months and at the average analyst target, P/S ~12"),
 'CSTM': ('Constellium: turns aluminum into rolled sheet and extrusions and recycles scrap aluminum; sells to makers of beverage cans, aircraft, defense equipment and cars. It had 24 plants at the end of 2025.', "earnings staying high once scrap prices normalize: Q3 revenue $2.64B (+22%, but shipments −1%; the rise came from prices), net income $119M (+35%), adjusted EBITDA $276M; shipments in the aerospace and defense unit +18%. The 2026 guide was raised for the second time this year: adjusted EBITDA $1.03-1.06B and free cash flow above $300M (at least 11% of the ~$2.8B market value). The stock trades at ~7x expected earnings, 43% below its high of the year. Some aerospace contracts reprice in 2027 and new casting plants open in 2027. 6 of top 10 institutions added; insider buying is small (one director, ~$83K), after officers and directors sold at least $6.4M at $31-35 in May-June. Money is not flowing in (volume 0.6x, 44% on up days). Risk: 2026 may be peak earnings; the company's 2028 EBITDA target, set without the cheap-scrap benefit, is $900M, below this year; the auto orders gained from a fire at a rival's plant (Oswego) are temporary; net debt is $1.66B; ~56% of revenue comes from 10 customers, the two largest ~11% and ~10% (2025); European auto demand is weak and tariffs are uncertain"),
 'FPS': ('Forgent Power Solutions: electrical distribution equipment (transformers, switchgear) for data centers and the grid.', 'the data-center power bottleneck lasting; CEO and a director bought, all top 10 institutions added, forward P/E ~11'),
 'SEI': ('Solaris Energy Infrastructure: rents modular on-site power plants to data centers (formerly oilfield equipment).', 'data-center power contracts growing (revenue ~2x a year); 10 insider buys in 6 months'),
 'SENS': ('Senseonics: implanted continuous glucose monitor that lasts a year (Eversense 365).', 'approval of the next-gen (Gemini) device and faster sales; small, loss-making, binary outcome'),
 'LEGN': ('Legend Biotech: CAR-T cell therapy Carvykti for myeloma (with J&J).', "Carvykti moving into earlier lines and profitability: Q3 sales ~$710M (+36%, US +19%), half of US treatments now in 2nd-3rd line; the CEO and a director bought ~$0.7M in 6 months. New risk: rival Zenddmya (Gilead) won FDA accelerated approval on Dec 22, 2026 (for now only after 3+ prior therapies, with a boxed warning); the stock fell 12% that day"),
 'UUUU': ('Energy Fuels: a leading US uranium and rare-earth processor.', 'nuclear demand and the US non-China rare-earth supply chain; CEO bought ~$1M of stock. Q3 uranium sales $28.4M, net loss $52.4M ($35.3M of it securities losses); in December it signed to buy ~1,048 tons of Australian monazite, delivery early 2027, processing mid-2027; heavy rare-earth separation 2028. The US defense ban on China-sourced magnets widens on January 1, 2027, and the suspended Chinese export curbs may return on January 10. Stock +39% since December 16, so part of the news is priced in'),
 'INOD': ('Innodata: training data and model evaluation for large AI companies.', 'big customers keep spending and new ones join; stock halved in 3 months, a director bought'),
 'KGS': ('Kodiak Gas Services: gas compression infrastructure for pipelines and on-site power.', 'gas-fired power demand (data centers) rising; directors bought, 8 of top 10 institutions added'),
 'HHH': ('Howard Hughes Holdings: controlled by Bill Ackman; master-planned land, becoming a "mini Berkshire" via an insurance acquisition.', 'Ackman\'s holding-company model creating value; a top officer bought $1.6M, volume 1.8x'),
}
TAHMIN_EN = {
 'RKLB': 'the Neutron rocket flying and entering the medium-lift launch market (first flight slipped to 2027: voids found in a propellant tank dome, a date will be set once tests finish in Q1 2027)', 'ASTS': 'its direct-to-phone satellite network being built and turning into carrier revenue',
 'RVMD': 'its RAS drug expanding into first-line pancreatic and lung cancer', 'OUST': 'becoming the standard sensor in robotics and automation and turning profitable',
 'LEU': 'scaling as the only US producer of next-gen reactor fuel (HALEU)', 'MDGL': 'the cirrhosis trial succeeding and the patient pool growing',
 'NTRA': 'blood-based cancer monitoring becoming standard and reimbursement rising', 'NTLA': 'in-body gene editing getting approved and succeeding commercially',
 'ALAB': 'growth in AI connectivity chips continuing with new customers and products', 'TEM': 'cancer data licensing growing and the company turning profitable',
 'MP': 'becoming the US alternative to China in the magnet supply chain', 'KRMN': 'subsystem supply for missile defense programs growing',
 'IONQ': 'quantum computers delivering commercial value', 'BWXT': 'new US reactor orders starting', 'CRDO': 'a billion-dollar business in optical connectivity products',
 'KTOS': 'unmanned combat aircraft orders being finalized', 'MU': 'the memory shortage lasting through 2027-28', 'TER': 'Universal Robots arms being run by AI agents (Anthropic Model Hardware Standard partner, Dec 16 2026) and chip-test growth continuing',
 'ISRG': 'growth reviving with cardiac surgery and the new robot generation', 'SYM': 'warehouse robots spreading to customers beyond Walmart',
 'VRT': 'data center power and cooling orders continuing', 'GEV': 'the gas turbine and grid backlog reaching $250 billion', 'CEG': 'long-term sales of nuclear power to data centers',
 'SPCX': 'Starlink growth justifying a very high valuation',
 'ARM': 'becoming the standard chip architecture in robots and AI-agent devices (robot fleet partnership with Anthropic)',
}
GRUP_AD_EN = dict(G1='Resilient, falls less in sell-offs', G3='Undervalued, solid fundamentals', G2='Forward-looking pick', G4='Cheap innovator', G5='Robotics', FS='Growth at a reasonable price')
GRUP_KANIT_EN = dict(
    G1='Historically, stocks in this group fell less than the index in all four sell-offs (2018, 2020, 2022, 2025); they may lag in the recovery.',
    G3='Historically (2011–2026), stocks meeting these conditions beat the universe median by 11 points on average over the next 12 months, positive in 70% of months.',
    G2='Based on a forward-looking thesis, not a backtest. If the thesis works the return can be very high; if not, the stock can fall by more than half.',
    G4='An innovative-sector stock (biotech, robotics, space, AI, energy) that is cheap relative to sales and growing fast in the latest quarter. Historically (2011–2026) these beat the universe median by 5.7 points on average over 12 months (62% of months); not every one will rise like SanDisk.',
    G5='Robotics slot: AI agents starting to run robot fleets (e.g. the December 2026 Anthropic–Arm news) could lift demand for robot, sensor and chip suppliers. Picked by forward-looking estimate, not backtested.',
    FS='Cheap (EV/Sales) and growing; fundamental score v2 ranked returns in both periods historically.')

def _ceviri(metin, sl, tl):
    """Google gtx çevirisi (news._gtx ile aynı uç); hata olursa None."""
    try:
        import requests
        r = requests.get('https://translate.googleapis.com/translate_a/single', params={'client': 'gtx', 'sl': sl, 'tl': tl, 'dt': 't', 'q': metin},
                         headers={'User-Agent': 'Mozilla/5.0'}, timeout=20)
        if r.status_code != 200: return None
        return ''.join(seg[0] for seg in r.json()[0] if seg and seg[0])
    except Exception:
        return None

def _kat_en(x):
    return (f'{x:.1f}'.rstrip('0').rstrip('.') + 'x') if x >= 1 else f"{round((1 - x) * 100)}% drop"

def _pe(v, k=0):
    if v is None or v != v: return '—'
    return f'{v:.{k}f}%'

# erdem 16 Ara 19:30 UTC: "Yazılım şirketlerini değerlendirme, sadece siber güvenlik şirketlerini dahil et o kategoride."
# Uzun vade listesi, gruplar, Agresif ve günlük taramada yazılım (Yahoo sektör alt dalı "Software - ...") hisseleri alınmaz; siber güvenlik alınır.
SIBER = {'CRWD', 'PANW', 'FTNT', 'ZS', 'S', 'NET', 'OKTA', 'CYBR', 'CHKP', 'QLYS', 'TENB', 'RPD', 'VRNS', 'RBRK', 'SAIL', 'ATEN', 'OSPN', 'GEN', 'CVLT', 'NTCT', 'FFIV', 'AKAM', 'BB', 'RDWR'}
_PROFIL = None

def yazilim(t, profil=None):
    """True: siber güvenlik dışı yazılım şirketi (değerlendirilmez)."""
    global _PROFIL
    if t in SIBER: return False
    if profil is None:
        if _PROFIL is None:
            try: _PROFIL = json.load(open('profil.json')) if os.path.exists('profil.json') else {}
            except Exception: _PROFIL = {}
        profil = _PROFIL
    p = profil.get(t) or {}
    if not str(p.get('alt') or '').startswith('Software'): return False
    oz = (p.get('oz') or '').lower()
    return not any(k in oz[:400] for k in ('cybersecurity', 'cyber security', 'identity security', 'network security'))

def agresif(R, F=None):
    """Agresif çığır açıcılar: sektöre göre gruplu, beklenen kata göre sıralı liste (uygulamada ayrı bölüm)."""
    out = []
    for t, (sk, ne, is_, p, up, dn) in AGRESIF.items():
        r = R.get(t)
        if not r or yazilim(t): continue
        d = r.get('fd') or {}; f = (F or {}).get(t) or {}; Q = f.get('Q'); qyoy = None
        if isinstance(Q, pd.DataFrame) and len(Q): qyoy = _n(Q.iloc[0].get('yoy'))
        bek = p * up + (1 - p) * dn
        rt, rf = AGR_REF.get(t, (None, None)); px = _n(r.get('price'))
        bek_b = bek * rf / px if rf and px == px and px > 0 else None   # hedef fiyat sabit: bugünkü fiyattan beklenen kat (denetim #8)
        out.append(dict(t=t, sektor=sk, ne=ne, isi=is_, p=round(p * 100), up=up, dn=dn, bek=round(bek, 2), close=r.get('price'),
                        ref_tarih=rt, ref_fiyat=rf, bek_bugun=None if bek_b is None else round(bek_b, 2),
                        ps=_n(d.get('ps')), yoy=_n(d.get('yoy')), qyoy=qyoy, ust200=(None if not (_n(r.get('s200')) > 0 and _n(r.get('price')) > 0) else bool(r['price'] >= r['s200'])),   # eksik veri = None (denetim #8)
                        mtf=(r.get('ts') or {}).get('mtf'),
                        ne_en=(AGRESIF_EN.get(t) or (None, None))[0], isi_en=(AGRESIF_EN.get(t) or (None, None))[1]))
    try:   # para akışı / fon / içeriden alım (bilgi; sınanmadı) — uzun_akis.py
        import uzun_akis as UA, uzun_otuz as UO
        AK = UA.cek(list(dict.fromkeys([x['t'] for x in out] + list(UO.HIKAYE))))
    except Exception as e:
        print('uzun_akis alınamadı:', e); AK = {}
    for x in out:
        d = AK.get(x['t'])
        if d: x.update(akis=d['isaret'], akis_tr=UA.metin(d), akis_en=UA.metin(d, en=True))
    sira = [k for k, _ in AGR_SEKTOR]
    out.sort(key=lambda x: (sira.index(x['sektor']), -(x['bek_bugun'] if x['bek_bugun'] is not None else x['bek'])))
    for x in out:
        for k in ('ps', 'yoy', 'qyoy'):
            if x[k] is not None and x[k] != x[k]: x[k] = None
    try:   # Seçilmiş hisseler sekmesi (uzun_otuz.py): hikâye + para akışı puanı
        import uzun_otuz as UO, uzun_akis as UA
        otuz = UO.liste(R, AK, UA.metin)
    except Exception as e:
        print('seçilmiş hisseler hesaplanamadı:', e); otuz = None
    try:   # Büyüme Radarı sekmesi (uzun_radar.py, erdem onayı 20 Ara; bilgi ekranı, AL yok)
        import uzun_radar as URD
        radar = URD.tara(R, F, yazilim)
    except Exception as e:
        print('büyüme radarı hesaplanamadı:', e); radar = None
    return dict(sektorler=[dict(k=k, ad=a, en=AGR_SEKTOR_EN.get(k)) for k, a in AGR_SEKTOR], liste=out, otuz=otuz, radar=radar)

def beklenen(t):
    v = TAHMIN.get(t)
    return None if not v else v[1] * v[2] + (1 - v[1]) * v[3]

def g2_adaylar(R):
    """İleriye dönük seçim: araştırma hisseleri beklenen kata göre (TAHMIN), bir temadan en çok TEMA_AZAMI, G2_YER kadar."""
    RS = arastirma(); out, say = [], {}
    for t in sorted([t for t in RS if t in R and t in TAHMIN and not yazilim(t)], key=lambda t: -beklenen(t)):
        th = RS[t][0]
        if say.get(th, 0) >= TEMA_AZAMI: continue
        out.append(t); say[th] = say.get(th, 0) + 1
        if len(out) >= G2_YER: break
    return out

ROBOT_EVREN = ['ARM', 'TER', 'ISRG', 'SYM', 'OUST']   # TER = Universal Robots (Anthropic MHS ortağı, anthropic.com/news/model-hardware-standard-arm)
_ROBOT_NOT = None   # robot filosu: çip mimarisi (Arm), robot kolu (Teradyne/UR), cerrahi robot, depo robotu, sensör

def robot_adaylar(R, haric=()):
    """Robotik yeri: ROBOT_EVREN'den beklenen kata göre, araştırma seçimine girmemiş olanlar."""
    return [t for t in sorted([t for t in ROBOT_EVREN if t in R and t in TAHMIN and not yazilim(t)], key=lambda t: -beklenen(t)) if t not in haric][:ROBOT_YER]

def _kat(x):
    return (f'{x:.1f}'.rstrip('0').rstrip('.') + ' kat').replace('.', ',') if x >= 1 else f"%{round((1 - x) * 100)} düşüş"

def tahmin_metni(t, en=False):
    v = TAHMIN.get(t)
    if not v: return ''
    if en:
        return (f"Estimate: probability of {TAHMIN_EN.get(t, v[0])}: {round(v[1] * 100)}%. If it happens, price ~{_kat_en(v[2])} in 3–5 years; "
                f"if not, ~{_kat_en(v[3])}; expected ~{_kat_en(beklenen(t))}.")
    is_, p, up, dn = v
    return (f"Tahmin: {is_} olasılığı %{round(p * 100)}. Olursa 3–5 yılda fiyat ~{_kat(up)}, olmazsa ~{_kat(dn)}; "
            f"beklenen ~{_kat(beklenen(t))}.")

def dusus_yakalama(D, gun=504):
    """Son 2 yıl: SPY'nin düştüğü günlerde hisse getirisi toplamı / SPY getirisi toplamı (1'den küçük = endeksten az düşüyor). {t: oran}"""
    if 'SPY' not in D: return {}
    s = D['SPY']['Close'].pct_change().iloc[-gun:]; dn = s < 0; tot = s[dn].sum(); out = {}
    for t, d in D.items():
        if t == 'SPY': continue
        r = d['Close'].pct_change().reindex(s.index)
        if r.notna().sum() < 0.8 * len(s) or not tot: continue
        out[t] = float(r[dn].fillna(0).sum() / tot)
    return out

def _ttm_yoy(Q):
    """Son 4 çeyrek gelir toplamının bir yıl önceki 4 çeyreğe göre % değişimi (çeyrek yoy'lardan geri hesap)."""
    try:
        q = Q.iloc[:4]
        if len(q) < 4: return np.nan
        rv = pd.to_numeric(q['rev'], errors='coerce'); yy = pd.to_numeric(q['yoy'], errors='coerce')
        onc = rv / (1 + yy / 100)
        if rv.isna().any() or onc.isna().any() or onc.sum() <= 0: return np.nan
        return float((rv.sum() / onc.sum() - 1) * 100)
    except Exception:
        return np.nan

def ozellik(R, F, D):
    """Her ABD hissesi için grup koşulları ve sayılar. {t: dict}"""
    tema = tema_evreni()
    T = [t for t, r in R.items() if (r.get('src') in ('izleme', 'tarama') or t in tema or t in ROBOT_EVREN) and isinstance(r.get('fd'), dict)]
    dc = dusus_yakalama(D); rows = {}; secili = set(g2_adaylar(R)); robot = set(robot_adaylar(R, secili))
    for t in T:
        r = R[t]; d = r['fd']; f = F.get(t) or {}; Q = f.get('Q')
        rev = _n(f.get('rev_ttm')); fcfm = _n(f.get('fcf_ttm')) / rev * 100 if rev and rev > 0 else np.nan
        qyoy = gm = gm0 = ttm = np.nan
        if isinstance(Q, pd.DataFrame) and len(Q):
            qyoy = _n(Q.iloc[0].get('yoy')); gm = _n(Q.iloc[0].get('gm'))
            if len(Q) >= 5: gm0 = _n(Q.iloc[4].get('gm'))
            ttm = _ttm_yoy(Q)
        Y = f.get('Y') or []; yoy_y = _n(Y[0].get('yoy')) if Y else np.nan
        if ttm != ttm: ttm = yoy_y if yoy_y == yoy_y else _n(d.get('yoy'))   # yedek: yıllık, sonra çeyrek
        eq = _n(f.get('equity')); debt = _n(f.get('debt'))
        rows[t] = dict(fs2=_n(r.get('fs2')), yoy=ttm, yoy_q=_n(d.get('yoy')), yoy_y=yoy_y, qyoy=qyoy, nm=_n(d.get('nm')), fcfm=fcfm, gm=gm, gm0=gm0,
                       netcash=_n(d.get('netcash')), de=debt / eq if eq and eq > 0 and debt == debt else np.nan, ps=_n(d.get('ps')), dc=dc.get(t, np.nan),
                       tema=t in tema, arastirma=t in secili, robot=t in robot)
    X = pd.DataFrame(rows).T.apply(pd.to_numeric, errors='coerce') if rows else pd.DataFrame()
    if X.empty: return {}
    X['ps_pct'] = X.ps.rank(pct=True, ascending=False); X['dc_pct'] = X.dc.rank(pct=True)
    b = X.yoy   # son 4 çeyrek (TTM) gelir büyümesi; sınama defterindeki tanım (denetim #2, 19 Ara)
    X['kalite'] = (b >= 10) & (X.nm >= 10) & (X.fcfm >= 5) & ((X.netcash >= 0) | (X.de < 1))
    X['temel_saglam'] = (b >= 0) & (X.qyoy.fillna(b) >= 0) & ((X.gm - X.gm0).fillna(0) >= -3) & ((X.nm >= 0) | (X.fcfm >= 0))
    X['G1'] = (X.fs2 >= 70) & X.kalite & (X.dc_pct <= 0.5)
    X['G3'] = (X.ps_pct >= 0.7) & X.temel_saglam & (b >= 10)
    X['G5'] = X.robot.astype(bool)         # robotik yeri (tahmin)
    X['G2'] = X.arastirma.astype(bool)     # ileriye dönük tez (araştırma); geçmiş filtresi yok
    X['ivme'] = X.qyoy - b   # son çeyrek büyümesi − TTM büyümesi (eskiden ikisi de çeyrekti, hep 0'dı)
    X['G4'] = X.tema.astype(bool) & (X.ps_pct >= 0.5) & (X.qyoy >= 10)   # ucuz yenilikçi (SanDisk tipi)
    yz = X.index.map(yazilim).astype(bool)   # erdem 16 Ara: yazılım (siber güvenlik hariç) hiçbir gruba girmez
    for g in ('G1', 'G2', 'G3', 'G4', 'G5'): X[g] = X[g].astype(bool) & ~yz
    return {t: {k: (None if (isinstance(v, float) and not np.isfinite(v)) else (bool(v) if isinstance(v, (bool, np.bool_)) else (float(v) if isinstance(v, (int, float, np.floating)) else v)))
                for k, v in row.items()} for t, row in X.iterrows()}

GRUP_AD = dict(G1='Sağlam, düşüşte az düşen', G3='Değerinin altında, temeli sağlam', G2='Geleceğe dönük seçim', G4='Ucuz yenilikçi', G5='Robotik', FS='Makul fiyatlı büyüme')
GRUP_KANIT = dict(
    G1='Geçmişte bu gruptaki hisseler 2018, 2020, 2022 ve 2025 düşüşlerinin dördünde de endeksten az düştü; sonraki toparlanmada geride kalabilir.',
    G3='Geçmişte (2011–2026) bu koşulları taşıyan hisseler sonraki 12 ayda evren medyanından ortalama 11 puan iyi gitti, ayların %70\'inde artıdaydı.',
    G2='Geleceğe dönük teze dayanır, geçmiş sınamaya değil. Tez tutarsa getiri çok yüksek olabilir; tutmazsa hisse yarıdan fazla düşebilir.',
    G4='Yenilikçi sektörde (biyoteknoloji, robotik, uzay, yapay zekâ, enerji) fiyatı satışlarına göre ucuz ve son çeyrekte hızlı büyüyen hisse. Geçmişte (2011–2026) bu hisseler sonraki 12 ayda evren medyanını ortalama 5,7 puan geçti (ayların %62\'si); her yükselen hisse SanDisk gibi olmaz.',
    G5='Robotik yeri: yapay zekâ ajanlarının robot filolarını yönetmeye başlaması (ör. Aralık 2026 Anthropic–Arm haberi) robot, sensör ve çip tedarikçilerine talep getirebilir. Seçim geleceğe dönük tahmine dayanır, geçmişte sınanmadı.',
    FS='Ucuz (EV/Satış) ve büyüyen hisse; temel skor v2 geçmişte getiriyi iki dönemde de sıraladı.')

def _p(v, k=0):
    if v is None or v != v: return '—'
    x = round(abs(v), k); return ('−' if v < 0 and x > 0 else '') + ('%' + f'{x:.{k}f}').replace('.', ',')

def neden(t, o, r):
    """Seçilme nedeni: grup + sayılar + kanıt cümlesi."""
    g = gruplar(o); s = []
    if g == ['G5']:
        return f"{GRUP_AD['G5']}: {tahmin_metni(t)} {GRUP_KANIT['G5']}"
    if g == ['G2']:
        v = arastirma().get(t)
        if v:
            tez = ' '.join(re.split(r'(?<=[.!?])\s+', v[3])[:2]); risk = (v[5] or [''])[0]
            return f"{GRUP_AD['G2']}: {tez} {tahmin_metni(t)} Başlıca risk: {risk}. {GRUP_KANIT['G2']}"
    if o.get('yoy') is not None: s.append(f"son 4 çeyrek gelir büyümesi {_p(o['yoy'])}")
    if 'G4' in g and o.get('qyoy') is not None: s.append(f"son çeyrek büyümesi {_p(o['qyoy'])}")
    if o.get('nm') is not None: s.append(f"net marj {_p(o['nm'])}")
    if o.get('fcfm') is not None: s.append(f"serbest nakit marjı {_p(o['fcfm'])}")
    if o.get('netcash') is not None: s.append('net nakit' if o['netcash'] >= 0 else 'net borç')
    if o.get('ps_pct') is not None:
        s.append(f"Fiyat/Satış oranı evrenin en ucuz {_p(max(1, 100 - o['ps_pct'] * 100))} diliminde" if o['ps_pct'] >= 0.5 else 'Fiyat/Satış oranı evrenin pahalı yarısında')
    if o.get('dc') is not None: s.append(f"son 2 yılda piyasa düşerken endeksin {_p(o['dc'] * 100)}'i kadar düştü")
    if o.get('fs2') is not None: s.append(f"temel skor v2 {o['fs2']:.0f}")
    bas = ' · '.join(GRUP_AD[x] for x in g) or 'Makul fiyatlı büyüme'
    return f"{bas}: " + ', '.join(s) + '. ' + ' '.join(GRUP_KANIT[x] for x in (g or ['FS']))

def neden_en(t, o, cache):
    """Reason in English (same content as neden)."""
    g = gruplar(o); s = []
    if g == ['G5']:
        return f"{GRUP_AD_EN['G5']}: {tahmin_metni(t, True)} {GRUP_KANIT_EN['G5']}"
    if g == ['G2']:
        v = arastirma().get(t)
        if v:
            tez = ' '.join(re.split(r'(?<=[.!?])\s+', v[3])[:2]); risk = (v[5] or [''])[0]
            c = cache.setdefault(t, {})
            if c.get('tez_tr') != tez or not c.get('tez_en'): c['tez_tr'] = tez; c['tez_en'] = _ceviri(tez, 'tr', 'en')
            if c.get('risk_tr') != risk or not c.get('risk_en'): c['risk_tr'] = risk; c['risk_en'] = _ceviri(risk, 'tr', 'en')
            return (f"{GRUP_AD_EN['G2']}: {c.get('tez_en') or ''} {tahmin_metni(t, True)} Main risk: {c.get('risk_en') or '—'}. {GRUP_KANIT_EN['G2']}").replace('  ', ' ')
    if o.get('yoy') is not None: s.append(f"trailing 4-quarter revenue growth {_pe(o['yoy'])}")
    if 'G4' in g and o.get('qyoy') is not None: s.append(f"latest-quarter growth {_pe(o['qyoy'])}")
    if o.get('nm') is not None: s.append(f"net margin {_pe(o['nm'])}")
    if o.get('fcfm') is not None: s.append(f"free cash flow margin {_pe(o['fcfm'])}")
    if o.get('netcash') is not None: s.append('net cash' if o['netcash'] >= 0 else 'net debt')
    if o.get('ps_pct') is not None:
        s.append(f"price/sales in the cheapest {_pe(max(1, 100 - o['ps_pct'] * 100))} of the universe" if o['ps_pct'] >= 0.5 else 'price/sales in the expensive half of the universe')
    if o.get('dc') is not None: s.append(f"in the last 2 years fell {_pe(o['dc'] * 100)} as much as the index on down days")
    if o.get('fs2') is not None: s.append(f"fundamental score v2 {o['fs2']:.0f}")
    bas = ' · '.join(GRUP_AD_EN[x] for x in g) or GRUP_AD_EN['FS']
    return f"{bas}: " + ', '.join(s) + '. ' + ' '.join(GRUP_KANIT_EN[x] for x in (g or ['FS']))

def gruplar(o):
    return [x for x in ('G1', 'G3', 'G4', 'G2', 'G5') if o.get(x)]

def dusus_notu(t, D, F, gun=30, en=False):
    """Son ~6 haftada 2 günlük ≤ −%10 düşüş varsa not; son çeyrek dönemine yakınsa "bilanço sonrası" der. Alım nedeni değildir."""
    d = D.get(t)
    if d is None or len(d) < gun + 3: return None
    c = d['Close']; r2 = (c / c.shift(2) - 1).iloc[-gun:]
    if r2.min() > -0.10: return None
    gun_ = r2.idxmin(); f = F.get(t) or {}; Q = f.get('Q'); son = f.get('last')
    bil = False
    try:
        if son: bil = 20 <= (gun_ - pd.Timestamp(son)).days <= 75   # çeyrek sonundan 3-10 hafta sonra = sonuç açıklama dönemi
    except Exception: pass
    q = ''
    if isinstance(Q, pd.DataFrame) and len(Q) and _n(Q.iloc[0].get('yoy')) == _n(Q.iloc[0].get('yoy')):
        q = f" Son çeyrek gelir büyümesi {_p(_n(Q.iloc[0].get('yoy')))}."
    if en:
        q = q and f" Latest-quarter revenue growth {_pe(_n(Q.iloc[0].get('yoy')))}."
        return (f"Fell {_pe(-r2.min() * 100)} in 2 days around {gun_.strftime('%d %b')}" + (' (earnings season)' if bil else '') + '.' + q +
                ' Historically such drops did not reverse on their own; if fundamentals are solid and the stock is cheap, slightly positive on average (+3 points, 12 months).')
    return (f"{gun_.strftime('%d.%m')} civarında 2 günde {_p(r2.min() * 100)} düştü" + (' (bilanço dönemi)' if bil else '') + '.' + q +
            ' Geçmişte bu tür düşüşler tek başına geri dönmedi; temel sağlam ve ucuzsa ortalama biraz artıda (+3 puan, 12 ay).')

# ---------- şirket açıklaması (Türkçe) ----------
def _cevir(metin):
    try:
        from news import _gtx
        return _gtx(metin)
    except Exception:
        return None

# Veri kaynağında şirket tanımı olmayan hisseler için elle yazılmış açıklama (TR, EN)
ELLE = {
 'ACAD': ('Acadia Pharmaceuticals: beyin ve sinir sistemi hastalıkları için ilaçlar; Parkinson psikozu ilacı Nuplazid ve Rett sendromu ilacı Daybue.',
          'Acadia Pharmaceuticals: drugs for brain and nervous system disorders; Nuplazid for Parkinson\'s psychosis and Daybue for Rett syndrome.'),
}

def _ad(t, profil):
    p = (profil or {}).get(t) or {}
    return p.get('ad') or t

def aciklama(t, cache, profil):
    """Ne yapıyor: KEY araştırmasındaki Türkçe tanım; yoksa şirket profilinin ilk iki cümlesi Türkçeye çevrilir (önbellekli)."""
    try:
        import key_pf
        if t in key_pf.RESEARCH: return key_pf.RESEARCH[t][2]
    except Exception: pass
    c = cache.get(t)
    if c and c.get('tr'): return c['tr']
    if t in ELLE: return ELLE[t][0]
    if t in AGRESIF: return AGRESIF[t][1]
    p = (profil or {}).get(t) or {}; oz = p.get('oz')
    if not oz: return f"{_ad(t, profil)}: şirket tanımı veri kaynağında yok."
    iki = ' '.join(re.split(r'(?<=[.!?])\s+', oz.strip())[:2])[:500]
    tr = _cevir(iki)
    cache[t] = dict(tr=tr or None, en=iki)
    return tr or iki

def aciklama_en(t, cache, profil):
    """What it does, in English: first two sentences of the company profile; else KEY's Turkish text translated (cached)."""
    if t in ELLE: return ELLE[t][1]
    c = cache.get(t) or {}
    if c.get('en'): return c['en']
    if t in AGRESIF_EN: return AGRESIF_EN[t][0]
    p = (profil or {}).get(t) or {}; oz = p.get('oz')
    if oz:
        iki = ' '.join(re.split(r'(?<=[.!?])\s+', oz.strip())[:2])[:500]; cache.setdefault(t, {})['en'] = iki; return iki
    v = arastirma().get(t)
    if v:
        e = _ceviri(v[2], 'tr', 'en')
        if e: cache.setdefault(t, {})['en'] = e
        return e
    return f"{_ad(t, profil)}: no company description in the data source."


def zenginlestir(M, R, F, D):
    """longterm üyelerine grup, ne yapıyor, neden ve düşüş notu ekler (her çalışmada güncellenir)."""
    O = ozellik(R, F, D)
    cache = json.load(open(TEMA_FN)) if os.path.exists(TEMA_FN) else {}
    profil = json.load(open('profil.json')) if os.path.exists('profil.json') else {}
    for t, m in M.items():
        o = O.get(t)
        if not o: continue
        m['grup'] = gruplar(o); m['neden'] = neden(t, o, R.get(t)); m['neden_en'] = neden_en(t, o, cache)
        a = aciklama(t, cache, profil)
        if a: m['aciklama'] = a
        a = aciklama_en(t, cache, profil)
        if a: m['aciklama_en'] = a
        m['dusus'] = dusus_notu(t, D, F); m['dusus_en'] = dusus_notu(t, D, F, en=True)
    try: json.dump(cache, open(TEMA_FN, 'w'), ensure_ascii=False, indent=0)
    except Exception: pass
    return O
