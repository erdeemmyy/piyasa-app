"""Agresif portföy (erdem, 23 Ara 2026): sektörlere bölünmüş, yüksek riskli uzun vade portföyü. Tema portföyü ekranında katlanır bölüm.
Hisseler, ağırlıklar ve senaryo çarpanları elle seçildi; sınanmış bir kural DEĞİLDİR ve geçmiş getirisi hesaplanmaz.
Ölçüler Yahoo (son bilanço), şirket haberleri `src` bağlantılarından. Para ve oranlar Decimal; yuvarlama ROUND_HALF_EVEN.
Tutar satırı (en az para) burada değil, docs/portfoy-araci.js içinde canlı fiyattan hesaplanır."""
from decimal import Decimal, ROUND_HALF_EVEN, InvalidOperation

ASOF = '2026-12-23'                       # fiyat ve araştırma günü (fiyatlar 23:11 TR, seans içi)
TAVAN, TAVAN_BIYO = Decimal(5), Decimal(3)   # tek hisse / tek biyotek tavanı (%)
TAVAN_YARIN, TAVAN_YARIN_TOPLAM = Decimal(2), Decimal(10)   # yarının işleri: hepsi sıfırlansa portföy en çok %10 kaybeder

# anahtar: (TR ad, EN ad, TR gerekçe, EN gerekçe, (kötü, orta, iyi) 3 yıl sonunda kaç kat; Claude'un varsayımı)
SEKTOR = {
 'cip': ('Yapay zekâ donanımı ve veri merkezi', 'AI hardware and data centers', 'Veri merkezi yatırımı sürüyor; bellek, bağlantı, paketleme ve sunucu üretimi darboğazda.', 'Data-center spending continues; memory, connectivity, packaging and server building are the bottlenecks.', ('0.40', '1.35', '2.30')),
 'guc': ('Elektrik ve altyapı', 'Power and infrastructure', 'Veri merkezinin sıradaki sorunu elektrik: santral, pano, saha kurulumu ve yerinde üretim.', "Power is the data center's next problem: plants, switchgear, site building and on-site generation.", ('0.55', '1.30', '2.00')),
 'uzay': ('Uzay ve savunma', 'Space and defense', 'Uydu, fırlatma, insansız uçak ve sinyal istihbaratı bütçeleri büyüyor.', 'Budgets for satellites, launch, drones and signals intelligence are growing.', ('0.35', '1.35', '2.60')),
 'biyo': ('Biyoteknoloji', 'Biotech', 'Biri kârlı, biri yapay zekâyla ilaç buluyor, ikisi geç aşamada; sonuçlar ikili olduğu için paylar küçük.', 'One is profitable, one finds drugs with AI, two are late stage; outcomes are binary, so weights are small.', ('0.35', '1.25', '2.50')),
 'tani': ('Tanı ve tıbbi cihaz', 'Diagnostics and devices', 'Kandan kanser takibi ve yapay zekâlı tümör profili standart hale geliyor.', 'Blood-based cancer monitoring and AI tumor profiling are becoming standard.', ('0.50', '1.30', '2.10')),
 'robot': ('Robot ve sensör', 'Robots and sensors', 'Depo robotu ve hassas hareket parçası: yapay zekânın fiziksel tarafı.', 'Warehouse robots and precision motion parts: the physical side of AI.', ('0.50', '1.30', '2.20')),
 'siber': ('Siber güvenlik', 'Cybersecurity', 'Yapay zekâ ajanları yayıldıkça korunacak yer artıyor. Listedeki tek yazılım alanı.', 'More AI agents mean more to protect. The only software area in the list.', ('0.60', '1.25', '1.80')),
 'maden': ('Kritik mineraller', 'Critical minerals', 'Çin dışı nadir toprak ve uranyum; Çin haberlerine çok duyarlı.', 'Non-China rare earths and uranium; very sensitive to China news.', ('0.30', '1.10', '2.50')),
 'yarin': ('Yarının işleri', "Tomorrow's businesses", 'Kuantum, yeni nesil nükleer, derin jeotermal, gen düzenleme, kızılötesi optik ve robot parçası. En belirsiz bölüm: çoğunun geliri küçük, işin tutup tutmayacağı yıllar sonra belli olur. Bu yüzden tek hisse en çok %2, bölüm en çok %10; hepsi sıfırlansa portföyün %10’u gider.', 'Quantum, next-generation nuclear, deep geothermal, gene editing, infrared optics and robot parts. The most uncertain section: most have little revenue and success will only be clear years from now. So 2% at most per stock and 10% in total; if all went to zero, the portfolio would lose 10%.', ('0.20', '1.00', '3.50')),
}

