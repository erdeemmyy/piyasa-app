WL="DELL AAOI AEHR ONDS META MSFT ORCL SOFI SPCX TEM RKLB CRWV NBIS MU NVDA SNDK SKHY AXON AXTI HPE ARM QCOM KLAC ALAB SHAZ KTOS AMKR GLW GOOGL INTC LUNR NTLA VST CEG BE AMZN SNOW NOW PLTR TSM TSLA UBER AMD FSLR RDDT AVGO EOSE PENG FPS TWST CRDO OUST CRM CRWD ANET CSCO AAPL MSTR ASTS NFLX IREN MRVL ABNB HOOD UUUU SMCI COIN IONQ CRCL NVTS OKLO LLY LITE IBM AMAT ASML MRNA RGTI ISRG MP GEV WMT AVAV TER COHR PANW CIFR NOK OSCR ZETA CAT VSAT RBRK USAR TE MXL FCEL GE SDGR CIEN WULF PATH DDOG SHOP RBLX PL ALB MCHP ILMN VICR SIMO DRAM NASA ARKK ARKG CBRS DAL TSAT APH GLD".split()
# Claude'un kendi tarama evreni (Nasdaq-100 + donanım + yapay zeka + robotik + biyoteknoloji), izleme listesi dışındakiler
SCAN_SECTOR={'COST': 'Nasdaq-100', 'TMUS': 'Nasdaq-100', 'PEP': 'Nasdaq-100', 'AZN': 'Nasdaq-100', 'LIN': 'Nasdaq-100', 'ADBE': 'Nasdaq-100', 'INTU': 'Nasdaq-100', 'TXN': 'Nasdaq-100', 'AMGN': 'Nasdaq-100', 'BKNG': 'Nasdaq-100', 'PDD': 'Nasdaq-100', 'HON': 'Nasdaq-100', 'CMCSA': 'Nasdaq-100', 'GILD': 'Nasdaq-100', 'ADP': 'Nasdaq-100', 'LRCX': 'Nasdaq-100', 'ADI': 'Nasdaq-100', 'VRTX': 'Nasdaq-100', 'SBUX': 'Nasdaq-100', 'MELI': 'Nasdaq-100', 'MDLZ': 'Nasdaq-100', 'CTAS': 'Nasdaq-100', 'FTNT': 'Nasdaq-100', 'DASH': 'Nasdaq-100', 'MAR': 'Nasdaq-100', 'PYPL': 'Nasdaq-100', 'ORLY': 'Nasdaq-100', 'SNPS': 'Nasdaq-100', 'CDNS': 'Nasdaq-100', 'REGN': 'Nasdaq-100', 'ROP': 'Nasdaq-100', 'WDAY': 'Nasdaq-100', 'CSX': 'Nasdaq-100', 'ADSK': 'Nasdaq-100', 'PCAR': 'Nasdaq-100', 'NXPI': 'Nasdaq-100', 'CHTR': 'Nasdaq-100', 'MNST': 'Nasdaq-100', 'AEP': 'Nasdaq-100', 'TTD': 'Nasdaq-100', 'FAST': 'Nasdaq-100', 'ROST': 'Nasdaq-100', 'PAYX': 'Nasdaq-100', 'KDP': 'Nasdaq-100', 'CPRT': 'Nasdaq-100', 'EA': 'Nasdaq-100', 'ODFL': 'Nasdaq-100', 'BKR': 'Nasdaq-100', 'GEHC': 'Nasdaq-100', 'VRSK': 'Nasdaq-100', 'KHC': 'Nasdaq-100', 'FANG': 'Nasdaq-100', 'CTSH': 'Nasdaq-100', 'EXC': 'Nasdaq-100', 'XEL': 'Nasdaq-100', 'CCEP': 'Nasdaq-100', 'TEAM': 'Nasdaq-100', 'IDXX': 'Nasdaq-100', 'LULU': 'Nasdaq-100', 'ZS': 'Nasdaq-100', 'ON': 'Nasdaq-100', 'GFS': 'Nasdaq-100', 'BIIB': 'Nasdaq-100', 'WBD': 'Nasdaq-100', 'TTWO': 'Nasdaq-100', 'CDW': 'Nasdaq-100', 'DXCM': 'Nasdaq-100', 'MDB': 'Nasdaq-100', 'APP': 'Nasdaq-100', 'TRI': 'Nasdaq-100', 'FN': 'Donanım/Yarı iletken', 'SMTC': 'Donanım/Yarı iletken', 'MPWR': 'Donanım/Yarı iletken', 'ENTG': 'Donanım/Yarı iletken', 'ONTO': 'Donanım/Yarı iletken', 'NVMI': 'Donanım/Yarı iletken', 'CAMT': 'Donanım/Yarı iletken', 'FORM': 'Donanım/Yarı iletken', 'MTSI': 'Donanım/Yarı iletken', 'SITM': 'Donanım/Yarı iletken', 'RMBS': 'Donanım/Yarı iletken', 'WDC': 'Donanım/Yarı iletken', 'STX': 'Donanım/Yarı iletken', 'NTAP': 'Donanım/Yarı iletken', 'PSTG': 'Donanım/Yarı iletken', 'VRT': 'Donanım/Yarı iletken', 'CLS': 'Donanım/Yarı iletken', 'JBL': 'Donanım/Yarı iletken', 'KEYS': 'Donanım/Yarı iletken', 'LSCC': 'Donanım/Yarı iletken', 'QRVO': 'Donanım/Yarı iletken', 'SWKS': 'Donanım/Yarı iletken', 'CRUS': 'Donanım/Yarı iletken', 'ACMR': 'Donanım/Yarı iletken', 'UCTT': 'Donanım/Yarı iletken', 'ICHR': 'Donanım/Yarı iletken', 'AI': 'Yapay zeka', 'SOUN': 'Yapay zeka', 'BBAI': 'Yapay zeka', 'QBTS': 'Yapay zeka', 'ETN': 'Yapay zeka', 'SMR': 'Yapay zeka', 'TLN': 'Yapay zeka', 'APLD': 'Yapay zeka', 'NET': 'Yapay zeka', 'ESTC': 'Yapay zeka', 'S': 'Yapay zeka', 'DOCN': 'Yapay zeka', 'CORZ': 'Yapay zeka', 'ROK': 'Robotik/Otomasyon', 'SYM': 'Robotik/Otomasyon', 'CGNX': 'Robotik/Otomasyon', 'ZBRA': 'Robotik/Otomasyon', 'EMR': 'Robotik/Otomasyon', 'PRCT': 'Robotik/Otomasyon', 'SERV': 'Robotik/Otomasyon', 'JOBY': 'Robotik/Otomasyon', 'ACHR': 'Robotik/Otomasyon', 'PTC': 'Robotik/Otomasyon', 'NOVT': 'Robotik/Otomasyon', 'AUR': 'Robotik/Otomasyon', 'MBLY': 'Robotik/Otomasyon', 'HSAI': 'Robotik/Otomasyon', 'PONY': 'Robotik/Otomasyon', 'RR': 'Robotik/Otomasyon', 'GXO': 'Robotik/Otomasyon', 'ALNY': 'Biyoteknoloji', 'ARGX': 'Biyoteknoloji', 'INSM': 'Biyoteknoloji', 'BNTX': 'Biyoteknoloji', 'NTRA': 'Biyoteknoloji', 'EXEL': 'Biyoteknoloji', 'INCY': 'Biyoteknoloji', 'NBIX': 'Biyoteknoloji', 'BMRN': 'Biyoteknoloji', 'SRPT': 'Biyoteknoloji', 'UTHR': 'Biyoteknoloji', 'IONS': 'Biyoteknoloji', 'EXAS': 'Biyoteknoloji', 'HALO': 'Biyoteknoloji', 'MDGL': 'Biyoteknoloji', 'CRSP': 'Biyoteknoloji', 'BEAM': 'Biyoteknoloji', 'VKTX': 'Biyoteknoloji', 'AXSM': 'Biyoteknoloji', 'RVMD': 'Biyoteknoloji', 'CYTK': 'Biyoteknoloji', 'PCVX': 'Biyoteknoloji', 'LEGN': 'Biyoteknoloji', 'ASND': 'Biyoteknoloji', 'KRYS': 'Biyoteknoloji', 'TGTX': 'Biyoteknoloji', 'ACAD': 'Biyoteknoloji', 'RYTM': 'Biyoteknoloji', 'SMMT': 'Biyoteknoloji', 'CELC': 'Biyoteknoloji', 'NUVL': 'Biyoteknoloji', 'VERA': 'Biyoteknoloji', 'IDYA': 'Biyoteknoloji', 'DNLI': 'Biyoteknoloji', 'APGE': 'Biyoteknoloji', 'WVE': 'Biyoteknoloji', 'ABSI': 'Biyoteknoloji'}
SCAN=list(SCAN_SECTOR)

