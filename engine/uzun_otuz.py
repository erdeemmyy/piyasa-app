"""Seçilmiş hisseler (Uzun vade > "Seçilmiş" sekmesi) — erdem 16 Ara 2026 19:33-19:35 UTC:
"Biyoteknoloji, donanım, robotik, bellek, veri merkezi ya da başka alanlar varsa onları da tara; taradığın sektörleri ve hisseleri
sunumla paylaş, her hafta yap. 30 hisse seç, para akımına da bak hikâyeye de bak, puanla, 30 tane sırala, ayrı sekme, sektörlerini yaz."
"30'dan fazla olması gerekirse olabilir." "Biyoteknolojide özellikle yapay zekâ kullananları göz önünde bulundur."
Kurallar: yazılım alınmaz, siber güvenlik alınır (KARARLAR #13).

Puan (100) = hikâye 35 (Claude'un 0-10 değerlendirmesi × 3,5) + para akışı 30 (uzun_akis.puan × 0,6) + temel 35 (uzun_akis.temel_puan:
büyüme 8, değerleme 8, analist hedefi 7, 200 gün trendi 6, bilanço 6, açığa satış >%20 −2). İlk sürüm (16 Ara 19:45): hikâye 50 + akış 50, 30 hisse.
Hikâye puanı ölçütleri: talebin/kıtlığın gücü ve süresi, şirketin o talepteki payı, değerlemenin hikâyeye göre makullüğü,
yapay zekâ ile bağlantı (biyoteknolojide yapay zekâyla ilaç keşfi artı puan), başarısızlık riskinin büyüklüğü.
Aday evreni her hafta yeniden taranır (16 Ara 2026: 10 sektörde 713 hisse, piyasa değeri 0,4-60 milyar $ + bellek/veri merkezi devleri).
Tahmindir, sınanmadı.
"""

OTUZ_N = 60   # erdem 16 Ara 19:55 UTC: "başka parametreleri de işin içine kat ve 60 hisse falan olsun"

SEKTOR = [('biyotek', 'Biyoteknoloji (yapay zekâ öncelikli)', 'Biotech (AI-driven first)'),
          ('cip', 'Çip ve bellek', 'Chips and memory'),
          ('donanim', 'Donanım, optik ve kuantum', 'Hardware, optics and quantum'),
          ('veri', 'Veri merkezi', 'Data centers'),
          ('robot', 'Robotik', 'Robotics'),
          ('enerji', 'Enerji ve elektrik', 'Energy and power'),
          ('uzay', 'Uzay ve savunma', 'Space and defense'),
          ('maden', 'Kritik maden', 'Critical minerals'),
          ('medikal', 'Medikal cihaz ve tanı', 'Medical devices and diagnostics'),
          ('siber', 'Siber güvenlik', 'Cybersecurity')]