# hisse: (sektör, ağırlık %, 23 Ara fiyatı $, piyasa değeri milyar $, bayraklar, ad, tez, risk, bozan, ad_en, tez_en, risk_en, bozan_en, kaynak)
# bayrak: nakit = son 4 çeyrek serbest nakit akışı eksi; borc = net borç piyasa değerinin %25'inden çok; hisse = hisse sayısı bir yılda %10'dan çok arttı
H = {
'SNDK': ('cip', 4, '86.93', '98.8', '', 'SanDisk: veri merkezi ve cihazlar için bellek (NAND)',
  'Son çeyrek gelir 11,0 milyar $, veri merkezi geliri üç ayda %61 arttı; gelecek çeyrek hedefi 12,2–12,6 milyar $.', 'Bellek döngüseldir: arz yetişince fiyat ve kâr birlikte düşer.', 'Şirketin gelecek çeyrek gelir hedefinin bir önceki çeyreğin altına inmesi.',
  'SanDisk: memory (NAND) for data centers and devices', 'Last quarter revenue $11.0B, data-center revenue up 61% in three months; next-quarter guide $12.2–12.6B.', 'Memory is cyclical: once supply catches up, price and profit fall together.', 'Next-quarter revenue guide below the previous quarter.', 'https://www.sandisk.com/company/newsroom/press-releases/2026/2026-10-29-sandisk-reports-fiscal-first-quarter-2027-financial-results'),
'CRDO': ('cip', 4, '95.36', '18.0', '', 'Credo: sunucuları bağlayan kablo ve çipler',
  'Son çeyrek gelir 540 milyon $ (+%101); gelecek çeyrek hedefi 645–655 milyon $; borcu yok denecek kadar az.', 'İlk üç müşterinin her biri gelirin %10’undan fazla.', 'Büyük müşterilerden birinin siparişi kesmesi ya da rakibe geçmesi.',
  'Credo: cables and chips that connect servers', 'Last quarter revenue $540M (+101%); next-quarter guide $645–655M; almost no debt.', 'Each of the top three customers is over 10% of revenue.', 'A large customer cutting orders or moving to a rival.', 'https://www.zacks.com/stock/news/3038397/credo-q2-earnings-beat-estimates-on-ai-connectivity-demand'),
'CLS': ('cip', 4, '226.89', '28.6', '', 'Celestica: bulut devlerine sunucu ve ağ anahtarı üretimi',
  '2026 gelir hedefi 21, 2027 hedefi 40 milyar $; 2027 hisse başı kâr hedefi 21,50 $.', 'Kâr marjı ince, müşteri az; 3,45 milyar $’lık hisse satışı yaptı.', '40 milyar $’lık 2027 hedefinin düşürülmesi.',
  'Celestica: builds servers and switches for cloud giants', '2026 revenue target $21B, 2027 target $40B; 2027 EPS target $21.50.', 'Thin margins, few customers; sold $3.45B of new shares.', 'A cut to the $40B 2027 target.', 'https://www.sec.gov/Archives/edgar/data/0001030894/000103089426000049/cls-20260930prcondensedfs.htm'),
'ONTO': ('cip', 4, '170.00', '8.3', '', 'Onto Innovation: çip paketleme için ölçüm ve denetim cihazı',
  'Son çeyrek gelir 409,7 milyon $ (+%88), sipariş defteri 1,3 milyar $’ın üstünde.', 'Çip yatırımı durursa cihaz siparişi ilk kesilen kalemdir.', 'Sipariş defterinin iki çeyrek üst üste küçülmesi.',
  'Onto Innovation: inspection tools for chip packaging', 'Last quarter revenue $409.7M (+88%), backlog above $1.3B.', 'If chip spending stops, tool orders are cut first.', 'Backlog shrinking two quarters in a row.', 'https://www.sec.gov/Archives/edgar/data/0000704532/000119312526453582/onto-ex99_1.htm'),
'NBIS': ('cip', 3, '94.77', '27.7', 'nakit borc hisse', 'Nebius: kiralık yapay zekâ bulutu',
  'Son çeyrek gelir 981 milyon $ (bir yılda 6,7 kat; 325 milyon $’ı tek seferlik); 2027 hedefi 12–13 milyar $.', '2027’de 40–45 milyar $ yatırım planı var; borç ve yeni hisseyle finanse ediyor.', '2027 gelir hedefinin düşmesi ya da finansman bulamaması.',
  'Nebius: AI cloud for rent', 'Last quarter revenue $981M (6.7x in a year; $325M one-off); 2027 target $12–13B.', 'Plans $40–45B capex in 2027, funded with debt and new shares.', 'A cut to the 2027 revenue target or a failed financing.', 'https://www.sec.gov/Archives/edgar/data/0001513845/000110465926126008/tm2629571d1_ex99-2.htm'),
'VST': ('guc', 5, '149.16', '50.6', 'borc', 'Vistra: nükleer ve gaz santralleri',
  'Amazon ile 20 yıllık, 1.872 MW nükleer elektrik anlaşması (21 Aralık); nakit üretiyor.', 'Net borç ~19 milyar $; elektrik fiyatı ve düzenlemeye bağlı.', 'Düzenleyicinin veri merkezine doğrudan satışı engellemesi.',
  'Vistra: nuclear and gas plants', '20-year, 1,872 MW nuclear power deal with Amazon (Dec 21); generates cash.', 'Net debt ~$19B; depends on power prices and regulation.', 'Regulators blocking direct sales to data centers.', 'https://www.sec.gov/Archives/edgar/data/0001692819/000114036126048913/ef20088225_8k.htm'),
'FPS': ('guc', 4, '23.88', '7.3', 'hisse', 'Forgent: veri merkezi ve şebeke için pano ve trafo',
  'Son çeyrek gelir 479 milyon $ (+%69); mali yıl hedefi 2,45–2,65 milyar $’a çıktı ve eldeki siparişle karşılanıyor.', 'Yeni halka açıldı, büyük ortak satışı sürebilir; hisse artışının bir kısmı ortaklık yapısı dönüşümü.', 'Yıllık hedefin düşürülmesi ya da sipariş iptali.',
  'Forgent: switchgear and transformers for data centers and the grid', 'Last quarter revenue $479M (+69%); fiscal-year guide raised to $2.45–2.65B, covered by backlog.', 'Recent IPO, large holders may keep selling; part of the share growth is a change in ownership structure.', 'A cut to the annual guide or cancelled orders.', 'https://www.sec.gov/Archives/edgar/data/0002080126/000208012626000045/exhibit991earningsrelease_.htm'),
'STRL': ('guc', 4, '296.14', '9.0', '', 'Sterling Infrastructure: veri merkezi arazi ve elektrik kurulumu',
  'Veri merkezi ağırlıklı birimin geliri 1,30 milyar $ (+%212); toplam iş hacmi 6,14 milyar $ (+%78).', 'Zirveden ~%70 düştü; son çeyrekte imzalı iş defteri hafif küçüldü.', 'Yeni alınan işin iki çeyrek daha yapılan işin altında kalması.',
  'Sterling Infrastructure: site and electrical work for data centers', 'E-Infrastructure revenue $1.30B (+212%); combined backlog $6.14B (+78%).', 'Down ~70% from its high; signed backlog shrank slightly last quarter.', 'New orders below completed work for two more quarters.', 'https://www.strlco.com/news/sterling-reports-record-third-quarter-results-and-raises-full-year-2026-guidance/'),
'SEI': ('guc', 3, '70.38', '7.0', 'nakit borc hisse', 'Solaris: veri merkezine yerinde elektrik',
  '29 Ekim’de 15 yıllık, ~900 MW anlaşma imzaladı; yöneticiler 6 ayda 10 kez, ~1,3 milyon $ aldı.', 'Santralleri borçla kuruyor; hisse sayısı da hızla arttı (bir kısmı ortaklık yapısı dönüşümü).', '900 MW’lık sahanın 2027 ilk yarısında başlamaması.',
  'Solaris: on-site power for data centers', 'Signed a 15-year, ~900 MW contract on Oct 29; insiders bought 10 times in 6 months, ~$1.3M.', 'Builds plants with debt; share count also rose fast (partly a change in ownership structure).', 'The 900 MW site not starting in the first half of 2027.', 'https://www.sec.gov/Archives/edgar/data/1697500/000119312526437755/d157948d8k.htm'),
'RKLB': ('uzay', 5, '57.21', '38.4', 'nakit hisse', 'Rocket Lab: roket fırlatma ve uydu üretimi',
  'SpaceX’ten sonraki en güçlü fırlatma şirketi; kasada 4,6 milyar $, gelir %73 büyüyor.', 'Yeni roketi Neutron birkaç kez ertelendi, ilk uçuş artık 2027’de; pahalı (satışın ~44 katı).', 'Neutron’un ilk uçuşta başarısız olması ya da 2028’e kalması.',
  'Rocket Lab: launch and satellite building', 'Strongest launch company after SpaceX; $4.6B cash, revenue growing 73%.', 'Its new rocket Neutron slipped several times, first flight now 2027; expensive (~44x sales).', 'Neutron failing its first flight or slipping to 2028.', 'https://investors.rocketlabcorp.com/news-releases/news-release-details/rocket-lab-provides-update-neutron-development-and-adjusts'),
'KTOS': ('uzay', 4, '34.11', '6.4', 'nakit hisse', 'Kratos: insansız savaş uçağı ve savunma sistemleri',
  'Sipariş defteri üç ayda 2,08’den 2,65 milyar $’a çıktı; yeni sipariş gelirin 2,2 katı.', 'Kârı yok denecek kadar az; insansız uçak geliri son çeyrekte düştü.', 'Deniz Piyadeleri’nin Valkyrie’den vazgeçmesi.',
  'Kratos: unmanned combat aircraft and defense systems', 'Backlog rose from $2.08B to $2.65B in three months; new orders 2.2x revenue.', 'Barely profitable; drone revenue fell last quarter.', 'The Marine Corps dropping Valkyrie.', 'https://www.sec.gov/Archives/edgar/data/0001069258/000106925826000085/ktos202609278kexhibit991.htm'),
'HAWK': ('uzay', 4, '22.12', '2.2', 'nakit', 'HawkEye 360: uzaydan radyo sinyali istihbaratı',
  'Küçük şirket; son çeyrek gelir 59,3 milyon $ (+%84), nakit ~490 milyon $; altı yönetici küçük tutarlarla aldı.', 'Mayıs’ta halka açıldı, geçmişi kısa; müşterisi devlet.', 'Büyük bir savunma sözleşmesinin yenilenmemesi.',
  'HawkEye 360: radio-signal intelligence from space', 'Small company; last quarter revenue $59.3M (+84%), cash ~$490M; six insiders made small purchases.', 'IPO in May, short history; governments are the customer.', 'A major defense contract not being renewed.', 'https://www.sec.gov/Archives/edgar/data/0001750704/000175070426000032/exhibit991-earningsrelease.htm'),
'ABCL': ('biyo', 2, '10.94', '3.6', 'nakit', 'AbCellera: yapay zekâ ile antikor ilacı',
  'Sıcak basması ilacı ABCL635 2. fazda olumlu çıktı; nakit ve menkul kıymet 764 milyon $.', 'Son aşama 2027’de başlıyor, satış yıllar uzakta; yeni hisse sattı.', 'ABCL635’te güvenlik sorunu ya da 3. fazın gecikmesi.',
  'AbCellera: antibody drugs found with AI', 'Hot-flash drug ABCL635 was positive in Phase 2; $764M cash and securities.', 'Late stage starts in 2027, sales are years away; sold new shares.', 'A safety issue with ABCL635 or a Phase 3 delay.', 'https://www.sec.gov/Archives/edgar/data/0001703057/000170305726000058/q32026earningspressrelease.htm'),
'XENE': ('biyo', 3, '52.88', '5.2', 'nakit hisse', 'Xenon: epilepsi ve depresyon ilacı azetukalner',
  'Epilepsi için FDA kararı 17 Eylül 2027’de; depresyon 3. fazı 16 Aralık’ta olumlu çıktı.', 'Tek ilaca bağlı; depresyon çalışmasında hastaların %19,8’i yan etkiden bıraktı.', 'FDA’nın epilepsi başvurusunu reddetmesi.',
  'Xenon: azetukalner for epilepsy and depression', 'FDA decision for epilepsy on Sep 17, 2027; depression Phase 3 was positive on Dec 16.', 'Depends on one drug; 19.8% quit the depression trial over side effects.', 'FDA rejecting the epilepsy filing.', 'https://www.psychiatrictimes.com/view/positive-phase-3-topline-data-on-azetukalner-for-the-treatment-of-major-depressive-disorder'),
'NAMS': ('biyo', 3, '23.67', '2.8', 'nakit', 'NewAmsterdam: hap olarak kolesterol ilacı',
  'İlacı Eylül’de Avrupa’da onaylandı; kasada 643 milyon $. Kalp krizi çalışmasının ara sonucu 2027 ilk çeyrekte.', 'Değerin çoğu bu tek çalışmaya bağlı.', 'Ara sonucun kalp krizini azalttığını göstermemesi.',
  'NewAmsterdam: a cholesterol pill', 'Approved in Europe in September; $643M cash. Interim heart-outcome result due Q1 2027.', 'Most of the value rides on this one trial.', 'Interim data not showing fewer heart events.', 'https://www.sec.gov/Archives/edgar/data/0001936258/000119312526446219/nams-ex99_1.htm'),
'HALO': ('biyo', 3, '102.24', '11.7', '', 'Halozyme: damar yolu ilaçlarını deri altı iğneye çeviren teknoloji (ENHANZE)',
  'Son çeyrek gelir 493 milyon $ (+%39), bunun 341 milyonu ilaç şirketlerinden gelen pay; nakit üretiyor ve 2026’da 400 milyon $ hisse geri aldı.', 'Patentlere bağlı: Merck ile dava sürüyor, bir patenti İngiltere’de iptal edildi; borcu nakdinden ~2,2 milyar $ fazla.', 'Ana patentlerinin iptali ya da ilaç şirketlerinden gelen payın düşmeye başlaması.',
  'Halozyme: technology that turns IV drugs into under-the-skin shots (ENHANZE)', 'Last quarter revenue $493M (+39%), $341M of it royalties from drug makers; generates cash and bought back $400M of stock in 2026.', 'Depends on patents: the Merck case continues and one patent was revoked in the UK; debt exceeds cash by ~$2.2B.', 'Core patents being invalidated or royalties starting to fall.', 'https://www.sec.gov/Archives/edgar/data/0001159036/000115903626000143/ex991q320268-k.htm'),
'NTRA': ('tani', 5, '311.47', '45.2', '', 'Natera: kandan kanser takibi testi',
  'Son çeyrek gelir 794 milyon $ (+%34), kanser testi sayısı +%61; yıl hedefi 3,0 milyar $’a çıktı.', 'Pahalı (satışın ~16 katı); yöneticiler 6 ayda 46 kez sattı.', 'Sigortaların kanser takip testine ödemeyi kısması.',
  'Natera: blood test for cancer monitoring', 'Last quarter revenue $794M (+34%), oncology tests +61%; full-year guide raised to $3.0B.', 'Expensive (~16x sales); insiders sold 46 times in 6 months.', 'Insurers cutting payment for the monitoring test.', 'https://www.natera.com/company/news/natera-reports-third-quarter-2026-financial-results/'),
'CAI': ('tani', 3, '17.13', '4.9', '', 'Caris: yapay zekâlı tümör profili',
  'Son çeyrek gelir 275 milyon $ (+%27), net kâr 15 milyon $; 2026 hedefi yükseldi.', 'Son çeyrekte nakit yaktı (serbest nakit akışı −40 milyon $); rekabet güçlü.', 'Test sayısı büyümesinin %10’un altına inmesi.',
  'Caris: AI tumor profiling', 'Last quarter revenue $275M (+27%), net income $15M; 2026 guide raised.', 'Burned cash last quarter (free cash flow −$40M); strong competition.', 'Test volume growth falling below 10%.', 'https://www.sec.gov/Archives/edgar/data/0002019410/000201941026000067/cai_ex99-1.htm'),
'DCTH': ('tani', 2, '19.83', '0.7', '', 'Delcath: karaciğere yüksek doz kemoterapi cihazı',
  'En küçük şirket; son çeyrek gelir 35,1 milyon $ (+%71), kârda ve borçsuz.', 'Tek ürün, küçük pazar; büyüme yeni kanser türlerine bağlı.', 'Bağırsak kanseri çalışmasının başarısız olması (ara sonuç 2027 sonu).',
  'Delcath: high-dose chemotherapy device for the liver', 'Smallest company here; last quarter revenue $35.1M (+71%), profitable, no debt.', 'One product, small market; growth needs new cancer types.', 'The colorectal trial failing (interim result end of 2027).', 'https://www.sec.gov/Archives/edgar/data/0000872912/000162828026071894/dcth-q32026erex991.htm'),
'SYM': ('robot', 4, '33.75', '20.5', 'hisse', 'Symbotic: depo robotları',
  'Walmart dışı sipariş defteri 22,3 milyar $; kasada ~2 milyar $, nakit üretiyor; bir yönetici 3,2 milyon $ aldı.', 'Walmart’a aşırı bağımlı; yeni kurulum sayısı iki çeyrektir azalıyor.', 'Yeni kurulumların 2027’de de azalması.',
  'Symbotic: warehouse robots', 'Backlog excluding Walmart $22.3B; ~$2B cash and generating cash; one insider bought $3.2M.', 'Heavily dependent on Walmart; new deployments fell two quarters in a row.', 'Deployments still falling in 2027.', 'https://www.panabee.com/news/symbotic-earnings-q4-2026'),
'NOVT': ('robot', 4, '140.09', '5.3', '', 'Novanta: robot ve tıbbi cihaz için hassas parça',
  'Son çeyrek gelir 305 milyon $ (+%23), sipariş +%29; portföyün daha sakin hissesi.', 'Büyümenin yarıdan fazlası satın almadan; organik büyüme %9,9.', 'Organik büyümenin %5’in altına inmesi.',
  'Novanta: precision parts for robots and medical devices', 'Last quarter revenue $305M (+23%), bookings +29%; one of the calmer stocks here.', 'More than half of growth is from acquisitions; organic growth 9.9%.', 'Organic growth falling below 5%.', 'https://www.sec.gov/Archives/edgar/data/0001076930/000119312526453760/novt-ex99_1.htm'),
'S': ('siber', 4, '34.28', '11.9', '', 'SentinelOne: yapay zekâ tabanlı siber güvenlik',
  'Son çeyrek gelir 315 milyon $ (+%22), faaliyet marjı rekor %14 (düzeltilmiş); 300 milyon $ geri alım.', 'Fiyat yılın zirvesinde ve ısınmış; Microsoft ve CrowdStrike ile yarışıyor.', 'Yıllık abonelik gelirinin büyümesinin %15’in altına inmesi.',
  'SentinelOne: AI-based cybersecurity', 'Last quarter revenue $315M (+22%), record 14% operating margin (adjusted); $300M buyback.', 'Price is at its yearly high and overheated; competes with Microsoft and CrowdStrike.', 'Recurring revenue growth falling below 15%.', 'https://www.sec.gov/Archives/edgar/data/1583708/000158370826000062/sentineloneq327exhibit991.htm'),
'NTSK': ('siber', 3, '39.22', '16.3', 'nakit', 'Netskope: bulut ve yapay zekâ kullanımı güvenliği',
  'Yıllık abonelik geliri 960 milyon $ (+%27); son çeyrekte nakit üretmeye başladı (25 milyon $); içeriden ~22 milyon $ alım.', 'Pahalı (satışın ~19 katı), hâlâ zararda, yılın zirvesinde.', 'Abonelik geliri büyümesinin %20’nin altına inmesi.',
  'Netskope: security for cloud and AI use', 'Recurring revenue $960M (+27%); turned cash-positive last quarter ($25M); ~$22M insider buying.', 'Expensive (~19x sales), still loss-making, at its yearly high.', 'Recurring revenue growth falling below 20%.', 'https://investors.netskope.com/news-releases/news-release-details/netskope-announces-strong-third-quarter-fiscal-2027-financial'),
'UUUU': ('maden', 3, '6.97', '1.8', 'nakit hisse', 'Energy Fuels: uranyum ve nadir toprak işleme',
  'Kore’deki nadir toprak metal tesisini aldı; işletme sermayesi 932 milyon $; yöneticiler ~1 milyon $ aldı.', 'Zararda (son çeyrek −52 milyon $); iki günde ~%20 yükseldi.', 'VAC satın almasının 2027 ilk çeyrekte kapanmaması.',
  'Energy Fuels: uranium and rare-earth processing', 'Bought a rare-earth metals plant in Korea; $932M working capital; insiders bought ~$1M.', 'Loss-making (−$52M last quarter); up ~20% in two days.', 'The VAC acquisition not closing in Q1 2027.', 'https://investingnews.com/energy-fuels-announces-q3-2026-results/'),
'MP': ('maden', 3, '44.52', '7.9', 'nakit', 'MP Materials: ABD’nin nadir toprak madeni ve mıknatıs fabrikası',
  'Son çeyrek gelir 147,7 milyon $ (+%176); devlet fiyat desteği, Apple ve GM müşteri.', 'Çin’in ihracat yasağı haberiyle iki günde ~%24 yükseldi; haber yalan çıkarsa geri verir.', 'Devlet fiyat desteğinin iptali ya da ABD ile Çin’in anlaşması.',
  'MP Materials: US rare-earth mine and magnet plant', 'Last quarter revenue $147.7M (+176%); government price support, Apple and GM as customers.', 'Up ~24% in two days on China export-ban news; gives it back if the news fades.', 'Price support being cancelled or a US–China deal.', 'https://mpmaterials.com/news/mp-materials-reports-third-quarter-2026-results/'),
# yarının işleri: bugün gelirleri küçük ya da hiç yok; tek hisse en çok %2, toplam en çok %10 (TAVAN_YARIN)
'INFQ': ('yarin', 2, '9.09', '2.1', 'nakit', 'Infleqtion: kuantum sensör, saat ve bilgisayar',
  'Kuantum sensörleri bugün satılıyor: 9 ayda gelir 32,6 milyon $ (+%57); kasada 560 milyon $, borç yok.', 'Son çeyrek gelir (9,1 milyon $) beklentinin altında, 34,5 milyon $ faaliyet zararı var; fiyatı satışın ~47 katı.', 'Gelirin 2026’daki en az 45,1 milyon $ hedefinin altında kalması ya da 100 kübit hedefinin ertelenmesi.',
  'Infleqtion: quantum sensors, clocks and computers', 'Quantum sensors sell today: 9-month revenue $32.6M (+57%); $560M cash, no debt.', 'Last quarter revenue ($9.1M) missed estimates, with a $34.5M operating loss; priced at ~47x sales.', 'Revenue below its 2026 target of at least $45.1M, or a delay to the 100-qubit goal.', 'https://www.sec.gov/Archives/edgar/data/0002007825/000162828026074184/infq-20260930xex991.htm'),
'XE': ('yarin', 2, '10.05', '4.1', 'nakit', 'X-Energy: yeni nesil küçük nükleer reaktör ve yakıtı',
  'ABD’de Dow sahasındaki dört reaktör için inşaat izni 9 Kasım’da çıktı; Amazon ortağı, elinde ~1,8 milyar $ var.', 'Çalışan reaktörü yok; son 4 çeyrekte ~490 milyon $ nakit yaktı ve işletme izni ayrıca gerekiyor.', 'İşletme izninin ya da yakıt fabrikasının belirgin biçimde ertelenmesi.',
  'X-Energy: next-generation small nuclear reactors and fuel', 'US construction permit for four reactors at a Dow site came on Nov 9; Amazon is a partner, ~$1.8B in hand.', 'No working reactor; burned ~$490M over 4 quarters and still needs an operating license.', 'A clear delay to the operating license or the fuel plant.', 'https://www.sec.gov/Archives/edgar/data/0002088896/000119312526456659/xe-20260930.htm'),
'FRVO': ('yarin', 2, '17.81', '5.3', 'nakit', 'Fervo: derin sondajla 7/24 jeotermal elektrik',
  'İlk 33 MW 30 Eylül’de devreye girdi; 1.054 MW bağlayıcı anlaşma (~11,9 milyar $), alıcılardan biri Google.', 'Geliri henüz yok denecek kadar az; son 4 çeyrekte ~890 milyon $ yatırıp yaktı, yeni para gerekebilir.', 'Google sahasında ilk elektriğin 2028 ortasından sonraya kalması.',
  'Fervo: round-the-clock geothermal power from deep drilling', 'First 33 MW went live on Sep 30; 1,054 MW in binding contracts (~$11.9B), Google among the buyers.', 'Almost no revenue yet; spent ~$890M over 4 quarters and may need new money.', 'First power at the Google site slipping past mid-2028.', 'https://www.sec.gov/Archives/edgar/data/1853868/000162828026071911/exhibit991earningsrelease1.htm'),
'BEAM': ('yarin', 2, '26.12', '2.7', 'nakit', 'Beam: genin tek harfini düzelten ilaçlar',
  'Orak hücre ilacı için onay başvurusu yakın; karaciğer/akciğer hastalığında tek doz etkisini 18 aya kadar korudu; kasada 1,04 milyar $.', 'Onaylı ilacı yok, üç ayda ~134 milyon $ zarar; gen düzenlemede ciddi yan etki riski var.', 'Ciddi güvenlik sorunu ya da onay başvurusunun 2027 ortasından sonraya kalması.',
  'Beam: drugs that fix a single letter of a gene', 'Approval filing for its sickle-cell drug is near; one dose held for up to 18 months in a liver/lung disease; $1.04B cash.', 'No approved drug, ~$134M quarterly loss; gene editing carries serious side-effect risk.', 'A serious safety problem, or the approval filing slipping past mid-2027.', 'https://www.sec.gov/Archives/edgar/data/0001745999/000119312526444454/beam-ex99_1.htm'),
'LPTH': ('yarin', 1, '7.01', '0.5', 'nakit hisse', 'LightPath: germanyumsuz kızılötesi mercek ve kamera',
  'Çin’in kısıtladığı germanyum yerine kendi camını kullanıyor; sipariş defteri rekor 132,9 milyon $, son çeyrek gelir +%38.', 'Çok küçük şirket; hisse sayısı bir yılda ~%57 arttı, tedarik gecikmesi geliri düşürdü.', 'Sipariş defterinin iki çeyrek üst üste küçülmesi ya da yeni büyük hisse satışı.',
  'LightPath: germanium-free infrared lenses and cameras', 'Uses its own glass instead of China-restricted germanium; record $132.9M backlog, last quarter revenue +38%.', 'Very small; share count rose ~57% in a year, supply delays hurt revenue.', 'Backlog shrinking two quarters in a row or another large share sale.', 'https://www.tradingview.com/news/acceswire:c7aca5e43094b:0-lightpath-technologies-reports-fiscal-2027-first-quarter-financial-results/'),
'HSAI': ('yarin', 1, '16.93', '2.6', '', 'Hesai: robotlar için lazer göz ve hareket parçası',
  'Robot sensörü satışı +%51 (91.618 adet); yeni robot hareket modülü üç ayda iki katına yaklaştı (23.405 adet). Bölümün tek kârlı şirketi.', 'Çin şirketi ve Pentagon’un “Çin askeri şirketi” listesinde; son çeyrek net kâr %68 düştü.', 'ABD’nin ticari satışı da yasaklaması ya da robot modülü satışının düşmesi.',
  'Hesai: laser eyes and motion parts for robots', 'Robot sensor sales +51% (91,618 units); its new robot motion module nearly doubled in three months (23,405 units). The only profitable company in this section.', 'A Chinese company on the Pentagon’s “Chinese military company” list; net profit fell 68% last quarter.', 'The US banning commercial sales too, or robot module sales falling.', 'https://www.sec.gov/Archives/edgar/data/0001861737/000110465926125142/tm2629463d1_ex99-1.htm'),
}