MACRO=['QQQ','SPY','SLV','BTC-USD']   # GLD izleme listesinde
# ---- geniş tarama: sektör evreni (likidite filtresi run_an'da: fiyat > 5$, 20g ort. hacim > 20M$) ----
_SECT={
 'Uzay/Savunma':"SPCX HONA RKLB LUNR ASTS PL SPCE RDW BKSY SATS IRDM VSAT GSAT KRMN FLY VOYG SPIR LMT NOC RTX GD LHX BA HII TDG HEI TXT KTOS AVAV MRCY LDOS BAH CACI SAIC AXON ESLT DRS ATRO CW WWD HXL BWXT RCAT UMAC ONDS",
 'Biyoteknoloji':"NTRA KYMR IRON VRDN XNCR AMGN GILD VRTX REGN BIIB MRNA BNTX ALNY ARWR IOVA NTLA EDIT RXRX SANA TWST ROIV APLS SRRK MRUS IMVT XENE PTGX ACLX VCEL RARE FOLD ALKS JAZZ ARQT PRAX TVTX KYMR ARVN CRNX DYN VIR NVAX OCUL ADMA CPRX LGND BBIO GERN AGIO ZLAB ONC HRMY MIRM SNDX ERAS CGON INSM ARGX NTRA EXEL INCY NBIX BMRN SRPT UTHR IONS HALO MDGL CRSP BEAM VKTX AXSM RVMD CYTK PCVX LEGN ASND KRYS TGTX ACAD RYTM CELC NUVL VERA IDYA DNLI APGE WVE ABSI",
 'Robotik/Otomasyon':"ISRG TER ROK SYM CGNX ZBRA EMR PRCT SERV JOBY ACHR PTC NOVT AUR MBLY HSAI PONY RR GXO OUST AEVA ARBE INVZ NNDM SSYS DDD PRLB NDSN PATH TSLA KITT",
 'Donanım':"AAPL DELL HPQ HPE SMCI ANET CSCO LOGI CRSR SONO GRMN TRMB KEYS GLW APH TEL CIEN LITE COHR IPGP FN JBL FLEX CLS SANM PLXS VIAV CALX EXTR UI VRT AAOI",
 'Bellek/Depolama':"MU WDC STX SNDK NTAP PSTG SIMO RMBS PENG NTNX BOX DBX",
 'Yazılım':"MSFT ORCL CRM NOW ADBE INTU SNOW PLTR DDOG CRWD PANW ZS NET MDB TEAM WDAY ADSK CDNS SNPS HUBS VEEV TYL FICO DOCU ZM OKTA TWLO GTLB ESTC U APP RBLX SHOP TTD BILL PCOR MNDY TOST AFRM IOT FROG DT CHKP S QLYS TENB RPD VRNS APPF PAYC PCTY GWRE MANH NCNO AI SOUN BBAI ZETA RBRK SAIL KVYO DOCN BRZE ASAN FRSH CWAN INTA PEGA DUOL GDDY AKAM FFIV WK CRWV NBIS",
 'Çip/Yarı iletken':"NVDA AMD AVGO QCOM TXN ADI MRVL INTC ARM TSM ASML AMAT LRCX KLAC NXPI ON MCHP MPWR SWKS QRVO LSCC SLAB SYNA POWI DIOD AOSL WOLF CRUS SITM ALGM VSH AMBA CEVA ALAB CRDO MTSI SMTC NVTS AEHR AMKR ACLS COHU KLIC ENTG ONTO FORM UCTT ICHR PLAB TSEM UMC ASX GFS INDI HIMX NVMI CAMT ACMR",
 'Enerji':"XOM CVX COP EOG OXY SLB HAL BKR PSX MPC VLO DVN FANG APA CTRA EQT AR RRC EXE LNG KMI WMB OKE ET EPD NEE DUK SO AEP XEL D CEG VST TLN NRG GEV FSLR ENPH SEDG RUN ARRY NXT SHLS BE PLUG FCEL BLDP OKLO SMR NNE LEU CCJ UEC UUUU DNN NXE EOSE FLNC QS ENVX AES IREN CIFR WULF CORZ APLD",
 'Tüketim':"AMZN WMT COST TGT HD LOW MCD SBUX NKE LULU TJX ROST DG DLTR KO PEP PG CL KMB MDLZ KHC GIS HSY MO PM EL ULTA CMG YUM DPZ DRI WING CAVA BKNG ABNB MAR HLT RCL CCL NCLH UBER DASH LYFT EBAY ETSY W CHWY BBY RIVN LCID F GM NIO XPEV LI DECK ONON CROX BIRK ELF CELH MNST KDP STZ BUD DKNG TPR RL CPNG MELI SE BABA JD PDD",
 'Sağlık':"LLY UNH JNJ ABBV MRK PFE BMY TMO DHR ABT MDT SYK BSX EW ZBH BDX BAX GEHC IDXX IQV A RMD DXCM PODD TNDM HOLX ALGN CVS CI ELV HUM CNC MOH HCA THC UHS NVO AZN SNY GSK NVS HIMS TDOC DOCS OSCR ALHC TEM GH EXAS ILMN PACB INSP PEN GMED MASI IRTC LNTH RVTY WAT MTD CRL MEDP ICLR",
}
SECTOR={}
for _s,_l in _SECT.items():
    for _t in _l.split(): SECTOR.setdefault(_t,_s)
