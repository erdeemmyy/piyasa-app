"""Agresif portföy (erdem, 23 Ara 2026): sektörlere bölünmüş, yüksek riskli uzun vade portföyü. Tema portföyü ekranında katlanır bölüm.
Hisseler, ağırlıklar ve senaryo çarpanları elle seçildi; sınanmış bir kural DEĞİLDİR ve geçmiş getirisi hesaplanmaz.
Ölçüler Yahoo (son bilanço), şirket haberleri `src` bağlantılarından. Para ve oranlar Decimal; yuvarlama ROUND_HALF_EVEN.
Tutar satırı (en az para) burada değil, docs/portfoy-araci.js içinde canlı fiyattan hesaplanır."""
from decimal import Decimal, ROUND_HALF_EVEN, InvalidOperation

ASOF = '2026-12-24'                       # liste ve fiyat günü (24 Ara kapanışı); pay ya da hisse değişince bütün fiyatlar aynı güne çekilir, getiri o günden başlar
TAVAN, TAVAN_BIYO = Decimal(5), Decimal(3)   # tek hisse / tek biyotek tavanı (%)
TAVAN_YARIN, TAVAN_YARIN_TOPLAM, TAVAN_ZAYIF = Decimal(2), Decimal(10), Decimal(1)   # yarının işleri: hepsi sıfırlansa portföy en çok %10 kaybeder

# anahtar: (TR ad, EN ad, TR gerekçe, EN gerekçe, (kötü, orta, iyi) 3 yıl sonunda kaç kat; Claude'un varsayımı)
SEKTOR = {
 'cip': ('Yapay zekâ donanımı ve veri merkezi', 'AI hardware and data centers', 'Veri merkezi yatırımı sürüyor; bellek, bağlantı, paketleme ve sunucu üretimi darboğazda.', 'Data-center spending continues; memory, connectivity, packaging and server building are the bottlenecks.', ('0.40', '1.35', '2.30')),
 'guc': ('Elektrik ve altyapı', 'Power and infrastructure', 'Veri merkezinin sıradaki sorunu elektrik: santral, pano, saha kurulumu ve yerinde üretim.', "Power is the data center's next problem: plants, switchgear, site building and on-site generation.", ('0.55', '1.30', '2.00')),
 'uzay': ('Uzay ve savunma', 'Space and defense', 'Uydu görüntüsü, fırlatma, insansız uçak ve sinyal istihbaratı bütçeleri büyüyor.', 'Budgets for satellite imagery, launch, drones and signals intelligence are growing.', ('0.35', '1.35', '2.60')),
 'biyo': ('Biyoteknoloji ve gen', 'Biotech and gene therapy', 'Kanser antikorları, iğne teknolojisi, kolesterol ve epilepsi ilacı, gen tedavisi ve gen düzenleme. Sonuçlar çoğu zaman ya hep ya hiç olduğu için paylar küçük.', 'Cancer antibodies, injection technology, cholesterol and epilepsy drugs, gene therapy and gene editing. Outcomes are often all or nothing, so weights are small.', ('0.35', '1.25', '2.50')),
 'tani': ('Tanı ve tıbbi cihaz', 'Diagnostics and devices', 'Kandan kanser taraması, gen testleri, yapay zekâyla kalp ve beyin tanısı, uzaktan fizik tedavi ve ilaç araştırmasına DNA ve protein ölçümü hızlı büyüyor.', 'Blood-based cancer screening, gene tests, AI heart and brain diagnosis, remote physical therapy, and DNA and protein tools for drug research are growing fast.', ('0.50', '1.30', '2.10')),
 'robot': ('Fiziksel yapay zekâ: robot ve sensör', 'Physical AI: robots and sensors', 'Robot kolu, lazer sensör, hassas motor ve insansız araç pili.', 'Robot arms, laser sensors, precision motors and batteries for unmanned vehicles.', ('0.50', '1.30', '2.20')),
 'siber': ('Siber güvenlik', 'Cybersecurity', 'Yapay zekâ ajanları yayıldıkça korunacak yer artıyor.', 'More AI agents mean more to protect.', ('0.60', '1.25', '1.80')),
 'uyg': ('Yapay zekâ uygulamaları', 'AI applications', 'Yapay zekâyı ürününe ve günlük işine koyup para kazanan şirketler. Yarısından çoğu büyük ve pahalı; küçükler tek kanala ya da birkaç ortağa bağlı.', 'Companies that earn money by putting AI into their products and daily business. Most are large and expensive; the small ones depend on one channel or a few partners.', ('0.55', '1.30', '1.90')),
 'maden': ('Kritik mineraller', 'Critical minerals', 'Çin dışı nadir toprak madeni ve mıknatıs; Çin haberlerine çok duyarlı.', 'Non-China rare-earth mining and magnets; very sensitive to China news.', ('0.30', '1.10', '2.50')),
 'yarin': ('Yarının işleri', "Tomorrow's businesses", 'Kuantum, yeni nesil nükleer, derin jeotermal, gen düzenleme, kızılötesi optik ve robot parçası. En belirsiz bölüm: çoğunun geliri küçük, işin tutup tutmayacağı yıllar sonra belli olur. Bu yüzden tek hisse en çok %2, bölüm en çok %10; hepsi sıfırlansa portföyün %10’u gider.', 'Quantum, next-generation nuclear, deep geothermal, gene editing, infrared optics and robot parts. The most uncertain section: most have little revenue and success will only be clear years from now. So 2% at most per stock and 10% in total; if all went to zero, the portfolio would lose 10%.', ('0.20', '1.00', '3.50')),
}