# Yarının işleri: ne gerçekleşmeli ve ne zaman belli olur (TR, EN). Tarihler şirketlerin kendi hedefleri.
GEREK = {
 'INFQ': ('30 birlikte çalışan kübiti 100’e çıkarmalı: şirket hedefi 2028.', 'Must go from 30 working logical qubits to 100: company target 2028.'),
 'XE': ('Yakıt fabrikası: hedef 2028 ilk yarı. İlk reaktör: 2030’ların başı.', 'Fuel plant: target first half of 2028. First reactor: early 2030s.'),
 'FRVO': ('İki 33 MW’lık blok daha: hedef 1 Ocak 2027. Google sahasında ilk elektrik: 2028 ortası.', 'Two more 33 MW blocks: target Jan 1, 2027. First power at the Google site: mid-2028.'),
 'BEAM': ('Orak hücre başvurusu: en erken 2026 sonu. Diğer ilacın onay çalışmasında dozlama: 2027 ilk yarı.', 'Sickle-cell filing: year-end 2026 at the earliest. Dosing in the other drug’s pivotal trial: first half of 2027.'),
 'LPTH': ('Defterdeki 110,8 milyon $’lık siparişi Eylül 2027’ye kadar teslim etmeli.', 'Must deliver $110.8M of its backlog by September 2027.'),
 'HSAI': ('Robot modülü satışı artmaya devam etmeli (her çeyrek açıklanır). Pentagon listesi kararının tarihi belli değil.', 'Robot module sales must keep rising (reported quarterly). No date for the Pentagon list decision.'),
}