for _t,_s in SECTOR.items():
    if _t not in WL: SCAN_SECTOR[_t]=_s
SCAN=list(dict.fromkeys(SCAN_SECTOR))

# KEY portföyü hisseleri: her zaman analiz edilir (likidite filtresinden muaf)
KEYPF="RKLB SPCX ASTS KRMN KTOS NTRA RVMD MDGL TEM NTLA SYM TER ISRG OUST MU CRDO VRT ALAB GEV CEG BWXT LEU MP IONQ".split()
# Uzun vade Agresif bölümü hisseleri de likidite filtresinden muaf (kol/uzun-vade, 16 Ara 2026: 25 hissenin 4'ü filtreye takılıyordu)
try:
    import uzun_secim as _US
    import uzun_otuz as _UO
    KEYPF += [_t for _t in list(_US.AGRESIF) + list(_UO.HIKAYE) if _t not in KEYPF]   # Agresif + Seçilmiş hisseler (likidite muafiyeti, taramaya girer)
except Exception: pass
try:
    import agresif_pf as _AP; KEYPF += [_t for _t in _AP.H if _t not in KEYPF]   # Agresif portföy (23 Ara)
except Exception: pass
for _t in KEYPF:
    if _t not in WL and _t not in SCAN_SECTOR: SCAN_SECTOR[_t]=SECTOR.get(_t,'')