# t: (sektör, hikâye 0-10, ne yapıyor TR, hikâye TR, ne yapıyor EN, hikâye EN)
HIKAYE = {
 # Biyoteknoloji — yapay zekâ kullananlar öne
 'ABCL': ('biyotek', 7, 'AbCellera: yapay zekâ ile antikor keşfi; kendi ilaçları klinikte.', 'Yapay zekâyla ilaç keşfi platformu kendi ilaçlarına dönüyor; yöneticiler 6 ayda ~2,2 milyon $ aldı. Risk: ilk klinik sonuçlar.', 'AbCellera: AI-driven antibody discovery; own drugs in the clinic.', 'AI discovery platform turning into its own pipeline; insiders bought ~$2.2M in 6 months. Risk: first clinical readouts.'),
 'RXRX': ('biyotek', 7, 'Recursion: yapay zekâ ve otomatik laboratuvarla ilaç keşfi (NVIDIA ortaklığı).', 'Sektörün en büyük yapay zekâ ilaç keşfi platformu; 2026-27 klinik sonuçları dönüm noktası. Risk: nakit yakımı, sonuçlar zayıf kalırsa sert düşüş.', 'Recursion: drug discovery with AI and automated labs (NVIDIA partner).', 'Largest AI drug discovery platform; 2026-27 clinical readouts are the turning point. Risk: cash burn, sharp drop on weak data.'),
 'TEM': ('biyotek', 7, 'Tempus AI: genetik test ve klinik verisiyle yapay zekâ tabanlı kanser tanısı ve ilaç araştırma verisi.', 'Dünyanın en büyük klinik-genetik veri kümelerinden biri, yapay zekâ modelleri ilaç şirketlerine satılıyor. Risk: kârlılık, yüksek içeriden satış.', 'Tempus AI: AI-based cancer diagnostics and drug-research data from genomic and clinical records.', 'One of the largest clinical-genomic datasets, sold to pharma for AI models. Risk: profitability, heavy insider selling.'),
 'SMMT': ('biyotek', 8, 'Summit Therapeutics: PD-1 ve VEGF\'i birlikte hedefleyen kanser ilacı ivonesimab.', 'Akciğer kanserinde Keytruda\'ya rakip olabilecek ilaç; büyük ilaç şirketleri bu sınıfa milyarlar ödüyor. Risk: ABD onayı ve küresel çalışma sonuçları.', 'Summit Therapeutics: ivonescimab, a cancer drug hitting PD-1 and VEGF together.', 'Could rival Keytruda in lung cancer; big pharma is paying billions for this class. Risk: US approval and global trial results.'),
 'GMAB': ('biyotek', 7, 'Genmab: antikor ilaçları (Darzalex telifi, kendi kanser ilaçları).', 'Kârlı, nakit zengini biyoteknoloji; yeni ilaçlarla telif bağımlılığını azaltıyor. Hacim 4 kat. Risk: telif sürelerinin bitmesi.', 'Genmab: antibody drugs (Darzalex royalties, own cancer drugs).', 'Profitable, cash-rich biotech cutting royalty dependence with new drugs. Volume 4x. Risk: royalty expiries.'),
 'KOD': ('biyotek', 6, 'Kodiak Sciences: göz hastalıkları (yaşa bağlı makula dejenerasyonu) için uzun etkili ilaç.', 'Son 6 ayda içeriden ~125 milyon $ alım ve 6 kat hacim; faz 3 sonuçları beklentisi. Risk: tek ilaca bağlı, ikili sonuç.', 'Kodiak Sciences: long-acting drug for retinal disease (wet AMD).', '~$125M of insider buying and 6x volume in 6 months ahead of phase 3 data. Risk: single-drug, binary outcome.'),
 'CBIO': ('biyotek', 6, 'Crescent Biopharma: PD-1/VEGF sınıfında kanser ilaçları geliştiren genç şirket.', 'Summit\'in açtığı sınıfta takipçi; içeriden 22 milyon $ alım, üç işaret birden. Risk: erken aşama, nakit ihtiyacı.', 'Crescent Biopharma: young company developing PD-1/VEGF-class cancer drugs.', 'Fast follower in the class Summit opened; $22M insider buying, all three signals. Risk: early stage, funding needs.'),
 # Çip ve bellek
 'SNDK': ('cip', 8, 'SanDisk: NAND flaş bellek ve veri merkezi SSD\'leri.', 'Yapay zekâ veri merkezlerinde bellek kıtlığı; ileriye dönük F/K ~2,6. Bridgewater ve Renaissance aldı. Risk: bellek döngüsü döndüğünde kâr hızla düşer.', 'SanDisk: NAND flash and data-center SSDs.', 'Memory shortage in AI data centers; forward P/E ~2.6. Bridgewater and Renaissance bought. Risk: earnings fall fast when the cycle turns.'),
 'MU': ('cip', 8, 'Micron: yapay zekâ için yüksek bant genişlikli bellek (HBM), DRAM ve NAND.', 'HBM kıtlığı 2027-28\'e uzuyor; ileriye dönük F/K ~4. Büyük fonların en büyük pozisyonlarından. Risk: döngü tepesi.', 'Micron: high-bandwidth memory (HBM), DRAM and NAND for AI.', 'HBM shortage extending into 2027-28; forward P/E ~4. A top position of big funds. Risk: cycle peak.'),
 'CRDO': ('cip', 8, 'Credo: veri merkezi bağlantı kabloları (AEC) ve yüksek hızlı bağlantı çipleri.', 'Sunucular arası bağlantı darboğazı; hisse ~%46 düştü, ileriye dönük F/K ~9. Risk: büyük müşteriye bağımlılık.', 'Credo: active electrical cables and high-speed connectivity chips for data centers.', 'Server-to-server connectivity bottleneck; stock down ~46%, forward P/E ~9. Risk: customer concentration.'),
 'ALAB': ('cip', 8, 'Astera Labs: yapay zekâ sunucularında çipleri birbirine bağlayan anahtar ve yeniden zamanlayıcılar.', 'Raf ölçeğinde bağlantı standardı olma yolunda; en büyük 10 kurumun 9\'u ekledi. Risk: değerleme, rekabet.', 'Astera Labs: switches and retimers connecting chips inside AI servers.', 'On track to be a rack-scale connectivity standard; 9 of top 10 institutions added. Risk: valuation, competition.'),
 'AAOI': ('cip', 7, 'Applied Optoelectronics: veri merkezi optik alıcı-vericileri, ABD\'de üretim.', 'Optik talebi arzı aşıyor; ileriye dönük F/K ~9. Risk: fabrika gecikmeleri, müşteri yoğunluğu.', 'Applied Optoelectronics: data-center optical transceivers, made in the US.', 'Optical demand exceeding supply; forward P/E ~9. Risk: factory delays, customer concentration.'),
 'LSCC': ('cip', 6, 'Lattice: düşük güçlü FPGA çipleri (uç yapay zekâ, sunucu yönetimi).', 'Üç işaret birden (hacim 1,7 kat, kurumlar ve yönetici alımı). Risk: F/S ~30, pahalı.', 'Lattice: low-power FPGA chips (edge AI, server management).', 'All three signals (volume 1.7x, institutions and insider buying). Risk: P/S ~30, expensive.'),
 # Donanım, optik, kuantum
 'COHR': ('donanim', 8, 'Coherent: optik alıcı-verici, lazer ve silisyum karbür; veri merkezi optiği.', 'Yöneticiler son 6 ayda ~53 milyon $ hisse aldı; 1,6T optik geçişi. Risk: borç, döngüsel endüstriyel iş.', 'Coherent: optical transceivers, lasers and silicon carbide; data-center optics.', 'Insiders bought ~$53M in 6 months; 1.6T optics transition. Risk: debt, cyclical industrial business.'),
 'TTMI': ('donanim', 7, 'TTM Technologies: yapay zekâ sunucu devre kartları ve savunma RF parçaları.', 'İçeriden 7 alım (~4 milyon $), ileriye dönük F/K ~8. Risk: düşük marj.', 'TTM Technologies: AI server circuit boards and defense RF parts.', '7 insider buys (~$4M), forward P/E ~8. Risk: low margins.'),
 'IONQ': ('donanim', 7, 'IonQ: iyon tuzaklı kuantum bilgisayar ve kuantum ağ.', 'Kuantumda gelir üreten öncü; kurumlar ekliyor. Risk: F/S ~36, ticari kuantum zamanlaması belirsiz.', 'IonQ: trapped-ion quantum computers and quantum networking.', 'Revenue-generating quantum leader; institutions adding. Risk: P/S ~36, timing of commercial quantum.'),
 # Veri merkezi
 'NBIS': ('veri', 8, 'Nebius: yapay zekâ bulutu (GPU kiralama), Microsoft ve Meta sözleşmeleri.', 'Gelir 5 kat büyüyor; kurumlar ve yöneticiler alıyor. Risk: yoğun yatırım ve borç ihtiyacı.', 'Nebius: AI cloud (GPU rental) with Microsoft and Meta contracts.', 'Revenue growing ~5x; institutions and insiders buying. Risk: heavy capex and funding needs.'),
 'VRT': ('veri', 8, 'Vertiv: veri merkezi soğutma (sıvı soğutma) ve güç altyapısı.', 'Her yeni yapay zekâ veri merkezinin zorunlu harcaması; büyüme %61, ileriye dönük F/K ~18. Risk: işaret yok, para henüz dönmedi.', 'Vertiv: data-center cooling (liquid) and power infrastructure.', 'A must-buy for every new AI data center; growth 61%, forward P/E ~18. Risk: no signals yet.'),
 'DLR': ('veri', 6, 'Digital Realty: veri merkezi gayrimenkulü (GYO).', 'Yapay zekâ kapasitesi kiralaması; kurumlar ekliyor. Risk: faiz, yavaş büyüme.', 'Digital Realty: data-center real estate (REIT).', 'Leasing AI capacity; institutions adding. Risk: rates, slower growth.'),
 # Robotik
 'SYM': ('robot', 7, 'Symbotic: depo otomasyonu robotları (Walmart).', 'Kurumlar ve yöneticiler alıyor; Walmart\'ın robot dönüşümü. Risk: tek büyük müşteri.', 'Symbotic: warehouse automation robots (Walmart).', 'Institutions and insiders buying; Walmart\'s robot rollout. Risk: one big customer.'),
 'TER': ('robot', 7, 'Teradyne: çip test cihazları ve Universal Robots kolları (Anthropic MHS ortağı).', 'Yapay zekâ çip testi + ajanlarla yönetilen robotlar. Risk: işaret yok, test döngüsü.', 'Teradyne: chip testers and Universal Robots arms (Anthropic MHS partner).', 'AI chip test + agent-run robots. Risk: no signals, test cycle.'),
 'ISRG': ('robot', 7, 'Intuitive Surgical: da Vinci cerrahi robotları.', 'Cerrahi robotun tartışmasız lideri. Risk: pahalı, işaret yok.', 'Intuitive Surgical: da Vinci surgical robots.', 'Undisputed surgical robot leader. Risk: expensive, no signals.'),
 # Enerji
 'CEG': ('enerji', 8, 'Constellation: ABD\'nin en büyük nükleer santral işletmecisi.', 'Veri merkezlerine nükleer elektrik sözleşmeleri; kurumlar ve yönetici alımı. Risk: düzenleme.', 'Constellation: largest US nuclear plant operator.', 'Nuclear power contracts with data centers; institutions and an insider buying. Risk: regulation.'),
 'FPS': ('enerji', 7, 'Forgent Power Solutions: veri merkezi ve şebeke elektrik dağıtım ekipmanı.', 'En büyük 10 kurumun 10\'u ekledi, CEO aldı, ileriye dönük F/K ~11. Risk: yeni halka arz, döngü.', 'Forgent Power Solutions: electrical distribution gear for data centers and the grid.', 'All top 10 institutions added, CEO bought, forward P/E ~11. Risk: recent IPO, cycle.'),
 'BEP': ('enerji', 6, 'Brookfield Renewable: hidro, rüzgâr, güneş; Microsoft ve Google ile uzun sözleşmeler.', 'Para girişi ve kurum alımı; temiz elektrik talebi. Risk: faiz, borç.', 'Brookfield Renewable: hydro, wind, solar; long contracts with Microsoft and Google.', 'Money flowing in and institutions adding; clean-power demand. Risk: rates, debt.'),
 'OKLO': ('enerji', 6, 'Oklo: küçük modüler nükleer reaktör (henüz gelir yok).', 'En büyük 10 kurumun 10\'u ekledi; hisse ~%53 düştü. Risk: lisans ve ilk reaktör zamanlaması, gelir yok.', 'Oklo: small modular nuclear reactors (no revenue yet).', 'All top 10 institutions added; stock down ~53%. Risk: licensing and first-reactor timing, no revenue.'),
 'FLNC': ('enerji', 6, 'Fluence: şebeke ölçeğinde batarya depolama.', 'F/S ~0,5, kurumlar ve yöneticiler alıyor. Risk: zayıf marj, gelir düştü.', 'Fluence: grid-scale battery storage.', 'P/S ~0.5, institutions and insiders buying. Risk: thin margins, revenue fell.'),
 # Uzay ve savunma
 'RKLB': ('uzay', 9, 'Rocket Lab: roket fırlatma (Neutron) ve uydu üretimi.', 'SpaceX dışında en güçlü uzay şirketi; Neutron fırlatması dönüm noktası. Risk: işaret zayıf, değerleme.', 'Rocket Lab: launch (Neutron) and satellite manufacturing.', 'Strongest space company outside SpaceX; Neutron launch is the turning point. Risk: weak signals, valuation.'),
 'BETA': ('uzay', 7, 'BETA Technologies: elektrikli uçak ve şarj ağı.', 'Kurumlar ve yönetici alımı; elektrikli havacılık. Risk: F/S ~64, sertifikasyon.', 'BETA Technologies: electric aircraft and charging network.', 'Institutions and an insider buying; electric aviation. Risk: P/S ~64, certification.'),
 'KTOS': ('uzay', 7, 'Kratos: insansız savaş uçakları, hipersonik ve uydu yer sistemleri.', 'Savunma bütçesinin insansız sistemlere kayması; yönetici alımı. Risk: pahalı.', 'Kratos: unmanned combat aircraft, hypersonics and satellite ground systems.', 'Defense budgets shifting to drones; insider buying. Risk: expensive.'),
 # Kritik maden
 'MP': ('maden', 8, 'MP Materials: ABD\'nin nadir toprak madeni ve mıknatıs üretimi (Savunma Bakanlığı ortaklığı).', 'Çin dışı nadir toprak tedariki; devlet taban fiyat garantisi. Risk: Çin politikası.', 'MP Materials: US rare-earth mine and magnet production (DoD partnership).', 'Non-China rare-earth supply; government price floor. Risk: China policy.'),
 'USAR': ('maden', 6, 'USA Rare Earth: ABD\'de nadir toprak mıknatıs fabrikası ve maden projesi.', 'Kurumlar ve yöneticiler alıyor; hisse ~%71 düştü. Risk: üretim öncesi, seyrelme.', 'USA Rare Earth: US rare-earth magnet plant and mine project.', 'Institutions and insiders buying; stock down ~71%. Risk: pre-production, dilution.'),
 'UUUU': ('maden', 6, 'Energy Fuels: uranyum ve nadir toprak işleme.', 'CEO ~1 milyon $ aldı; nükleer ve nadir toprak ikili hikâye. Risk: emtia fiyatları.', 'Energy Fuels: uranium and rare-earth processing.', 'CEO bought ~$1M; dual nuclear and rare-earth story. Risk: commodity prices.'),
 # Medikal
 'NTRA': ('medikal', 8, 'Natera: kan testiyle kanser takibi (Signatera) ve doğum öncesi genetik test.', 'Hızlı büyüyen, pazar lideri; para girişi var. Risk: geri ödeme, değerleme.', 'Natera: blood-based cancer monitoring (Signatera) and prenatal genetic tests.', 'Fast-growing market leader; money flowing in. Risk: reimbursement, valuation.'),
 'SENS': ('medikal', 6, 'Senseonics: deri altına takılan 1 yıllık şeker ölçer.', 'Üç işaret birden; yeni nesil cihaz onayı. Risk: küçük, zarar ediyor.', 'Senseonics: implanted one-year glucose monitor.', 'All three signals; next-gen device approval. Risk: small, loss-making.'),
 'AXGN': ('medikal', 6, 'Axogen: sinir onarımı için biyolojik greft.', 'Para girişi, en büyük 10 kurumun 9\'u ekledi; büyüme %26. Risk: pahalı.', 'Axogen: biologic grafts for nerve repair.', 'Money flowing in, 9 of top 10 institutions added; growth 26%. Risk: expensive.'),
 'GKOS': ('medikal', 7, 'Glaukos: glokom (göz tansiyonu) implantları ve tedavileri.', 'Para girişi; yeni ilaç salan implant satışı hızlanıyor (büyüme %67). Risk: geri ödeme.', 'Glaukos: glaucoma implants and therapies.', 'Money flowing in; drug-eluting implant sales accelerating (growth 67%). Risk: reimbursement.'),
 # Siber güvenlik
 'NTSK': ('siber', 7, 'Netskope: bulut ve yapay zekâ kullanımı için güvenlik (SASE).', 'Üç işaret birden: hacim 3,7 kat, kurumlar ve ~22 milyon $ içeriden alım. Risk: yeni halka arz, pahalı.', 'Netskope: security for cloud and AI usage (SASE).', 'All three signals: volume 3.7x, institutions and ~$22M insider buying. Risk: recent IPO, expensive.'),
 'S': ('siber', 7, 'SentinelOne: yapay zekâ tabanlı siber güvenlik; yapay zekâ ajanlarının güvenliği.', 'F/S ~10 (rakiplerin yarısından az), para girişi ve kurum alımı. Risk: kârlılık.', 'SentinelOne: AI-based security; securing AI agents.', 'P/S ~10 (under half of peers), money flowing in and institutions adding. Risk: profitability.'),
 'CRWD': ('siber', 8, 'CrowdStrike: uç nokta ve bulut güvenliğinde lider.', 'En büyük 10 kurumun 10\'u ekledi. Risk: F/S ~42, çok pahalı.', 'CrowdStrike: leader in endpoint and cloud security.', 'All top 10 institutions added. Risk: P/S ~42, very expensive.'),
 'ATEN': ('siber', 6, 'A10 Networks: veri merkezi ağ güvenliği ve DDoS koruması.', 'Para girişi ve kurum alımı; büyüme %23. Risk: küçük ölçek.', 'A10 Networks: data-center network security and DDoS protection.', 'Money flowing in and institutions adding; growth 23%. Risk: small scale.'),
 # 16 Ara 19:55 UTC genişletme (60 hisse)
 'NAMS': ('biyotek', 7, 'NewAmsterdam Pharma: kalp-damar için ağızdan alınan kolesterol ilacı obicetrapib.', 'Geç aşama, büyük pazar; kurumlar ve yöneticiler alıyor, analist hedefi ~2 kat. Risk: kalp olayları çalışmasının sonucu.', 'NewAmsterdam Pharma: oral cholesterol drug obicetrapib for heart disease.', 'Late stage, huge market; institutions and insiders buying, analyst target ~2x. Risk: cardiovascular outcomes trial.'),
 'DYN': ('biyotek', 7, 'Dyne Therapeutics: kas hastalıkları (DMD, DM1) için hedefli oligonükleotit ilaçları.', 'Hızlandırılmış onay başvurusu yolunda; kurumlar ve yöneticiler alıyor. Risk: onay ve güvenlik verisi.', 'Dyne Therapeutics: targeted oligonucleotide drugs for muscle diseases (DMD, DM1).', 'On the path to accelerated approval filings; institutions and insiders buying. Risk: approval and safety data.'),
 'IMTX': ('biyotek', 6, 'Immatics: katı tümörlere karşı T hücresi tedavileri (PRAME hedefli).', 'Melanomda faz 3; hisse ~%31 düştü, analist hedefi ~2,5 kat. Risk: faz 3 sonucu, nakit.', 'Immatics: T-cell therapies against solid tumors (PRAME-targeted).', 'Phase 3 in melanoma; stock down ~31%, analyst target ~2.5x. Risk: phase 3 outcome, cash.'),
 'INSM': ('biyotek', 7, 'Insmed: akciğer hastalıkları; bronşektazi ilacı brensocatib onaylı ve satışta.', 'Yeni onaylı ilaçla gelir ~3,7 katına çıktı; para girişi var. Risk: pahalı, beklenti yüksek.', 'Insmed: lung diseases; bronchiectasis drug brensocatib approved and selling.', 'Revenue up ~3.7x on the new drug; money flowing in. Risk: expensive, high expectations.'),
 'KYMR': ('biyotek', 7, 'Kymera: hastalık yapan proteinleri parçalayan ağızdan ilaçlar (iltihap, alerji).', 'Ağızdan iğne etkisinde ilaç hedefi; büyük stratejik alım (6 ayda ~625 milyon $). Risk: faz 2 sonuçları, pahalı.', 'Kymera: oral drugs that degrade disease-causing proteins (inflammation, allergy).', 'Aiming for injectable-level effect in a pill; large strategic buying (~$625M in 6 months). Risk: phase 2 data, expensive.'),
 'QGEN': ('medikal', 6, 'Qiagen: moleküler test örnek hazırlama ve tanı sistemleri.', 'Kârlı, istikrarlı; para girişi ve kurum alımı. Risk: yavaş büyüme (%3).', 'Qiagen: sample prep and molecular diagnostics systems.', 'Profitable and steady; money flowing in and institutions adding. Risk: slow growth (3%).'),
 'VCYT': ('medikal', 6, 'Veracyte: kanser tanısında genomik testler (tiroid, prostat, akciğer).', 'Kârlı, net nakit, para girişi ve kurum alımı. Risk: geri ödeme.', 'Veracyte: genomic tests for cancer diagnosis (thyroid, prostate, lung).', 'Profitable, net cash, money flowing in and institutions adding. Risk: reimbursement.'),
 'GRAL': ('medikal', 7, 'GRAIL: tek kan testiyle 50\'den fazla kanser türünü erken tarama (Galleri).', 'FDA onayı gelirse tarama pazarı açılır; para girişi var. Risk: onay, geri ödeme, açığa satış %14.', 'GRAIL: single blood test screening for 50+ cancers (Galleri).', 'FDA approval would open the screening market; money flowing in. Risk: approval, reimbursement, short interest 14%.'),
 'SGHT': ('medikal', 5, 'Sight Sciences: glokom ve kuru göz için cerrahi cihazlar.', 'Para girişi güçlü, hisse 200 gün ortalamasının 2 katı. Risk: zarar ediyor, analist hedefi fiyatın altında.', 'Sight Sciences: surgical devices for glaucoma and dry eye.', 'Strong money flow, stock 2x its 200-day average. Risk: loss-making, analyst target below price.'),
 'WDC': ('cip', 8, 'Western Digital: veri merkezi sabit diskleri (yapay zekâ verisi depolama).', 'Disk kıtlığı ve fiyat artışı; ileriye dönük F/K ~9, analist hedefi +%66. Risk: döngü.', 'Western Digital: data-center hard drives (storing AI data).', 'Drive shortage and price increases; forward P/E ~9, analyst target +66%. Risk: cycle.'),
 'STX': ('cip', 8, 'Seagate: yüksek kapasiteli sabit diskler (HAMR teknolojisi).', 'Yapay zekâ verisi depolama talebi; ileriye dönük F/K ~9, Druckenmiller aldı. Risk: döngü, içeriden satış.', 'Seagate: high-capacity hard drives (HAMR technology).', 'AI data storage demand; forward P/E ~9, Druckenmiller bought. Risk: cycle, insider selling.'),
 'TSEM': ('cip', 7, 'Tower Semiconductor: dökümhane; veri merkezi optiği için silisyum fotonik üretimi.', 'Silisyum fotonik kapasitesi büyüyor; hisse ~%34 düştü, analist hedefi ~2 kat. Risk: İsrail riski.', 'Tower Semiconductor: foundry making silicon photonics for data-center optics.', 'Silicon photonics capacity growing; stock down ~34%, analyst target ~2x. Risk: Israel exposure.'),
 'NVMI': ('cip', 6, 'Nova: çip üretiminde ölçüm ve süreç kontrol cihazları.', 'Gelişmiş paketleme ve 2 nm ölçümü; kurumlar ekliyor. Risk: çip yatırım döngüsü.', 'Nova: metrology and process-control tools for chipmaking.', 'Advanced packaging and 2nm metrology; institutions adding. Risk: chip capex cycle.'),
 'LITE': ('donanim', 8, 'Lumentum: veri merkezi lazerleri ve optik bileşenler (Marvell ile birleşiyor).', 'Optik darboğaz; gelir ~2,4 kat, ileriye dönük F/K ~16. Risk: birleşme entegrasyonu.', 'Lumentum: data-center lasers and optical components (merging with Marvell).', 'Optics bottleneck; revenue ~2.4x, forward P/E ~16. Risk: merger integration.'),
 'CIEN': ('donanim', 7, 'Ciena: veri merkezleri arası optik ağ ekipmanı.', 'Yapay zekâ veri merkezlerini birbirine bağlama talebi; ileriye dönük F/K ~15. Risk: işaret yok, içeriden satış.', 'Ciena: optical networking between data centers.', 'Demand to link AI data centers; forward P/E ~15. Risk: no signals, insider selling.'),
 'IREN': ('veri', 6, 'IREN: Kanada ve Avustralya\'da kendi enerjili yapay zekâ bulutu ve veri merkezleri.', 'Microsoft sözleşmesi, 20 milyar $ sipariş defteri; hisse ~%69 düştü, analist hedefi ~4 kat. Risk: borç 10 milyar $, açığa satış %32.', 'IREN: AI cloud and data centers with own power in Canada and Australia.', 'Microsoft contract, $20B backlog; stock down ~69%, analyst target ~4x. Risk: $10B debt, short interest 32%.'),
 'NVT': ('enerji', 7, 'nVent: veri merkezi sıvı soğutma ve elektrik bağlantı ürünleri.', 'Kurumlar ve yöneticiler alıyor; büyüme %44, ileriye dönük F/K ~16. Risk: döngü.', 'nVent: data-center liquid cooling and electrical connection products.', 'Institutions and insiders buying; growth 44%, forward P/E ~16. Risk: cycle.'),
 'VST': ('enerji', 8, 'Vistra: nükleer ve gaz santralleri, veri merkezlerine elektrik.', 'Yönetici alımı, ileriye dönük F/K ~14, analist hedefi +%52. Risk: borç.', 'Vistra: nuclear and gas plants, power for data centers.', 'Insider buying, forward P/E ~14, analyst target +52%. Risk: debt.'),
 'TLN': ('enerji', 7, 'Talen Energy: Amazon veri merkezine bağlı nükleer santral sahibi.', 'Gelir ~2 kat, ileriye dönük F/K ~12. Risk: borç, düzenleme.', 'Talen Energy: owns the nuclear plant feeding an Amazon data center.', 'Revenue ~2x, forward P/E ~12. Risk: debt, regulation.'),
 'BE': ('enerji', 7, 'Bloom Energy: veri merkezlerine sahada elektrik üreten yakıt hücreleri.', 'Gelir ~2,4 kat; şebeke beklemeden elektrik. Risk: pahalı (F/S ~15), para akışı zayıf.', 'Bloom Energy: fuel cells generating on-site power for data centers.', 'Revenue ~2.4x; power without waiting for the grid. Risk: expensive (P/S ~15), weak money flow.'),
 'ASTS': ('uzay', 8, 'AST SpaceMobile: telefonlara doğrudan uzaydan geniş bant (BlueBird uyduları).', 'Hisse ~%66 düştü, analist hedefi ~2,4 kat; yöneticiler alıyor. Risk: uydu fırlatma takvimi, açığa satış %25.', 'AST SpaceMobile: space-based broadband straight to phones (BlueBird satellites).', 'Stock down ~66%, analyst target ~2.4x; insiders buying. Risk: launch schedule, short interest 25%.'),
 'LUNR': ('uzay', 6, 'Intuitive Machines: Ay iniş ve uzay altyapısı hizmetleri (NASA).', 'Gelir ~5 kat, F/S ~2; hisse ~%54 düştü. Risk: görev başarısızlığı, açığa satış %24.', 'Intuitive Machines: lunar landing and space infrastructure services (NASA).', 'Revenue ~5x, P/S ~2; stock down ~54%. Risk: mission failure, short interest 24%.'),
 'LEU': ('maden', 7, 'Centrus: ABD\'nin tek yerli uranyum zenginleştirme şirketi (HALEU yakıtı).', 'Rusya yasağı ve yeni reaktörler; hisse ~%57 düştü, analist hedefi ~2 kat. Risk: devlet sözleşmeleri, açığa satış %31.', 'Centrus: the only US-owned uranium enrichment company (HALEU fuel).', 'Russian ban and new reactors; stock down ~57%, analyst target ~2x. Risk: government contracts, short interest 31%.'),
 'ZS': ('siber', 7, 'Zscaler: sıfır güven bulut güvenliği; yapay zekâ ajanlarının erişim güvenliği.', 'Para girişi var; net nakit. Risk: pahalı (ileri F/K ~46), analist hedefi fiyatta.', 'Zscaler: zero-trust cloud security; securing AI agents\' access.', 'Money flowing in; net cash. Risk: expensive (forward P/E ~46), analyst target at price.'),
 'OSPN': ('siber', 5, 'OneSpan: dijital kimlik doğrulama ve e-imza güvenliği (bankalar).', 'Küçük, kârlı, ucuz (F/S ~3,6); para girişi ve kurum alımı. Risk: yavaş büyüme.', 'OneSpan: digital authentication and e-signature security (banks).', 'Small, profitable, cheap (P/S ~3.6); money flowing in and institutions adding. Risk: slow growth.'),
 'OKTA': ('siber', 6, 'Okta: kimlik güvenliği (çalışan ve yapay zekâ ajanı girişleri).', 'Para girişi; net nakit. Risk: kurumlar azaltıyor, büyüme yavaşladı.', 'Okta: identity security (logins for staff and AI agents).', 'Money flowing in; net cash. Risk: institutions trimming, growth slowed.'),
}