# hisse: (sektör, ağırlık %, ASOF günü fiyatı $, piyasa değeri milyar $, bayraklar, ad, tez, risk, bozan, ad_en, tez_en, risk_en, bozan_en, kaynak)
# bayrak: nakit = son 4 çeyrek serbest nakit akışı eksi; borc = net borç piyasa değerinin %25'inden çok; hisse = hisse sayısı bir yılda %10'dan çok arttı
H = {
'MU': ('cip', 3, '760.19', '871.8', '', 'Micron: sunucu ve cihaz belleği (DRAM, HBM, NAND)',
  'Son çeyrek gelir 63,6 milyar $ (bir yılda 4,7 kat), net kâr 47,2 milyar $; 2027 mali yılı hacminin %80’inden fazlası sözleşmeli.', 'Bellek döngüseldir: fiyat düşerse kâr çok hızlı erir; çeyrekte 13,2 milyar $ yatırım yapıyor.', 'Şirketin gelecek çeyrek gelir hedefinin bir önceki çeyreğin altına inmesi.',
  'Micron: memory for servers and devices (DRAM, HBM, NAND)', 'Last quarter revenue $63.6B (4.7x in a year), net income $47.2B; over 80% of fiscal 2027 volume is contracted.', 'Memory is cyclical: if prices fall, profit melts fast; it spends $13.2B a quarter on capex.', 'Next-quarter revenue guide below the previous quarter.', 'https://www.sec.gov/Archives/edgar/data/0000723125/000072312526000023/mu-20260903.htm'),
'CLS': ('cip', 2, '228.99', '28.7', '', 'Celestica: bulut devlerine sunucu ve ağ anahtarı üretimi',
  '2026 gelir hedefi 21, 2027 hedefi 40 milyar $; 2027 hisse başı kâr hedefi 21,50 $.', 'Üç müşteri gelirin %66’sı; 2026 nakit hedefini 600’den 460 milyon $’a indirdi, 2027’de nakit çıkışı bekliyor.', '40 milyar $’lık 2027 hedefinin düşürülmesi.',
  'Celestica: builds servers and switches for cloud giants', '2026 revenue target $21B, 2027 target $40B; 2027 EPS target $21.50.', 'Three customers are 66% of revenue; cut its 2026 cash-flow target from $600M to $460M and expects cash outflow in 2027.', 'A cut to the $40B 2027 target.', 'https://www.sec.gov/Archives/edgar/data/0001030894/000103089426000049/cls-20260930prcondensedfs.htm'),
'CRDO': ('cip', 2, '94.15', '18.3', '', 'Credo: sunucuları bağlayan kablo ve çipler',
  'Son çeyrek gelir 540 milyon $ (+%101); gelecek çeyrek hedefi 645–655 milyon $; borcu yok denecek kadar az.', 'Gelirin yarısı tek müşteriden; kâr marjı hedefi düştü, hisse ~%10 geriledi.', 'Büyük müşterilerden birinin siparişi kesmesi ya da rakibe geçmesi.',
  'Credo: cables and chips that connect servers', 'Last quarter revenue $540M (+101%); next-quarter guide $645–655M; almost no debt.', 'Half of revenue comes from one customer; margin guide was lowered and the stock fell ~10%.', 'A large customer cutting orders or moving to a rival.', 'https://www.zacks.com/stock/news/3038397/credo-q2-earnings-beat-estimates-on-ai-connectivity-demand'),
'ONTO': ('cip', 2, '168.72', '8.4', '', 'Onto Innovation: çip paketleme için ölçüm ve denetim cihazı',
  'Son çeyrek gelir 409,7 milyon $ (+%88), sipariş defteri 1,3 milyar $’ın üstünde.', 'Çip yatırımı durursa cihaz siparişi ilk kesilen kalemdir.', 'Sipariş defterinin iki çeyrek üst üste küçülmesi.',
  'Onto Innovation: inspection tools for chip packaging', 'Last quarter revenue $409.7M (+88%), backlog above $1.3B.', 'If chip spending stops, tool orders are cut first.', 'Backlog shrinking two quarters in a row.', 'https://www.sec.gov/Archives/edgar/data/0000704532/000119312526453582/onto-ex99_1.htm'),
'SNDK': ('cip', 2, '87.46', '99.2', '', 'SanDisk: veri merkezi ve cihazlar için bellek (NAND)',
  'Son çeyrek gelir 11,0 milyar $, veri merkezi geliri üç ayda %61 arttı; gelecek çeyrek hedefi 12,2–12,6 milyar $.', 'Bellek döngüseldir: YMTC’nin 4 yeni fabrikası ve 2027’de fiyat düşüşü beklentisi Aralık’ta hisseyi sert düşürdü.', 'Şirketin gelecek çeyrek gelir hedefinin bir önceki çeyreğin altına inmesi.',
  'SanDisk: memory (NAND) for data centers and devices', 'Last quarter revenue $11.0B, data-center revenue up 61% in three months; next-quarter guide $12.2–12.6B.', 'Memory is cyclical: four new YMTC plants and forecasts of falling 2027 prices hit the stock hard in December.', 'Next-quarter revenue guide below the previous quarter.', 'https://www.sandisk.com/company/newsroom/press-releases/2026/2026-10-29-sandisk-reports-fiscal-first-quarter-2027-financial-results'),
'NBIS': ('cip', 2, '95.17', '27.9', 'nakit borc hisse', 'Nebius: kiralık yapay zekâ bulutu',
  'Son çeyrek gelir 981 milyon $ (bir yılda 6,7 kat; 325 milyon $’ı tek seferlik); 2027 hedefi 12–13 milyar $.', '2027’de 40–45 milyar $ yatırım planı var; borç ve yeni hisseyle finanse ediyor.', '2027 gelir hedefinin düşmesi ya da finansman bulamaması.',
  'Nebius: AI cloud for rent', 'Last quarter revenue $981M (6.7x in a year; $325M one-off); 2027 target $12–13B.', 'Plans $40–45B capex in 2027, funded with debt and new shares.', 'A cut to the 2027 revenue target or a failed financing.', 'https://www.sec.gov/Archives/edgar/data/0001513845/000110465926126008/tm2629571d1_ex99-2.htm'),
'VST': ('guc', 2, '148.74', '50.2', 'borc', 'Vistra: nükleer ve gaz santralleri',
  'Amazon ile 20 yıllık, 1.872 MW nükleer elektrik anlaşması (21 Aralık); nakit üretiyor.', 'Net borç ~19 milyar $; elektrik fiyatı ve düzenlemeye bağlı.', 'Düzenleyicinin veri merkezine doğrudan satışı engellemesi.',
  'Vistra: nuclear and gas plants', '20-year, 1,872 MW nuclear power deal with Amazon (Dec 21); generates cash.', 'Net debt ~$19B; depends on power prices and regulation.', 'Regulators blocking direct sales to data centers.', 'https://www.sec.gov/Archives/edgar/data/0001692819/000114036126048913/ef20088225_8k.htm'),
'FPS': ('guc', 3, '23.70', '7.4', 'hisse', 'Forgent: veri merkezi ve şebeke için pano ve trafo',
  'Son çeyrek gelir 479 milyon $ (+%69); mali yıl hedefi 2,45–2,65 milyar $’a çıktı ve eldeki siparişle karşılanıyor.', 'Büyük ortak hisse satabilir; sipariş defterini artık yılda bir açıklayacak. Hisse artışının bir kısmı ortaklık yapısı dönüşümü.', 'Yıllık hedefin düşürülmesi ya da sipariş iptali.',
  'Forgent: switchgear and transformers for data centers and the grid', 'Last quarter revenue $479M (+69%); fiscal-year guide raised to $2.45–2.65B, covered by backlog.', 'Large holders may sell; it will now disclose backlog only once a year. Part of the share growth is a change in ownership structure.', 'A cut to the annual guide or cancelled orders.', 'https://www.sec.gov/Archives/edgar/data/0002080126/000208012626000045/exhibit991earningsrelease_.htm'),
'STRL': ('guc', 2, '292.81', '9.1', '', 'Sterling Infrastructure: veri merkezi arazi ve elektrik kurulumu',
  'Veri merkezi ağırlıklı birimin geliri 1,30 milyar $ (+%212); toplam iş hacmi 6,14 milyar $ (+%78).', 'Zirveden ~%70 düştü; onaylanmamış iş değişikliği alacağı 2,9’dan 29,4 milyon $’a çıktı.', 'Yeni alınan işin iki çeyrek daha yapılan işin altında kalması.',
  'Sterling Infrastructure: site and electrical work for data centers', 'E-Infrastructure revenue $1.30B (+212%); combined backlog $6.14B (+78%).', 'Down ~70% from its high; unapproved change orders rose from $2.9M to $29.4M.', 'New orders below completed work for two more quarters.', 'https://www.strlco.com/news/sterling-reports-record-third-quarter-results-and-raises-full-year-2026-guidance/'),
'POWL': ('guc', 2, '166.42', '6.2', '', 'Powell: santral, tesis ve veri merkezi için elektrik panosu',
  'Son çeyrek gelir 396,7 milyon $ (+%33), net kâr 81,5 milyon $; sipariş defteri 1,4’ten 2,7 milyar $’a çıktı, kasada 861 milyon $ var.', 'Gelirin %36’sı petrol ve gazdan; büyük projeler gecikirse çeyrekler dalgalanır.', 'Yeni siparişin iki çeyrek üst üste gelirin altında kalması.',
  'Powell: electrical switchgear for plants, industry and data centers', 'Last quarter revenue $396.7M (+33%), net income $81.5M; backlog rose from $1.4B to $2.7B, $861M cash.', '36% of revenue is oil and gas; quarters swing if large projects slip.', 'New orders below revenue two quarters in a row.', 'https://www.sec.gov/Archives/edgar/data/0000080420/000008042026000139/ex991-powlq4xfy2026earning.htm'),
'SEI': ('guc', 2, '71.05', '7.1', 'nakit borc hisse', 'Solaris: veri merkezine yerinde elektrik',
  '29 Ekim’de 15 yıllık, ~900 MW anlaşma imzaladı; yöneticiler 6 ayda 10 kez, ~1,3 milyon $ aldı.', 'Santralleri borçla kuruyor (~2,6 milyar $); en büyük sahada kiralama henüz başlamadı, hisse sayısı da arttı.', '900 MW’lık sahanın 2027 ilk yarısında başlamaması.',
  'Solaris: on-site power for data centers', 'Signed a 15-year, ~900 MW contract on Oct 29; insiders bought 10 times in 6 months, ~$1.3M.', 'Builds plants with debt (~$2.6B); leases at its largest site have not started yet, and the share count also rose.', 'The 900 MW site not starting in the first half of 2027.', 'https://www.sec.gov/Archives/edgar/data/1697500/000119312526437755/d157948d8k.htm'),
'RKLB': ('uzay', 2, '56.44', '38.5', 'nakit hisse', 'Rocket Lab: roket fırlatma ve uydu üretimi',
  'SpaceX’ten sonraki en güçlü fırlatma şirketi; kasada 4,6 milyar $, gelir %73 büyüyor.', 'Neutron’un yakıt tankında Ekim’de boşluk bulundu, ilk uçuş 2027’ye kaldı; pahalı (satışın ~44 katı).', 'Neutron’un ilk uçuşta başarısız olması ya da 2028’e kalması.',
  'Rocket Lab: launch and satellite building', 'Strongest launch company after SpaceX; $4.6B cash, revenue growing 73%.', 'Voids were found in Neutron’s tank in October, first flight moved to 2027; expensive (~44x sales).', 'Neutron failing its first flight or slipping to 2028.', 'https://investors.rocketlabcorp.com/news-releases/news-release-details/rocket-lab-provides-update-neutron-development-and-adjusts'),
'KTOS': ('uzay', 2, '33.61', '6.4', 'nakit hisse', 'Kratos: insansız savaş uçağı ve savunma sistemleri',
  'Sipariş defteri üç ayda 2,08’den 2,65 milyar $’a çıktı; Valkyrie için düşük adetli üretim siparişi aldı.', 'Kârı yok denecek kadar az; insansız uçak geliri son çeyrekte düştü.', 'Deniz Piyadeleri’nin Valkyrie’den vazgeçmesi.',
  'Kratos: unmanned combat aircraft and defense systems', 'Backlog rose from $2.08B to $2.65B in three months; won low-rate production of Valkyrie.', 'Barely profitable; drone revenue fell last quarter.', 'The Marine Corps dropping Valkyrie.', 'https://www.sec.gov/Archives/edgar/data/0001069258/000106925826000085/ktos202609278kexhibit991.htm'),
'HAWK': ('uzay', 2, '21.97', '2.2', 'nakit', 'HawkEye 360: uzaydan radyo sinyali istihbaratı',
  'Küçük şirket; son çeyrek gelir 59,3 milyon $ (+%84, satın alma hariç ~%24); çeyrekten sonra 135 milyon $ yeni sözleşme aldı.', 'Mayıs’ta halka açıldı; müşterisi devletler ve 12 aydan kısa ihbarla bırakabiliyorlar.', 'Büyük bir savunma sözleşmesinin yenilenmemesi.',
  'HawkEye 360: radio-signal intelligence from space', 'Small company; last quarter revenue $59.3M (+84%, ~24% without acquisitions); won $135M of new contracts after the quarter.', 'IPO in May; customers are governments and can leave with less than 12 months’ notice.', 'A major defense contract not being renewed.', 'https://www.sec.gov/Archives/edgar/data/0001750704/000175070426000032/exhibit991-earningsrelease.htm'),
'BKSY': ('uzay', 2, '17.80', '0.7', 'nakit hisse', 'BlackSky: uydudan anlık görüntü ve yapay zekâlı analiz',
  'Son çeyrek gelir 42,8 milyon $ (+%118), faaliyet kârı sıfırın hemen üstünde (0,4 milyon $); sipariş defteri 355 milyon $. ABD istihbarat kurumu NRO 1 Aralık’ta temel aboneliğini 3 katına çıkardı.', 'Borcu 226 milyon $, nakdine yakın. Yıl içinde yeni hisse sattı; hisse zirveden ~%65 aşağıda.', 'NRO sözleşmesinin küçülmesi ya da 2026 gelirinin 140 milyon $’ın altında kalması.',
  'BlackSky: real-time satellite images with AI analysis', 'Last quarter revenue $42.8M (+118%), operating profit just above zero ($0.4M); backlog $355M. The US intelligence agency NRO tripled its base subscription on Dec 1.', 'Debt of $226M is close to its cash. Sold new shares this year; the stock is ~65% below its high.', 'The NRO contract shrinking, or 2026 revenue below $140M.', 'https://www.sec.gov/Archives/edgar/data/1753539/000175353926000161/bksy-20260930.htm'),
'PL': ('uzay', 2, '12.57', '4.7', 'nakit hisse', 'Planet Labs: dünyayı her gün görüntüleyen uydu filosu',
  'Son çeyrek gelir 107,1 milyon $ (+%32), sipariş defteri 778 milyon $; 10 Aralık’ta Avrupalı bir savunma müşterisiyle 450 milyon €’luk sözleşme açıkladı. Kasada 785 milyon $.', 'Hâlâ zararda (çeyrekte 16,8 milyon $); yıl hedefi 430–435 milyon $ beklentinin altında kaldı, hisse zirveden ~%75 aşağıda.', 'Sipariş defterinin iki çeyrek üst üste küçülmesi.',
  'Planet Labs: a satellite fleet that images the Earth every day', 'Last quarter revenue $107.1M (+32%), backlog $778M; announced a €450M contract with a European defense customer on Dec 10. $785M cash.', 'Still loss-making ($16.8M a quarter); its $430–435M full-year guide missed expectations and the stock is ~75% below its high.', 'Backlog shrinking two quarters in a row.', 'https://www.sec.gov/Archives/edgar/data/1836833/000119312526493236/pl-20261031.htm'),
'XENE': ('biyo', 2, '52.88', '5.2', 'nakit hisse', 'Xenon: epilepsi ve depresyon ilacı azetukalner',
  'Epilepsi için FDA kararı 17 Eylül 2027’de; depresyon 3. fazı 16 Aralık’ta olumlu çıktı.', 'Tek ilaca bağlı; depresyon çalışmasında hastaların %19,8’i yan etkiden bıraktı.', 'FDA’nın epilepsi başvurusunu reddetmesi.',
  'Xenon: azetukalner for epilepsy and depression', 'FDA decision for epilepsy on Sep 17, 2027; depression Phase 3 was positive on Dec 16.', 'Depends on one drug; 19.8% quit the depression trial over side effects.', 'FDA rejecting the epilepsy filing.', 'https://www.psychiatrictimes.com/view/positive-phase-3-topline-data-on-azetukalner-for-the-treatment-of-major-depressive-disorder'),
'NAMS': ('biyo', 2, '23.15', '2.8', 'nakit', 'NewAmsterdam: hap olarak kolesterol ilacı',
  'İlacı Eylül’de Avrupa’da onaylandı; kasada 643 milyon $. Kalp krizi çalışmasının ara sonucu 2027 ilk çeyrekte.', 'Değerin çoğu bu tek çalışmaya bağlı.', 'Ara sonucun kalp krizini azalttığını göstermemesi.',
  'NewAmsterdam: a cholesterol pill', 'Approved in Europe in September; $643M cash. Interim heart-outcome result due Q1 2027.', 'Most of the value rides on this one trial.', 'Interim data not showing fewer heart events.', 'https://www.sec.gov/Archives/edgar/data/0001936258/000119312526446219/nams-ex99_1.htm'),
'HALO': ('biyo', 2, '103.28', '11.7', '', 'Halozyme: damar yolu ilaçlarını deri altı iğneye çeviren teknoloji (ENHANZE)',
  'Son çeyrek gelir 493 milyon $ (+%39), bunun 341 milyonu ilaç şirketlerinden gelen pay; nakit üretiyor ve 2026’da 400 milyon $ hisse geri aldı.', 'Patentlere bağlı: ABD’deki ilk kararlar Merck lehine (temyizde), Almanya’daki yasak 19 Kasım’da kalktı, Hollanda kararı 8 ülkede sürüyor. Borcu nakdinden ~2,2 milyar $ fazla.', 'Ana patentlerinin iptali ya da ilaç şirketlerinden gelen payın düşmeye başlaması.',
  'Halozyme: technology that turns IV drugs into under-the-skin shots (ENHANZE)', 'Last quarter revenue $493M (+39%), $341M of it royalties from drug makers; generates cash and bought back $400M of stock in 2026.', 'Depends on patents: first US rulings favored Merck (under appeal), the German ban was lifted on Nov 19, the Dutch ruling stands in 8 countries. Debt exceeds cash by ~$2.2B.', 'Core patents being invalidated or royalties starting to fall.', 'https://www.sec.gov/Archives/edgar/data/0001159036/000115903626000143/ex991q320268-k.htm'),
'CRSP': ('biyo', 2, '40.21', '3.9', 'nakit', 'CRISPR Therapeutics: gen düzenleme ilaçları',
  'Ortağı Vertex’in sattığı kan hastalığı tedavisi Casgevy çeyrekte 99 milyon $’a çıktı (üç ayda +%30). Tek dozluk kalp ilacı adayı CTX310 kandaki yağı 30 günde ortalama %63 düşürdü (10 hasta); kasada 2,28 milyar $.', 'Kendi geliri küçük (çeyrekte 12,7 milyon $), çeyrekte 111 milyon $ zarar ediyor; 587 milyon $ dönüştürülebilir borcu var. CTX310 sonucu az hastadan.', 'CTX310’da ciddi yan etki ya da Casgevy satışının iki çeyrek üst üste düşmesi.',
  'CRISPR Therapeutics: gene-editing medicines', 'Casgevy, its blood-disease therapy sold by partner Vertex, reached $99M a quarter (+30% in three months). Its one-dose heart candidate CTX310 cut blood fats by 63% on average at day 30 (10 patients); $2.28B cash.', 'Its own revenue is small ($12.7M a quarter) with a $111M quarterly loss and $587M of convertible debt. CTX310 data come from few patients.', 'A serious side effect with CTX310, or Casgevy sales falling two quarters in a row.', 'https://www.sec.gov/Archives/edgar/data/0001674416/000119312526443644/crsp-ex99_1.htm'),
'PGEN': ('biyo', 1, '4.44', '1.6', 'nakit', 'Precigen: gırtlakta tekrarlayan tümöre (RRP) gen tedavisi',
  'Papzimeos onaydan sonraki ilk tam yılında çeyrekte 72,9 milyon $ sattı (üç ayda +%37); şirket kâra ve artı nakde geçti (net 35,8 milyon $).', 'Tek ürün. Rakibi VOCERYQ (Inovio) FDA onayı aldı, 2027 başında satışa çıkıyor. Kasada 51, borçta 100 milyon $; hisse zirveden ~%48 aşağıda.', 'Papzimeos satışının bir çeyrek küçülmesi.',
  'Precigen: gene therapy for recurring airway tumors (RRP)', 'Papzimeos sold $72.9M last quarter in its first full year after approval (+37% in three months); the company turned to profit and positive cash flow (net $35.8M).', 'One product. Rival VOCERYQ (Inovio) won FDA approval and launches in early 2027. $51M cash against $100M debt; stock is ~48% below its high.', 'Papzimeos sales shrinking for one quarter.', 'https://www.sec.gov/Archives/edgar/data/0001356090/000095010326016970/dp256359_ex9901.htm'),
'GMAB': ('biyo', 2, '53.05', '32.8', '', 'Genmab: kanser antikorları (Darzalex payı ve kendi ilaçları)',
  '9 ayda gelir 3,24 milyar $ (+%22), net kâr 698 milyon $. Ekim’de iki ilacı (petosemtamab, Rina-S) 3. fazda başarılı oldu; ikisinin de ilk satışı 2027 için planlanıyor.', 'Gelirin ~%64’ü tek ilaçtan (Darzalex); bu pay 2029’da ABD patenti bitince düşmeye başlayacak. 5,0 milyar $ borcu var; epcoritamab’ın yeni ABD başvurusu Aralık’ta ertelendi.', 'Petosemtamab ya da Rina-S’nin ABD onayının reddedilmesi.',
  'Genmab: cancer antibodies (Darzalex royalties and its own drugs)', '9-month revenue $3.24B (+22%), net income $698M. Two drugs (petosemtamab, Rina-S) succeeded in Phase 3 in October; first launches of both are planned for 2027.', '~64% of revenue comes from one drug (Darzalex); that royalty starts falling when the US patent ends in 2029. $5.0B of debt; a new US filing for epcoritamab was delayed in December.', 'The US rejecting petosemtamab or Rina-S.', 'https://www.sec.gov/Archives/edgar/data/0001434265/000143426526000146/genmabinterimreportq32026.htm'),
'GH': ('tani', 3, '176.51', '23.9', 'nakit', 'Guardant Health: kandan kanser taraması ve tedavi seçimi testi',
  'Son çeyrek gelir 361,0 milyon $ (+%36). Bağırsak kanseri tarama testi Shield 83 bin adete çıktı (+%246), geliri 67,6 milyon $ (+%180); 2026 hedefi 1,36–1,37 milyar $’a yükseldi.', 'Çeyrekte 124 milyon $ zarar; 2026’da 205–220 milyon $ nakit yakacak. 1,5 milyar $ borcuna Kasım’da 550 milyon $ daha ekledi (bir kısmı eski borcu kapatmak için). Patent davasında 83,4 milyon $’a mahkûm oldu, temyize gidiyor.', 'Shield test sayısının bir çeyrek küçülmesi ya da Medicare ödemesinin kısılması.',
  'Guardant Health: blood tests for cancer screening and treatment choice', 'Last quarter revenue $361.0M (+36%). Its colon-cancer screening test Shield reached 83,000 tests (+246%) and $67.6M (+180%); 2026 guide raised to $1.36–1.37B.', '$124M quarterly loss; will burn $205–220M of cash in 2026. Added $550M of notes in November to $1.5B of debt (part of it to retire old notes). Lost a patent case for $83.4M and plans to appeal.', 'Shield volume shrinking for one quarter, or Medicare cutting its payment.', 'https://www.sec.gov/Archives/edgar/data/0001576280/000157628026000043/gh-09302026xexhibit991.htm'),
'NTRA': ('tani', 3, '313.89', '45.5', '', 'Natera: kandan kanser takibi testi',
  'Son çeyrek gelir 794 milyon $ (+%34), kanser testi sayısı +%61; yıl hedefi 3,0 milyar $’a çıktı.', 'Pahalı (satışın ~16 katı); yöneticiler 6 ayda 46 kez sattı; Guardant’a karşı 292,5 milyon $’lık davayı kaybetti (temyizde).', 'Sigortaların kanser takip testine ödemeyi kısması.',
  'Natera: blood test for cancer monitoring', 'Last quarter revenue $794M (+34%), oncology tests +61%; full-year guide raised to $3.0B.', 'Expensive (~16x sales); insiders sold 46 times in 6 months; lost a $292.5M case to Guardant (under appeal).', 'Insurers cutting payment for the monitoring test.', 'https://www.natera.com/company/news/natera-reports-third-quarter-2026-financial-results/'),
'DCTH': ('tani', 1, '20.22', '0.7', '', 'Delcath: karaciğere yüksek doz kemoterapi cihazı',
  'Son çeyrek gelir 35,1 milyon $ (+%71), kârda ve borçsuz; 33 aktif hastane (hedef en az 36), 2026 gelir hedefi 115–117 milyon $.', 'Tek ürün, küçük pazar; büyüme yeni kanser türlerine bağlı.', 'Bağırsak kanseri çalışmasının başarısız olması (ara sonuç 2027 sonu).',
  'Delcath: high-dose chemotherapy device for the liver', 'Last quarter revenue $35.1M (+71%), profitable, no debt; 33 active hospitals (target at least 36), 2026 revenue target $115–117M.', 'One product, small market; growth needs new cancer types.', 'The colorectal trial failing (interim result end of 2027).', 'https://www.sec.gov/Archives/edgar/data/0000872912/000162828026071894/dcth-q32026erex991.htm'),
'GKOS': ('tani', 3, '279.22', '16.5', '', 'Glaukos: göz tansiyonu ve kornea tedavileri',
  'Son çeyrek gelir 211 milyon $ (+%58), kâra geçti; iki yeni ürünü (iDose 76, Epioxa 53 milyon $) büyütüyor, 2027 hedefi 1 milyar $.', 'Rekor fiyatta (satışın ~24 katı); iDose için sigorta ödemesini daraltabilecek taslaklar var.', 'iDose ödemesinin kısılması ya da 2027 hedefinin düşürülmesi.',
  'Glaukos: glaucoma and cornea treatments', 'Last quarter revenue $211M (+58%), now profitable; two new products (iDose $76M, Epioxa $53M) drive growth, 2027 target $1B.', 'At a record price (~24x sales); draft rules could narrow insurance payment for iDose.', 'iDose payment being cut or the 2027 target lowered.', 'https://www.sec.gov/Archives/edgar/data/0001192448/000119312526436147/gkos-ex99_2.htm'),
'CDNA': ('tani', 2, '82.63', '4.3', '', 'CareDx: organ naklinde gen testi',
  'Son çeyrek gelir 139,4 milyon $ (+%39; 14,7 milyonu önceki dönemlerden), test sayısı +%51; 2026 hedefi 520–530 milyon $’a çıktı. Kârda, borçsuz, kasada 250 milyon $.', 'Hisse bir yılda 4 katına çıktı. Natera’nın patent davası temyizde: aleyhte biterse 96,3 milyon $ ve faiz ödeyebilir.', 'Temyizi kaybetmesi ya da Medicare’in nakil testine ödemeyi kısması.',
  'CareDx: gene tests for organ transplants', 'Last quarter revenue $139.4M (+39%; $14.7M from earlier periods), test volume +51%; 2026 guide raised to $520–530M. Profitable, no debt, $250M cash.', 'The stock quadrupled in a year. Natera’s patent case is under appeal: a loss could cost $96.3M plus interest.', 'Losing the appeal, or Medicare cutting payment for transplant tests.', 'https://www.sec.gov/Archives/edgar/data/1217234/000121723426000061/cdna-20260930.htm'),
'CAI': ('tani', 1, '16.93', '4.9', '', 'Caris: yapay zekâlı tümör profili',
  'Son çeyrek gelir 275 milyon $ (+%27), net kâr 15 milyon $; 2026 hedefi yükseldi.', '5 Kasım’da bir günde %21,6 düştü, başkanı 1 Aralık’ta hisse sattı; son çeyrekte nakit yaktı (−40 milyon $).', 'Test sayısı büyümesinin %10’un altına inmesi.',
  'Caris: AI tumor profiling', 'Last quarter revenue $275M (+27%), net income $15M; 2026 guide raised.', 'Fell 21.6% in one day on Nov 5, its president sold shares on Dec 1; burned cash last quarter (−$40M).', 'Test volume growth falling below 10%.', 'https://www.sec.gov/Archives/edgar/data/0002019410/000201941026000067/cai_ex99-1.htm'),
'TWST': ('tani', 2, '122.13', '8.3', 'nakit', 'Twist Bioscience: yapay zekâyla ilaç arayanlara DNA üretimi',
  'Son çeyrek gelir 126,6 milyon $ (+%28). Yapay zekâyla ilaç arayan müşterilerden geliri bir yılda 21,5’ten 59,1 milyon $’a çıktı, 2027 mali yılı hedefi 100 milyon $; kasada 582 milyon $.', 'Çeyrekte 20,6 milyon $ zarar. Hisse bir yılda 3,6 katına çıktı ama Ekim zirvesinden ~%40 aşağıda; satışın ~18 katı ve hisselerin ~%20’si açığa satılmış.', 'Yapay zekâ müşterilerinin gelirinin 100 milyon $ hedefinin altında kalması.',
  'Twist Bioscience: makes DNA for AI drug discovery', 'Last quarter revenue $126.6M (+28%). Revenue from AI drug-discovery customers rose from $21.5M to $59.1M in a year, with a $100M target for fiscal 2027; $582M cash.', '$20.6M quarterly loss. The stock is up 3.6x in a year but ~40% below its October high; ~18x sales, and ~20% of the shares are sold short.', 'AI drug-discovery revenue falling short of the $100M target.', 'https://www.sec.gov/Archives/edgar/data/0001581280/000158128026000053/twst-2026930xex991.htm'),
'BLLN': ('tani', 1, '94.37', '4.5', '', 'BillionToOne: hamilelik ve kanser için kan testi',
  'Son çeyrek gelir 123,0 milyon $ (+%47), net kâr 17,4 milyon $; kanser testleri 17,1 milyon $ (+%96). Yıl hedefi 460–470 milyon $’a çıktı, kasada 562 milyon $.', 'Gelirin %85’i hamilelik testinden. Illumina Mayıs’ta üç patent için dava açtı; geliri sigorta ödemelerine bağlı ve hisse zirveden ~%37 aşağıda.', 'Illumina davasını kaybetmesi ya da şirketin zarara dönmesi.',
  'BillionToOne: blood tests for pregnancy and cancer', 'Last quarter revenue $123.0M (+47%), net income $17.4M; oncology tests $17.1M (+96%). Full-year guide raised to $460–470M, $562M cash.', '85% of revenue is pregnancy tests. Illumina sued over three patents in May; revenue depends on insurers and the stock is ~37% below its high.', 'Losing the Illumina case, or the company turning loss-making.', 'https://www.sec.gov/Archives/edgar/data/0002070849/000207084926000078/a991blln-earningspressrele.htm'),
'HNGE': ('tani', 2, '131.26', '10.7', '', 'Hinge Health: yapay zekâlı hareket takibiyle uzaktan fizik tedavi',
  'Son çeyrek gelir 235 milyon $ (+%52), net kâr 57 milyon $; 2026 gelir hedefi 879–881 milyon $’a yükseldi. Migren programını 800’den fazla müşteri aldı, çoğu 2027 başında başlıyor.', 'Hisse bir yılda 2,7 kat oldu. Gelirin %86’sı aracı ortaklar üzerinden imzalanan sözleşmelerden; ortağın rakibe dönmesi satışı vurur.', 'Gelir büyümesinin %25’in altına inmesi ya da büyük bir ortağın ayrılması.',
  'Hinge Health: remote physical therapy with AI motion tracking', 'Last quarter revenue $235M (+52%), net income $57M; 2026 revenue guide raised to $879–881M. Over 800 clients signed up for its migraine program, most starting in early 2027.', 'The stock is up 2.7x in a year. 86% of revenue comes from contracts signed through partners; a partner turning to a rival would hurt sales.', 'Revenue growth falling below 25% or a large partner leaving.', 'https://www.sec.gov/Archives/edgar/data/1673743/000162828026072251/hnge-20260930.htm'),
'HTFL': ('tani', 2, '44.22', '3.9', 'nakit', 'Heartflow: kalp tomografisini yapay zekâyla okuyan test',
  'Son çeyrek gelir 72,9 milyon $ (+%57), zarar bir yılda 50,9’dan 11,5 milyon $’a indi; 2026 gelir hedefi 262–264 milyon $’a yükseldi. Yeni plak testi için Medicare ödemesi Ocak 2026’da başladı.', 'Rakibi Cleerly ile karşılıklı patent ve rekabet davaları sürüyor; klinik müşteriler arttıkça test başına fiyat düşüyor.', 'Medicare ödemesinin kesilmesi ya da gelir büyümesinin %25’in altına inmesi.',
  'Heartflow: test that reads heart CT scans with AI', 'Last quarter revenue $72.9M (+57%), loss cut from $50.9M to $11.5M in a year; 2026 revenue guide raised to $262–264M. Medicare payment for its new plaque test began in January 2026.', 'Patent and competition lawsuits with rival Cleerly run both ways; price per test falls as more clinics sign up.', 'Medicare payment being cut or revenue growth falling below 25%.', 'https://www.sec.gov/Archives/edgar/data/1464521/000146452126000171/htfl-20261112xex99_1.htm'),
'CBLL': ('tani', 1, '31.10', '1.2', 'nakit', 'Ceribell: yapay zekâyla nöbet yakalayan beyin dalgası cihazı',
  'Son çeyrek gelir 29,3 milyon $ (+%30), brüt kâr oranı %90; 747 hastane kullanıyor, çeyrekte rekor 35 yeni hastane. 2026 hedefi 115–117 milyon $.', 'Zarar bir yılda 13,5’ten 21,4 milyon $’a büyüdü. Rakibi Natus’a açtığı patent davasında karar bulunamadı.', 'Gelir büyümesinin %20’nin altına inmesi.',
  'Ceribell: brain-wave device that detects seizures with AI', 'Last quarter revenue $29.3M (+30%), gross margin 90%; used by 747 hospitals with a record 35 added in the quarter. 2026 guide $115–117M.', 'Loss grew from $13.5M to $21.4M in a year. No ruling found yet in its patent case against rival Natus.', 'Revenue growth falling below 20%.', 'https://www.sec.gov/Archives/edgar/data/0001861107/000119312526445487/cbll-ex99_1.htm'),
'ALMR': ('tani', 1, '33.97', '2.4', 'nakit', 'Alamar Biosciences: ilaç araştırması için hassas protein ölçümü',
  'Son çeyrek gelir 33,5 milyon $ (+%68), sarf malzemesi +%79; UK Biobank 80.000 örneğin ölçümü için seçti. Kasada 231 milyon $.', 'Çeyrekte 13,3 milyon $ zarar, piyasa değeri gelirinin ~21 katı. Nisan 2026’da halka açıldı, geçmişi kısa. Yapay zekâ bağı dolaylı: veriyi üretiyor.', 'Sarf malzemesi satışı büyümesinin %30’un altına inmesi.',
  'Alamar Biosciences: sensitive protein measurement for drug research', 'Last quarter revenue $33.5M (+68%), consumables +79%; UK Biobank chose it to measure 80,000 samples. $231M cash.', 'Lost $13.3M in the quarter, market value ~21x revenue. Listed in April 2026, so a short history. The AI link is indirect: it produces the data.', 'Consumables growth falling below 30%.', 'https://www.sec.gov/Archives/edgar/data/0002104204/000119312526445353/ck0002104204-ex99_1.htm'),
'NOVT': ('robot', 2, '142.19', '5.3', '', 'Novanta: robot ve tıbbi cihaz için hassas parça',
  'Son çeyrek gelir 305 milyon $ (+%23), sipariş +%29; portföyün daha sakin hissesi.', 'Büyümenin yarıdan fazlası satın almadan (organik %9,9); satın alma borcu arttı, net kâr çeyrekte 10,7’den 2,0 milyon $’a indi.', 'Organik büyümenin %5’in altına inmesi.',
  'Novanta: precision parts for robots and medical devices', 'Last quarter revenue $305M (+23%), bookings +29%; one of the calmer stocks here.', 'More than half of growth is acquired (organic 9.9%); acquisition debt rose and quarterly net income fell from $10.7M to $2.0M.', 'Organic growth falling below 5%.', 'https://www.sec.gov/Archives/edgar/data/0001076930/000119312526453760/novt-ex99_1.htm'),
'TER': ('robot', 2, '220.35', '35.3', '', 'Teradyne: çip test cihazları ve Universal Robots',
  'Son çeyrek gelir 1,31 milyar $ (+%70), net kâr 342 milyon $; robot birimi 96 milyon $ (+%28) ve kârda.', 'Gelirin çoğu robottan değil çip testinden; çip yatırımı durursa düşer.', 'Robot gelirinin iki çeyrek üst üste küçülmesi ya da gelecek çeyrek hedefinin düşmesi.',
  'Teradyne: chip testers and Universal Robots', 'Last quarter revenue $1.31B (+70%), net income $342M; robotics $96M (+28%) and profitable.', 'Most revenue is chip testing, not robots; falls if chip spending stops.', 'Robotics revenue shrinking two quarters in a row or a lower next-quarter guide.', 'https://www.sec.gov/Archives/edgar/data/0000097210/000119312526434981/ter-ex99_1.htm'),
'OUST': ('robot', 1, '28.91', '2.1', 'nakit hisse', 'Ouster: robot ve araçlar için lazer sensör',
  'Son çeyrek gelir 59,3 milyon $ (+%50, bir kısmı satın almadan); kasada 421 milyon $.', 'Hâlâ zararda (çeyrekte 14 milyon $); yaklaşık 290 milyon $’lık yeni hisse sattı.', 'Gelir büyümesinin %20’nin altına inmesi.',
  'Ouster: laser sensors for robots and vehicles', 'Last quarter revenue $59.3M (+50%, partly from an acquisition); $421M in liquidity.', 'Still loss-making ($14M a quarter); sold about $290M of new shares.', 'Revenue growth falling below 20%.', 'https://www.sec.gov/Archives/edgar/data/0001816581/000162828026069487/exhibit991-9302026.htm'),
'ALNT': ('robot', 2, '81.51', '1.4', '', 'Allient: hassas motor ve hareket parçası',
  'Son çeyrek gelir 164,4 milyon $ (+%18), net kâr 6,5’ten 15,3 milyon $’a çıktı; yeni sipariş rekor 218,1 milyon $ (+%64), defter 351,5 milyon $ (+%52).', 'Satışın çoğu sanayi, savunma ve veri merkezinden; robotların payını açıklamıyor. Borcu nakdinden ~133 milyon $ fazla.', 'Yeni siparişin iki çeyrek üst üste gelirin altında kalması.',
  'Allient: precision motors and motion parts', 'Last quarter revenue $164.4M (+18%), net income up from $6.5M to $15.3M; record orders of $218.1M (+64%), backlog $351.5M (+52%).', 'Most sales are industrial, defense and data centers; it does not disclose the robot share. Debt exceeds cash by ~$133M.', 'New orders below revenue two quarters in a row.', 'https://www.sec.gov/Archives/edgar/data/46129/000110465926122681/alnt-20260930x10q.htm'),
'AMPX': ('robot', 1, '8.23', '1.2', 'nakit hisse', 'Amprius: insansız araçlar için hafif ve güçlü pil',
  'Son çeyrek gelir 39,1 milyon $ (+%83), brüt kâr oranı %15,5’ten %26,9’a çıktı; 2026 gelir hedefi 145 milyon $’a yükseldi. ABD’de üretim için 75 milyon $’a kadar devlet desteği aldı.', 'Üretimi büyük ölçüde Çin’e bağlı. 9 ayda 48 milyon $ nakit yaktı, kasada 60,7 milyon $ var: yeni hisse satabilir.', 'Gelir büyümesinin %30’un altına inmesi ya da büyük hisse satışı.',
  'Amprius: light, powerful batteries for unmanned vehicles', 'Last quarter revenue $39.1M (+83%), gross margin up from 15.5% to 26.9%; 2026 revenue guide raised to $145M. Won up to $75M of government funding for US production.', 'Production depends heavily on China. Burned $48M in 9 months with $60.7M left: it may sell new shares.', 'Revenue growth falling below 30%, or a large share sale.', 'https://www.sec.gov/Archives/edgar/data/1899287/000189928726000071/ampx-20260930.htm'),
'S': ('siber', 2, '34.57', '11.9', '', 'SentinelOne: yapay zekâ tabanlı siber güvenlik',
  'Son çeyrek gelir 315 milyon $ (+%22), faaliyet marjı rekor %14 (düzeltilmiş); 300 milyon $ geri alım.', 'Fiyat yılın zirvesinde; satın alma söylentisi var ama teklif yok, bir yönetici 527 bin hisse satış bildirimi verdi.', 'Yıllık abonelik gelirinin büyümesinin %15’in altına inmesi.',
  'SentinelOne: AI-based cybersecurity', 'Last quarter revenue $315M (+22%), record 14% operating margin (adjusted); $300M buyback.', 'Price is at its yearly high; takeover rumors but no bid, an executive filed to sell 527k shares.', 'Recurring revenue growth falling below 15%.', 'https://www.sec.gov/Archives/edgar/data/1583708/000158370826000062/sentineloneq327exhibit991.htm'),
'NTSK': ('siber', 2, '40.01', '16.2', 'nakit', 'Netskope: bulut ve yapay zekâ kullanımı güvenliği',
  'Yıllık abonelik geliri 960 milyon $ (+%27); son çeyrekte nakit üretmeye başladı (25 milyon $); içeriden ~22 milyon $ alım.', 'Pahalı (satışın ~19 katı), hâlâ zararda, yılın zirvesinde.', 'Abonelik geliri büyümesinin %20’nin altına inmesi.',
  'Netskope: security for cloud and AI use', 'Recurring revenue $960M (+27%); turned cash-positive last quarter ($25M); ~$22M insider buying.', 'Expensive (~19x sales), still loss-making, at its yearly high.', 'Recurring revenue growth falling below 20%.', 'https://investors.netskope.com/news-releases/news-release-details/netskope-announces-strong-third-quarter-fiscal-2027-financial'),
'PLTR': ('uyg', 2, '208.16', '501.6', '', 'Palantir: devlet ve şirketler için yapay zekâ yazılımı',
  'Son çeyrek gelir 2,31 milyar $ (+%96): şirketlerden +%113, devletten +%81. Net kâr 1,13 milyar $; 2026 gelir hedefi 8,53 milyar $.', 'Çok pahalı: piyasa değeri son 12 ay gelirinin ~69 katı. Müşterilerin çoğu sözleşmeyi erken bitirebilir; basına göre yeni imzalanan iş geçen çeyrek yalnız %6 arttı.', 'Gelir büyümesinin %50’nin altına inmesi.',
  'Palantir: AI software for governments and companies', 'Last quarter revenue $2.31B (+96%): commercial +113%, government +81%. Net income $1.13B; 2026 revenue guide $8.53B.', 'Very expensive: market value is ~69x trailing 12-month revenue. Many customers can end contracts early; per press reports new deal signings grew only 6% last quarter.', 'Revenue growth falling below 50%.', 'https://www.sec.gov/Archives/edgar/data/1321655/000132165526000048/pltr-20260930.htm'),
'SNOW': ('uyg', 2, '298.45', '106.3', '', 'Snowflake: şirket verisi ve yapay zekâ platformu',
  'Son çeyrek gelir 1,74 milyar $ (+%43), ürün geliri +%45 ile hızlandı; mevcut müşteriler bir yılda %29 fazla harcadı. İmzalı iş 9,57 milyar $.', 'Çeyrekte 229 milyon $ zarar. Piyasa değeri gelirinin ~18 katı; bu yıl 4,3 milyar $ dönüştürülebilir tahvil çıkardı. Gelir kullanıma bağlı, müşteri kısınca hemen düşer.', 'Ürün geliri büyümesinin %30’un altına inmesi.',
  'Snowflake: company data and AI platform', 'Last quarter revenue $1.74B (+43%), product revenue sped up to +45%; existing customers spent 29% more over a year. Signed work $9.57B.', 'Lost $229M in the quarter. Market value is ~18x revenue; it issued $4.3B of convertible notes this year. Revenue is usage-based and drops quickly if customers cut back.', 'Product revenue growth falling below 30%.', 'https://www.sec.gov/Archives/edgar/data/1640147/000164014726000051/snow-20261031.htm'),
'SHOP': ('uyg', 2, '179.99', '231.6', '', 'Shopify: internet mağazası ve ödeme altyapısı',
  'Son çeyrek gelir 3,74 milyar $ (+%32), mağazalardan geçen satış 119 milyar $ (+%29), serbest nakit 816 milyon $. Yapay zekâ asistanlarının içinden satış yapılmasını sağlıyor.', 'Piyasa değeri gelirinin ~16 katı; brüt kâr oranı ~%48,9’dan ~%47,6’ya indi. Yapay zekâdan gelen satış henüz küçük; mağaza kredisi zararı karşılığı 9 ayda 217 milyon $.', 'Gelir büyümesinin %20’nin altına inmesi.',
  'Shopify: online store and payment infrastructure', 'Last quarter revenue $3.74B (+32%), sales through its stores $119B (+29%), free cash flow $816M. Lets stores sell inside AI assistants.', 'Market value is ~16x revenue; gross margin slipped from ~48.9% to ~47.6%. Sales coming from AI are still small; merchant-loan loss provision was $217M in 9 months.', 'Revenue growth falling below 20%.', 'https://www.sec.gov/Archives/edgar/data/0001594805/000159480526000067/exhibit991pressreleaseq320.htm'),
'DASH': ('uyg', 2, '177.34', '77.3', '', 'DoorDash: teslimat ağı, yapay zekâlı sipariş ve otonom teslimat',
  'Son çeyrek gelir 4,6 milyar $ (+%34; satın alma hariç +%23), net kâr 466 milyon $ (+%91). Sipariş alan yapay zekâ asistanını çıkardı, otonom teslimata yatırım yapıyor.', 'Instacart’ı ~17 milyar $’a alıyor; ABD Adalet Bakanlığı Aralık’ta derin inceleme başlattı, engellenirse 1,25 milyar $ ceza ödeyebilir. Hisse bir yılda ~%24 düştü.', 'Satın alma hariç gelir büyümesinin %15’in altına inmesi.',
  'DoorDash: delivery network, AI ordering and autonomous delivery', 'Last quarter revenue $4.6B (+34%; +23% without acquisitions), net income $466M (+91%). Launched an AI ordering assistant and is investing in autonomous delivery.', 'Buying Instacart for ~$17B; the US Justice Department opened an in-depth review in December, and a block could cost a $1.25B fee. The stock is down ~24% in a year.', 'Growth without acquisitions falling below 15%.', 'https://www.sec.gov/Archives/edgar/data/0001792789/000179278926000062/proddashex991-pressrelease.htm'),
'LIFE': ('uyg', 1, '46.43', '3.0', '', 'Ethos: hayat sigortasını internetten hızlı onaylayan platform',
  'Son çeyrek gelir 235 milyon $ (+%151); acente kanalı +%209 ile gelirin yarısına ulaştı.', 'Gelirin ~%88’i üç sigorta şirketinden (2025); biri ayrılırsa satış sert düşer. Net kâr bir yılda 15,9’dan 4,7 milyon $’a indi; Ocak 2026’da halka açıldı.', 'Üç büyük sigorta ortağından birinin ayrılması.',
  'Ethos: platform that approves life insurance quickly online', 'Last quarter revenue $235M (+151%); the agent channel grew 209% to half of revenue.', '~88% of revenue comes from three insurers (2025); losing one would cut sales sharply. Net income fell from $15.9M to $4.7M in a year; listed in January 2026.', 'One of the three large insurance partners leaving.', 'https://www.sec.gov/Archives/edgar/data/1788451/000119312526447279/life-20260930.htm'),
'PTRN': ('uyg', 1, '21.33', '3.8', '', 'Pattern: markaların internet satışını yapay zekâyla yöneten satıcı',
  'Son çeyrek gelir 886 milyon $ (+%38), net kâr 32 milyon $; borcu yok, kasada 352 milyon $. Amazon dışı satış +%86.', 'Gelirin %83’ü tek başına Amazon’un ABD sitesinden; Amazon kural ya da komisyon değiştirirse kâr hızla erir.', 'Amazon’un satıcı kurallarını şirketin aleyhine değiştirmesi.',
  'Pattern: seller that runs brands’ online sales with AI', 'Last quarter revenue $886M (+38%), net income $32M; no debt, $352M cash. Non-Amazon sales +86%.', '83% of revenue comes from Amazon’s US site alone; a change in Amazon’s rules or fees could melt profit quickly.', 'Amazon changing its seller rules against the company.', 'https://www.sec.gov/Archives/edgar/data/1811935/000181193526000064/ptrn-20260930.htm'),
'MP': ('maden', 2, '41.56', '7.1', 'nakit', 'MP Materials: ABD’nin nadir toprak madeni ve mıknatıs fabrikası',
  'Son çeyrek gelir 147,7 milyon $ (+%176); devlet fiyat desteği, Apple ve GM müşteri.', 'Hâlâ zararda (çeyrekte 21 milyon $); CEO zor bir yıl uyarısı yaptı. Çin haberleriyle sert oynuyor.', 'Devlet fiyat desteğinin iptali ya da ABD ile Çin’in anlaşması.',
  'MP Materials: US rare-earth mine and magnet plant', 'Last quarter revenue $147.7M (+176%); government price support, Apple and GM as customers.', 'Still loss-making ($21M a quarter); the CEO warned of a hard year. Swings sharply on China news.', 'Price support being cancelled or a US–China deal.', 'https://mpmaterials.com/news/mp-materials-reports-third-quarter-2026-results/'),
# yarının işleri: bugün gelirleri küçük ya da hiç yok; tek hisse en çok %2, toplam en çok %10 (TAVAN_YARIN)
'FRVO': ('yarin', 2, '17.28', '5.2', 'nakit', 'Fervo: derin sondajla 7/24 jeotermal elektrik',
  'İlk 33 MW 30 Eylül’de devreye girdi; 1.054 MW bağlayıcı anlaşma (~11,9 milyar $), alıcılardan biri Google.', 'Geliri yok denecek kadar az; ilk sahanın 2. aşamasında teslim tarihleri yeniden görüşülüyor (2030’ların başı bekleniyor), yeni para gerekebilir.', 'Google sahasında ilk elektriğin 2028 ortasından sonraya kalması.',
  'Fervo: round-the-clock geothermal power from deep drilling', 'First 33 MW went live on Sep 30; 1,054 MW in binding contracts (~$11.9B), Google among the buyers.', 'Almost no revenue; delivery dates for phase 2 of its first site are being renegotiated (early 2030s expected), may need new money.', 'First power at the Google site slipping past mid-2028.', 'https://www.sec.gov/Archives/edgar/data/1853868/000162828026071911/exhibit991earningsrelease1.htm'),
'LPTH': ('yarin', 2, '7.13', '0.5', 'nakit hisse', 'LightPath: germanyumsuz kızılötesi mercek ve kamera',
  'Çin’in kısıtladığı germanyum yerine kendi camını kullanıyor; defteri rekor 132,9 milyon $, son çeyrek gelir +%38, brüt kâr oranı %29,8’den %41,4’e çıktı.', 'Çok küçük şirket; hisse sayısı bir yılda ~%57 arttı, tedarik gecikmesi geliri düşürdü.', 'Sipariş defterinin iki çeyrek üst üste küçülmesi ya da yeni büyük hisse satışı.',
  'LightPath: germanium-free infrared lenses and cameras', 'Uses its own glass instead of China-restricted germanium; record $132.9M backlog, last quarter revenue +38%, gross margin up from 29.8% to 41.4%.', 'Very small; share count rose ~57% in a year, supply delays hurt revenue.', 'Backlog shrinking two quarters in a row or another large share sale.', 'https://www.tradingview.com/news/acceswire:c7aca5e43094b:0-lightpath-technologies-reports-fiscal-2027-first-quarter-financial-results/'),
'HSAI': ('yarin', 2, '17.77', '2.6', '', 'Hesai: robotlar için lazer göz ve hareket parçası',
  'Robot sensörü satışı +%51 (91.618 adet); yeni robot hareket modülü üç ayda iki katına yaklaştı (23.405 adet). Bölümün tek kârlı şirketi.', 'Pentagon’un “Çin askeri şirketi” listesinde (mahkeme Ağustos’ta usul hatası buldu, liste sürüyor); net kâr %68 düştü, çünkü geçen yıl tek seferlik gelir vardı.', 'ABD’nin ticari satışı da yasaklaması ya da robot modülü satışının düşmesi.',
  'Hesai: laser eyes and motion parts for robots', 'Robot sensor sales +51% (91,618 units); its new robot motion module nearly doubled in three months (23,405 units). The only profitable company in this section.', 'On the Pentagon’s “Chinese military company” list (a court found a due-process flaw in August, the listing stands); net profit fell 68% because last year had one-time income.', 'The US banning commercial sales too, or robot module sales falling.', 'https://www.sec.gov/Archives/edgar/data/0001861737/000110465926125142/tm2629463d1_ex99-1.htm'),
'INFQ': ('yarin', 1, '9.36', '2.1', 'nakit', 'Infleqtion: kuantum sensör, saat ve bilgisayar',
  '9 ayda gelir 32,6 milyon $ (+%57); kasada 560 milyon $, borç yok.', 'Neredeyse tek müşteriye satıyor; ürün geliri son çeyrekte 5,2’den 2,65 milyon $’a düştü, fiyatı satışın ~47 katı.', 'Gelirin 2026’daki en az 45,1 milyon $ hedefinin altında kalması ya da 100 kübit hedefinin ertelenmesi.',
  'Infleqtion: quantum sensors, clocks and computers', '9-month revenue $32.6M (+57%); $560M cash, no debt.', 'Sells almost entirely to one customer; product revenue fell from $5.2M to $2.65M last quarter, priced at ~47x sales.', 'Revenue below its 2026 target of at least $45.1M, or a delay to the 100-qubit goal.', 'https://www.sec.gov/Archives/edgar/data/0002007825/000162828026074184/infq-20260930xex991.htm'),
'XE': ('yarin', 1, '10.75', '4.1', 'nakit', 'X-Energy: yeni nesil küçük nükleer reaktör ve yakıtı',
  'ABD’de Dow sahasındaki dört reaktör için inşaat izni 9 Kasım’da çıktı; Amazon ortağı, elinde ~1,8 milyar $ var.', 'Çalışan reaktörü yok; 144 reaktörlük listenin çoğu kesin sipariş değil. Son 4 çeyrekte ~490 milyon $ nakit yaktı.', 'İşletme izninin ya da yakıt fabrikasının belirgin biçimde ertelenmesi.',
  'X-Energy: next-generation small nuclear reactors and fuel', 'US construction permit for four reactors at a Dow site came on Nov 9; Amazon is a partner, ~$1.8B in hand.', 'No working reactor; most of its 144-reactor pipeline is not firm orders. Burned ~$490M over 4 quarters.', 'A clear delay to the operating license or the fuel plant.', 'https://www.sec.gov/Archives/edgar/data/0002088896/000119312526456659/xe-20260930.htm'),
'BEAM': ('yarin', 1, '26.08', '2.7', 'nakit', 'Beam: genin tek harfini düzelten ilaçlar',
  'Orak hücre ilacı için onay başvurusu yakın; karaciğer/akciğer hastalığında tek doz etkisini 18 aya kadar korudu; kasada 1,04 milyar $.', 'Onaylı ilacı yok, üç ayda ~134 milyon $ zarar; gen düzenlemede ciddi yan etki riski var.', 'Ciddi güvenlik sorunu ya da onay başvurusunun 2027 ortasından sonraya kalması.',
  'Beam: drugs that fix a single letter of a gene', 'Approval filing for its sickle-cell drug is near; one dose held for up to 18 months in a liver/lung disease; $1.04B cash.', 'No approved drug, ~$134M quarterly loss; gene editing carries serious side-effect risk.', 'A serious safety problem, or the approval filing slipping past mid-2027.', 'https://www.sec.gov/Archives/edgar/data/0001745999/000119312526444454/beam-ex99_1.htm'),
}