RISK = dict(ark='-80.9', ark_tarih='2021-02-12 → 2022-12-28')   # ARKK (benzer tarz fon) en büyük düşüş, Yahoo düzeltilmiş kapanış


def denetle():
    """Kurallar tutmuyorsa yayın durur: toplam %100, tavanlar, sektör anahtarları, metin alanları."""
    if sum(Decimal(v[1]) for v in H.values()) != Decimal(100): raise ValueError('agresif_pf: ağırlık toplamı 100 değil')
    for t, v in H.items():
        if len(v) != 14 or v[0] not in SEKTOR: raise ValueError(f'agresif_pf: {t} kaydı bozuk')
        if Decimal(v[1]) > {'biyo': TAVAN_BIYO, 'yarin': TAVAN_YARIN}.get(v[0], TAVAN) or Decimal(v[1]) <= 0: raise ValueError(f'agresif_pf: {t} tavanı aşıyor')
        if Decimal(v[2]) <= 0 or not set(v[4].split()) <= {'nakit', 'borc', 'hisse'}: raise ValueError(f'agresif_pf: {t} fiyat/bayrak hatalı')

    if sum(Decimal(v[1]) for v in H.values() if v[0] == 'yarin') > TAVAN_YARIN_TOPLAM: raise ValueError('agresif_pf: yarının işleri toplam tavanı aşıyor')
    if set(GEREK) != {t for t, v in H.items() if v[0] == 'yarin'}: raise ValueError('agresif_pf: GEREK listesi uymuyor')