SCAN=list(dict.fromkeys(SCAN_SECTOR))

# 25 Ara (Tasarım, erdem "sektörlere göre ayır"): sektörü boş kalan hisseler (çoğu izleme listesi WL). Yalnız gösterim etiketi:
# tarama evrenini DEĞİŞTİRMEZ (SCAN yukarıda hesaplandı, bu sözlük ona girmez). Emin olunmayanlar (SHAZ, NASA, AGLT, HAWK, CARL, FRNM,
# PSQL, DMRA) bilerek boş bırakıldı. Yeni adlar: Finans/Kripto, İnternet/Medya, Sanayi, Malzeme/Madencilik, Gayrimenkul/Altyapı, Ulaşım, Fon/ETF.
SECTOR_EK = {
    'META': 'İnternet/Medya', 'GOOGL': 'İnternet/Medya', 'RDDT': 'İnternet/Medya', 'NFLX': 'İnternet/Medya',
    'SOFI': 'Finans/Kripto', 'MSTR': 'Finans/Kripto', 'HOOD': 'Finans/Kripto', 'COIN': 'Finans/Kripto', 'CRCL': 'Finans/Kripto',
    'SKHY': 'Bellek/Depolama', 'AXTI': 'Çip/Yarı iletken', 'MXL': 'Çip/Yarı iletken', 'POET': 'Çip/Yarı iletken', 'CBRS': 'Çip/Yarı iletken',
    'LAES': 'Çip/Yarı iletken', 'AEIS': 'Donanım', 'IONQ': 'Donanım', 'RGTI': 'Donanım', 'NOK': 'Donanım', 'VICR': 'Donanım', 'TTMI': 'Donanım',
    'LPTH': 'Donanım', 'IBM': 'Yazılım', 'ATEN': 'Yazılım', 'INOD': 'Yazılım', 'NTSK': 'Yazılım', 'OSPN': 'Yazılım',
    'CAT': 'Sanayi', 'NVT': 'Sanayi', 'POWL': 'Sanayi', 'MIR': 'Sanayi', 'FPS': 'Sanayi',
    'MP': 'Malzeme/Madencilik', 'USAR': 'Malzeme/Madencilik', 'ALB': 'Malzeme/Madencilik', 'ALM': 'Malzeme/Madencilik',
    'GE': 'Uzay/Savunma', 'TSAT': 'Uzay/Savunma', 'BETA': 'Uzay/Savunma',
    'TE': 'Enerji', 'SEI': 'Enerji', 'KGS': 'Enerji', 'BEP': 'Enerji',
    'DLR': 'Gayrimenkul/Altyapı', 'HHH': 'Gayrimenkul/Altyapı', 'DAL': 'Ulaşım',
    'SDGR': 'Biyoteknoloji', 'ABCL': 'Biyoteknoloji', 'GMAB': 'Biyoteknoloji', 'KOD': 'Biyoteknoloji', 'CBIO': 'Biyoteknoloji',
    'NAMS': 'Biyoteknoloji', 'IMTX': 'Biyoteknoloji', 'PEPG': 'Biyoteknoloji', 'KURA': 'Biyoteknoloji', 'RAPP': 'Biyoteknoloji', 'TYRA': 'Biyoteknoloji',
    'SENS': 'Sağlık', 'DCTH': 'Sağlık', 'AXGN': 'Sağlık', 'GKOS': 'Sağlık', 'QGEN': 'Sağlık', 'VCYT': 'Sağlık', 'GRAL': 'Sağlık', 'SGHT': 'Sağlık', 'CAI': 'Sağlık',
    'GLD': 'Fon/ETF', 'ARKK': 'Fon/ETF', 'ARKG': 'Fon/ETF', 'DRAM': 'Fon/ETF',
}


def sektor(t):
    """Gösterim sektörü: tarama sektörü, geniş evren sektörü, ek sözlük; yoksa ''."""
    return SCAN_SECTOR.get(t) or SECTOR.get(t) or SECTOR_EK.get(t, '')