# Şirket incelemesi (erdem, 24 Ara 2026: "yaptığı işleri oku, ne kadar satıyor, birden fazla müşterisi var mı"). hisse: (seviye, müşteri TR, müşteri EN)
# 3 güçlü = büyüyen gerçek satış + tek müşteriye bağlı değil + işini teslim ediyor; 2 orta = biri eksik; 1 zayıf = ürün satışı yok ya da tek müşteri %80 üstü.
# Zayıf hisse yalnız 'yarin' bölümünde ve en çok %1 tutulur. Yüzdeler son çeyreğin gelir payı (başka dönemse yazıyor), kaynak SEC 10-Q/10-K.
# 27 Ara 2026 (erdem, @Venu_7_ yazısı: yapay zekâ + biyoloji, yapay zekâdan para kazananlar): GMAB GH DASH PLTR SNOW SHOP yazıdan (son üçü için erdem 22:03 TR “Yapılsın”: yazılım kuralına yalnız bu üçü ve yalnız Agresif için istisna); TWST BLLN kolun adayı. Aynı gün geniş taramadan (erdem 23:11 TR “Ekle ekle”): HNGE HTFL CBLL ALMR LIFE PTRN.
# 24 Ara 2026 (erdem): gen, fiziksel yapay zekâ ve uzaydan küçük şirketler (piyasa değeri ~0,3–5 milyar $, günlük işlem ≥10 milyon $): CRSP PGEN CDNA ALNT AMPX BKSY PL.
INCELE = {
 'MU': (3, '2026 mali yılında %10’u geçen müşteri yok; ilk 10 müşteri gelirin yarısından fazla.', 'No customer above 10% in fiscal 2026; top 10 are over half of revenue.'),
 'CLS': (2, 'Üç büyük müşteri: %35, %17, %14.', 'Three large customers: 35%, 17%, 14%.'),
 'CRDO': (2, 'En büyük müşteri %51, ikinci %21.', 'Largest customer 51%, second 21%.'),
 'ONTO': (2, 'Birden çok çip üreticisi; paylar şirket kaynağından teyit edilemedi.', 'Several chip makers; shares could not be confirmed from company filings.'),
 'SNDK': (3, 'En büyük iki müşteri %12’şer.', 'Two largest customers at 12% each.'),
 'NBIS': (2, 'Üç büyük müşteri: %24, %21, %14 (2. çeyrek); imzalı işin ~4/5’i Microsoft ve Meta.', 'Three large customers: 24%, 21%, 14% (Q2); ~4/5 of signed work is Microsoft and Meta.'),
 'VST': (3, 'Milyonlarca abone; ayrıca Amazon ve Meta ile imzalı uzun anlaşma.', 'Millions of retail customers, plus signed long-term deals with Amazon and Meta.'),
 'FPS': (3, '%10’u geçen müşteri yok.', 'No customer above 10%.'),
 'STRL': (3, '2025’te %10’u geçen müşteri yok.', 'No customer above 10% in 2025.'),
 'POWL': (3, '%10’u geçen müşteri yok.', 'No customer above 10%.'),
 'SEI': (2, 'Tek müşteri %63 (2. çeyrek); iki yeni büyük sözleşme imzalı ama henüz gelir yazmıyor.', 'One customer 63% (Q2); two new large contracts are signed but not yet earning.'),
 'RKLB': (2, 'Gelirin %42’si ABD devletinden; defterde 117 fırlatma var.', '42% of revenue is the US government; 117 launches in backlog.'),
 'KTOS': (2, '~%71’i ABD devleti (birçok ayrı sözleşme), ~%19’u yurt dışı.', '~71% US government (many separate contracts), ~19% international.'),
 'HAWK': (2, 'Dört büyük müşteri: %16, %14, %12, %11.', 'Four large customers: 16%, 14%, 12%, 11%.'),
 'BKSY': (2, 'Gelirin %50’si ABD devletinden; sonraki ikisi %16 ve %11.', '50% of revenue is the US government; the next two are 16% and 11%.'),
 'PL': (2, 'En büyük iki müşteri %17 ve %10 (basından; şirket raporundan teyit edilemedi).', 'Two largest customers at 17% and 10% (from press; not confirmed in the filing).'),
 'XENE': (2, 'Satışı yok; ilaç onay bekliyor.', 'No sales yet; the drug awaits approval.'),
 'NAMS': (2, 'Avrupa satışı tek ortakta (Menarini); kendi satışı yok.', 'European sales through one partner (Menarini); no sales of its own.'),
 'HALO': (2, 'Üç büyük ortak: %41, %17, %16 (2025); satışta on ilaç.', 'Three large partners: 41%, 17%, 16% (2025); ten drugs on the market.'),
 'CRSP': (2, 'Tek ortak: satışı Vertex yapıyor. 750’den fazla hasta tedaviye başladı.', 'One partner: Vertex does the selling. Over 750 patients have started treatment.'),
 'PGEN': (2, '500’den fazla hasta; satışın neredeyse tamamı tek dağıtıcı üzerinden gidiyor.', 'Over 500 patients; almost all sales go through one distributor.'),
 'GMAB': (2, 'Tek büyük ortak: gelirin ~%67’si Johnson & Johnson’dan (9 ay).', 'One large partner: ~67% of revenue from Johnson & Johnson (9 months).'),
 'GH': (2, 'En büyük ödeyen %28 (adı açıklanmıyor); ayrıca çok sayıda sigorta ve ilaç şirketi.', 'Largest payer 28% (name not disclosed); plus many insurers and drug makers.'),
 'NTRA': (3, '%10’u geçen sigorta tek: Medicare %16,9.', 'Only one payer above 10%: Medicare at 16.9%.'),
 'DCTH': (2, '33 hastane; en büyük ikisi %18 ve %14.', '33 hospitals; the two largest at 18% and 14%.'),
 'GKOS': (3, '2025’te %10’u geçen müşteri yok.', 'No customer above 10% in 2025.'),
 'CDNA': (2, 'Gelirin %31’i Medicare’den; kalanı çok sayıda sigorta ve hastane.', '31% of revenue is Medicare; the rest is many insurers and hospitals.'),
 'CAI': (2, 'Üç büyük sigorta: %35, %14, %12.', 'Three large payers: 35%, 14%, 12%.'),
 'TWST': (2, '2026 mali yılında ~4.100 müşteri; en büyüğünün payı teyit edilemedi.', '~4,100 customers in fiscal 2026; the largest one’s share could not be confirmed.'),
 'BLLN': (2, 'Çok sayıda sigorta; en büyüğünün payı teyit edilemedi.', 'Many insurers; the largest one’s share could not be confirmed.'),
 'HNGE': (3, '%10’u geçen müşteri yok.', 'No customer above 10%.'),
 'HTFL': (2, 'Çok sayıda hastane ve klinik; en büyüğünün payı teyit edilemedi.', 'Many hospitals and clinics; the largest one’s share could not be confirmed.'),
 'CBLL': (2, '747 hastane; en büyüğünün payı teyit edilemedi.', '747 hospitals; the largest one’s share could not be confirmed.'),
 'ALMR': (2, 'Gelirin ~%49’u ilaç şirketleri, ~%44’ü üniversiteler; en büyük müşterinin payı teyit edilemedi.', '~49% of revenue is drug makers, ~44% universities; the largest customer’s share could not be confirmed.'),
 'NOVT': (2, 'En büyük iki müşteri %12 ve %11 (2025).', 'Two largest customers at 12% and 11% (2025).'),
 'TER': (3, 'En büyük üç müşteri %19, %12, %10 (2025).', 'Three largest customers at 19%, 12%, 10% (2025).'),
 'OUST': (2, 'En büyük müşteri %15 (geçen yıl %36).', 'Largest customer 15% (36% a year ago).'),
 'ALNT': (3, '2025’te %10’u geçen müşteri yok.', 'No customer above 10% in 2025.'),
 'AMPX': (2, 'Üç müşteri gelirin %49’u.', 'Three customers are 49% of revenue.'),
 'S': (3, '100 bin $ üstü 1.754 müşteri (+%12); en büyük bayinin payı teyit edilemedi.', '1,754 customers above $100k (+12%); largest distributor’s share not confirmed.'),
 'NTSK': (3, '%10’u geçen müşteri yok; en büyük bayi %14.', 'No customer above 10%; largest reseller 14%.'),
 'PLTR': (3, '1.090 müşteri; %10’u geçen yok.', '1,090 customers; none above 10%.'),
 'SNOW': (3, '%10’u geçen müşteri yok.', 'No customer above 10%.'),
 'SHOP': (3, 'Çok sayıda mağaza; en büyüğünün payı teyit edilemedi.', 'Many merchants; the largest one’s share could not be confirmed.'),
 'DASH': (3, 'Çeyrekte 993 milyon sipariş; milyonlarca tüketici ve işletme.', '993 million orders in the quarter; millions of consumers and merchants.'),
 'LIFE': (2, 'Üç sigorta şirketi: %38, %36, %14 (2025).', 'Three insurers: 38%, 36%, 14% (2025).'),
 'PTRN': (2, '275’ten fazla marka; satışın %83’ü Amazon’un ABD sitesinde.', 'Over 275 brands; 83% of sales are on Amazon’s US site.'),
 'MP': (2, 'Dört müşteri: %33, %23, %21, %12.', 'Four customers: 33%, 23%, 21%, 12%.'),
 'FRVO': (2, 'İmzalı alıcısı birden çok, Google bunlardan biri; satış 2028’e kadar küçük.', 'Several signed buyers, Google among them; sales stay small until 2028.'),
 'LPTH': (2, 'En büyük üç müşteri %24, %7, %6.', 'Three largest customers at 24%, 7%, 6%.'),
 'HSAI': (2, 'En büyük müşteri %15 (2025; önceki yıl %34).', 'Largest customer 15% (2025; 34% the year before).'),
 'INFQ': (1, 'Tek müşteri %81; gelirin %89’u devletten.', 'One customer 81%; 89% of revenue from government.'),
 'XE': (1, 'Ürün satışı yok; geliri devlet desteği ve hizmet.', 'No product sales; income is government support and services.'),
 'BEAM': (1, 'Satışı yok.', 'No sales.'),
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
    if set(INCELE) != set(H) or any(len(v) != 3 or v[0] not in (1, 2, 3) for v in INCELE.values()): raise ValueError('agresif_pf: INCELE listesi uymuyor')
    if any(v[0] == 1 and (H[t][0] != 'yarin' or Decimal(H[t][1]) > TAVAN_ZAYIF) for t, v in INCELE.items()): raise ValueError('agresif_pf: zayıf hisse kuralı bozuldu')
    if set(GEREK) != {t for t, v in H.items() if v[0] == 'yarin'}: raise ValueError('agresif_pf: GEREK listesi uymuyor')


def senaryo():
    """Üç yıl sonunda portföy kaç kat olur (kötü, orta, iyi): sektör varsayımlarının ağırlıklı ortalaması."""
    pay = {k: sum(Decimal(v[1]) for v in H.values() if v[0] == k) for k in SEKTOR}
    return [str((sum(pay[k] * Decimal(SEKTOR[k][4][i]) for k in SEKTOR) / 100).quantize(Decimal('0.01'), ROUND_HALF_EVEN)) for i in range(3)]


def _kapanis(r):
    """Son kapanış; kayıt yoksa ya da fiyat boş, 0, eksi, sonsuz veya bozuksa None. ASOF fiyatı güncel fiyat yerine konmaz (yoksa getiri %0 görünür)."""
    try:
        p = Decimal(str((r or {}).get('price')))
        return p if p.is_finite() and p > 0 else None
    except (InvalidOperation, AttributeError, TypeError, ValueError):
        return None


# Tezi bozan olay gerçekleşince elle eklenir: hisse: (gün, TR ne oldu, EN ne oldu). Ekranda "TEZ BOZULDU" yazar, bir kez bildirim gider.
# Kod bu olayları kendisi anlayamaz; günlük/haftalık haber taraması yapan kol girer.
BOZULAN = {}
SURUM = 2        # veri biçimi. 2: fiyatı olmayan hissede close None, eski True. Önceki çıktıda (alan yok) close=ref konuyordu; ekran o veride getiri göstermez.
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
    """summary.json 'agresif_pf' alanı. R: analiz sonucu {t: {'price': ...}}; geçerli fiyatı olmayan hissede `close` None, `eski` True olur; ekran onu getiriye katmaz ve eksik olduğunu yazar.
    D: günlük mumlar {t: DataFrame(Close)} (alım etiketi için), CUT: bu günden önceki kapanışlar kullanılır.
    tema: Tema portföyü hisseleri; aynı etiket `tema` alanında verilir (iki portföyde aynı hisse aynı etiketi taşır)."""
    denetle()
    E = _etiketler(D, CUT, list(dict.fromkeys([*H, *tema]))) if D is not None else {}
    out = []
    for t, (s, w, px, mc, by, ad, tez, risk, boz, ad_e, tez_e, risk_e, boz_e, src) in H.items():
        p = _kapanis((R or {}).get(t))
        out.append(dict(t=t, s=s, w=w, ref=float(Decimal(px)), close=None if p is None else float(p), eski=p is None, mc=mc, bayrak=by.split(), et=E.get(t),
                        boz=dict(zip(('gun', 'tr', 'en'), BOZULAN[t])) if t in BOZULAN else None,
                        ad=ad, tez=tez, risk=risk, bozan=boz, ad_en=ad_e, tez_en=tez_e, risk_en=risk_e, bozan_en=boz_e, src=src,
                        inc=INCELE[t][0], mus=INCELE[t][1], mus_en=INCELE[t][2],
                        gerek=GEREK.get(t, ('', ''))[0], gerek_en=GEREK.get(t, ('', ''))[1]))
    return dict(surum=SURUM, asof=ASOF, uye=out, sektor=[dict(k=k, ad=v[0], ad_en=v[1], ned=v[2], ned_en=v[3]) for k, v in SEKTOR.items()], senaryo=senaryo(), risk=RISK, tema={t: E.get(t) for t in tema})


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