def senaryo():
    """Üç yıl sonunda portföy kaç kat olur (kötü, orta, iyi): sektör varsayımlarının ağırlıklı ortalaması."""
    pay = {k: sum(Decimal(v[1]) for v in H.values() if v[0] == k) for k in SEKTOR}
    return [str((sum(pay[k] * Decimal(SEKTOR[k][4][i]) for k in SEKTOR) / 100).quantize(Decimal('0.01'), ROUND_HALF_EVEN)) for i in range(3)]


def _kapanis(r, yedek):
    try:
        p = Decimal(str((r or {}).get('price')))
        return p if p.is_finite() and p > 0 else Decimal(yedek)
    except (InvalidOperation, TypeError, ValueError):
        return Decimal(yedek)


# Tezi bozan olay gerçekleşince elle eklenir: hisse: (gün, TR ne oldu, EN ne oldu). Ekranda "TEZ BOZULDU" yazar, bir kez bildirim gider.
# Kod bu olayları kendisi anlayamaz; günlük/haftalık haber taraması yapan kol girer.
BOZULAN = {}
TEYIT = 3        # etiket ancak bu kadar kapanış üst üste farklı çıkarsa değişir (gün gün gidip gelmesin)
PENCERE = 130    # teyitli etiketin geriye dönük hesaplandığı işlem günü sayısı (durum dosyası gerekmez)
OLAY_GUN = 3     # son bu kadar işlem gününde BEKLE'den alıma geçenler bildirim listesine girer
ETIKET = {'AL': 'AL', 'KADEMELİ AL': 'KADEMELI', 'İZLE': 'BEKLE'}


