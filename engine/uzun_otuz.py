"""Seçilmiş hisseler (Uzun vade > "Seçilmiş" sekmesi) — erdem 16 Ara 2026 19:33-19:35 UTC:
"Biyoteknoloji, donanım, robotik, bellek, veri merkezi ya da başka alanlar varsa onları da tara; taradığın sektörleri ve hisseleri
sunumla paylaş, her hafta yap. 30 hisse seç, para akımına da bak hikâyeye de bak, puanla, 30 tane sırala, ayrı sekme, sektörlerini yaz."
"30'dan fazla olması gerekirse olabilir." "Biyoteknolojide özellikle yapay zekâ kullananları göz önünde bulundur."
Kurallar: yazılım alınmaz, siber güvenlik alınır (KARARLAR #13).

Puan (100) = hikâye (Claude'un 0-10 değerlendirmesi × 5, en çok 50) + para akışı (uzun_akis.puan, en çok 50; her analizde yenilenir).
Hikâye puanı ölçütleri: talebin/kıtlığın gücü ve süresi, şirketin o talepteki payı, değerlemenin hikâyeye göre makullüğü,
yapay zekâ ile bağlantı (biyoteknolojide yapay zekâyla ilaç keşfi artı puan), başarısızlık riskinin büyüklüğü.
Aday evreni her hafta yeniden taranır (16 Ara 2026: 10 sektörde 713 hisse, piyasa değeri 0,4-60 milyar $ + bellek/veri merkezi devleri).
Tahmindir, sınanmadı.
"""

OTUZ_N = 30   # gösterilen sıra; erdem: gerekirse 30'dan fazla olabilir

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
}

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
        d = AK.get(t); ap = UA.puan(d)
        fd = r.get('fd') or {}
        def _f(x):
            try: x = float(x); return x if x == x else None
            except Exception: return None
        out.append(dict(t=t, sektor=sk, hikaye=h, ne=ne, tez=tez, ne_en=ne_en, tez_en=tez_en, akis_puan=ap, puan=round(h * 5 + ap),
                        akis=(d or {}).get('isaret') or [], akis_tr=metin(d) if d else '', akis_en=metin(d, en=True) if d else '',
                        close=r.get('price'), ps=_f(fd.get('ps')), yoy=_f(fd.get('yoy')), mcap=(d or {}).get('mcap'), mtf=(r.get('ts') or {}).get('mtf')))
    out.sort(key=lambda x: (-x['puan'], -x['hikaye']))
    return dict(tarih=TARAMA['tarih'], tarama=TARAMA, sektorler=[dict(k=k, ad=a, en=e) for k, a, e in SEKTOR], liste=out[:OTUZ_N], yedek=[x['t'] for x in out[OTUZ_N:]])