# Haftalık öneri listesi (erdem 16 Ara 2026 20:36 UTC: "bunları yatırım tavsiyesi olarak ver, haftada bir güncelle,
# yanlarına teknik ve açıklama yaz, uzun vadede uygun bir isimle göster"). Üyelik ve sıra haftada bir (haftalık görev) yenilenir;
# teknik durum, para akışı ve temel her analizde güncellenir. Boşsa liste her analizde puana göre kurulur.
SECIM = dict(tarih='2026-12-16', liste=[
    'SENS', 'NTSK', 'MU', 'CBIO', 'NTRA', 'SNDK', 'CRDO', 'WDC', 'FPS', 'LITE',
    'BETA', 'LSCC', 'SMMT', 'CEG', 'SYM', 'NAMS', 'RKLB', 'ABCL', 'S', 'STX',
    'GMAB', 'INSM', 'IMTX', 'VST', 'GKOS', 'DYN', 'QGEN', 'ALAB', 'COHR', 'NBIS',
    'AAOI', 'TTMI', 'GRAL', 'NVT', 'KOD', 'UUUU', 'ATEN', 'OSPN', 'TSEM', 'AXGN',
    'VCYT', 'VRT', 'CRWD', 'KTOS', 'SGHT', 'MP', 'BEP', 'ASTS', 'IONQ', 'KYMR',
    'TLN', 'TER', 'USAR', 'OKTA', 'ZS', 'BE', 'LUNR', 'NVMI', 'LEU', 'RXRX'])