def etiket(df):
    """Teyitli alım etiketi: kural uzun_akis.oneri (Haftalık öneriler ile aynı), değişim için TEYIT kapanış gerekir.
    Döner dict(e: etiket, ham: bugünkü teyitsiz etiket, gun: etiketin başladığı gün, alima: BEKLE'den alıma son TEYIT günü, px, s50, s200, rsi) ya da 200 günden kısa geçmişte None."""
    import uzun_akis
    df = df.dropna(subset=['Close'])
    seri = []
    for i in range(max(200, len(df) - PENCERE + 1), len(df) + 1):
        tk = uzun_akis._teknik(df.iloc[:i])
        e = ETIKET.get(uzun_akis.oneri(tk))
        if e: seri.append((str(df.index[i - 1])[:10], e, tk))
    if not seri: return None
    cur, gun, alima = seri[0][1], None, None
    for i in range(TEYIT - 1, len(seri)):
        if all(x[1] != cur for x in seri[i - TEYIT + 1:i + 1]):
            yeni = seri[i][1]
            if cur == 'BEKLE': alima = seri[i][0]
            elif yeni == 'BEKLE': alima = None
            cur, gun = yeni, seri[i][0]
    son = [x[0] for x in seri[-OLAY_GUN:]]; tk = seri[-1][2]
    return dict(e=cur, ham=seri[-1][1], gun=gun, alima=alima, yeni=alima in son and seri[-1][1] != 'BEKLE', px=tk['px'], s50=tk['s50'], s200=tk['s200'], rsi=tk['rsi'])


def _etiketler(D, CUT, T):
    out = {}
    for t in T:
        try:
            df = D[t]
            out[t] = etiket(df[df.index < CUT] if CUT else df)
        except Exception as e:
            print('agresif_pf etiket', t, type(e).__name__); out[t] = None
    return out


def export(R, D=None, CUT=None, tema=()):
    """summary.json 'agresif_pf' alanı. R: analiz sonucu {t: {'price': ...}}; hisse R'de yoksa 23 Aralık fiyatı kullanılır ve `eski` işaretlenir.
    D: günlük mumlar {t: DataFrame(Close)} (alım etiketi için), CUT: bu günden önceki kapanışlar kullanılır.
    tema: Tema portföyü hisseleri; aynı etiket `tema` alanında verilir (iki portföyde aynı hisse aynı etiketi taşır)."""
    denetle()
    E = _etiketler(D, CUT, list(dict.fromkeys([*H, *tema]))) if D is not None else {}
    out = []
    for t, (s, w, px, mc, by, ad, tez, risk, boz, ad_e, tez_e, risk_e, boz_e, src) in H.items():
        r = (R or {}).get(t)
        out.append(dict(t=t, s=s, w=w, ref=float(Decimal(px)), close=float(_kapanis(r, px)), eski=not r, mc=mc, bayrak=by.split(), et=E.get(t),
                        boz=dict(zip(('gun', 'tr', 'en'), BOZULAN[t])) if t in BOZULAN else None,
                        ad=ad, tez=tez, risk=risk, bozan=boz, ad_en=ad_e, tez_en=tez_e, risk_en=risk_e, bozan_en=boz_e, src=src,
                        gerek=GEREK.get(t, ('', ''))[0], gerek_en=GEREK.get(t, ('', ''))[1]))
    return dict(asof=ASOF, uye=out, sektor=[dict(k=k, ad=v[0], ad_en=v[1], ned=v[2], ned_en=v[3]) for k, v in SEKTOR.items()], senaryo=senaryo(), risk=RISK, tema={t: E.get(t) for t in tema})


def haftalik_esitle(ag, agresif):
    """Portföylerdeki hisse Haftalık öneriler'de de varsa oradaki günlük etiketi teyitli etiketle değiştirir. Dönüş: değişen satır sayısı."""
    E = {m['t']: m['et'] for m in ag['uye']}; E.update(ag['tema']); ters = {v: k for k, v in ETIKET.items()}; n = 0
    O = (agresif or {}).get('otuz') or {}
    for x in (O.get('liste') or []) + (O.get('erken') or []):
        e = E.get(x.get('t'))
        if e and x.get('oneri') != ters[e['e']]:
            x['oneri'] = ters[e['e']]; n += 1
    return n


if __name__ == '__main__':
    import json
    x = export({}); print(len(x['uye']), x['senaryo'], len(json.dumps(x, ensure_ascii=False)) // 1024, 'KB')