TARAMA = dict(tarih='2026-12-16', sektor_say=dict(biyotek=196, cip=55, donanim=66, veri=45, robot=44, enerji=35, uzay=45, maden=46, medikal=100, siber=81), toplam=713)


def liste(R, AK, metin):
    """R: analiz satırları (fiyat, F/S, büyüme), AK: uzun_akis.cek sonucu. Puan sırasıyla en çok OTUZ_N hisse."""
    try:
        import uzun_secim as US
    except Exception:
        US = None
    import uzun_akis as UA
    out = []
    for t, (sk, h, ne, tez, ne_en, tez_en) in HIKAYE.items():
        r = R.get(t) or {}
        if US and US.yazilim(t): continue
        d = AK.get(t); ap = UA.puan(d); tp, tpar = UA.temel_puan(d) if d else (0, {})
        tm = (d or {}).get('temel') or {}
        tk = (d or {}).get('teknik')
        fd = r.get('fd') or {}
        def _f(x):
            try: x = float(x); return x if x == x else None
            except Exception: return None
        out.append(dict(t=t, sektor=sk, hikaye=h, ne=ne, tez=tez, ne_en=ne_en, tez_en=tez_en, akis_puan=ap, temel_puan=tp, temel_par=tpar, puan=round(h * 3.5 + ap * 0.6 + tp),
                        buyume=tm.get('buyume'), fpe=tm.get('fpe'), hedef=tm.get('hedef'), trend=tm.get('trend'), aciga=tm.get('aciga'),
                        net_nakit=None if tm.get('nakit') is None else (tm.get('nakit') or 0) - (tm.get('borc') or 0),
                        akis=(d or {}).get('isaret') or [], akis_tr=metin(d) if d else '', akis_en=metin(d, en=True) if d else '',
                        close=r.get('price'), ps=_f(fd.get('ps')) if fd.get('ps') is not None else tm.get('ps'), yoy=_f(fd.get('yoy')), mcap=(d or {}).get('mcap'), mtf=(r.get('ts') or {}).get('mtf'),
                        _tk=tk, teknik=tk, teknik_tr=UA.teknik_metin(tk), teknik_en=UA.teknik_metin(tk, en=True)))
    sira = {t: i for i, t in enumerate(SECIM.get('liste') or [])}
    if sira:
        out.sort(key=lambda x: (x['t'] not in sira, sira.get(x['t'], 0), -x['puan'], -x['hikaye']))
        n = min(OTUZ_N, sum(1 for x in out if x['t'] in sira))
    else:
        out.sort(key=lambda x: (-x['puan'], -x['hikaye'])); n = OTUZ_N
    for x in out:
        x['oneri'] = UA.oneri(x.pop('_tk', None))
    return dict(tarih=SECIM.get('tarih') if sira else TARAMA['tarih'], haftalik=bool(sira), tarama=TARAMA, sektorler=[dict(k=k, ad=a, en=e) for k, a, e in SEKTOR], liste=out[:n], yedek=[x['t'] for x in out[n:]])
