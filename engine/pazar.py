"""Diğer piyasaların evreni: Borsa İstanbul (BIST) ve kripto paralar. Fiyat verisi Yahoo'dan (BIST: <KOD>.IS, kripto: <KOD>-USD).
Listede olup Yahoo'da verisi çıkmayan ya da likidite eleğini geçemeyen semboller kendiliğinden düşer."""
_BIST={
 'Banka':"AKBNK GARAN ISCTR YKBNK HALKB VAKBN TSKB SKBNK ALBRK QNBTR ICBCT",
 'Holding':"KCHOL SAHOL DOHOL TKFEN ALARK ENKAI AGHOL GSDHO NTHOL GLYHO IHLAS BERA POLHO ECZYT ECILC HEDEF",
 'Havacılık/Ulaştırma':"THYAO PGSUS TAVHL CLEBI DOCO RYSAS TLMAN GSDDE BEYAZ",
 'Savunma/Teknoloji':"ASELS SDTTR ONRYT PAPIL KATMR OTKAR ALTNY",
 'Yazılım/Bilişim':"LOGO MIATK KFEIN ARDYZ INDES ARENA NETAS KAREL ALCTL SMART VBTYZ ATATP FONET LINK DGATE ESCOM PKART MOBTL EDATA HTTBT REEDR FORTE",
 'Otomotiv':"FROTO TOASO DOAS TTRAK ASUZU KARSN BRISA GOODY EGEEN JANTS BFREN PARSN DITAS FMIZP",
 'Demir-Çelik/Metal':"EREGL KRDMD KRDMA KRDMB ISDMR BRSAN CEMTS IZMDC KCAER BURCE SARKY ERBOS TUCLK DMSAS CELHA",
 'Enerji':"TUPRS AYGAZ PETKM ENJSA AKSEN ZOREN ODAS AYDEM GWIND NATEN EUPWR SMRTG CWENE ASTOR ALFAS GESAN YEOTK AKENR AKSA AYEN BIOEN CONSE ENERY HUNER KARYE MAGEN NTGAZ AHGAZ TATEN ORGE PAMEL ESEN IZENR ARASE BIGEN",
 'Perakende/Gıda':"BIMAS MGROS SOKM CCOLA AEFES ULKER TATGD PNSUT PETUN BANVT TUKAS KERVT PENGD AVOD CRFSA MAVI VAKKO YATAS DESA KNFRT OYLUM EKIZ TABGD BIZIM GOKNR OBAMS BALSU",
 'Çimento/İnşaat':"CIMSA AKCNS OYAKC NUHCM BTCIM BSOKE KONYA AFYON GOLTS BUCIM ENKAI KLKIM KUYAS ORGE YYAPI ANELE",
 'GYO':"EKGYO ISGYO TRGYO SNGYO OZKGY HLGYO AKFGY KLGYO PSGYO RYGYO ZRGYO ALGYO DZGYO PEKGY VKGYO KZBGY ASGYO",
 'Kimya/Cam/Kâğıt':"SISE SASA HEKTS GUBRF BAGFS ALKIM AKSA DEVA SELEC ECILC KORDS KARTN ALKA TEZOL EGGUB RNPOL MRSHL DYOBY POLTK BRKSN GEDZA",
 'Telekom/Medya':"TCELL TTKOM HURGZ DGNMO",
 'Sigorta/Finans':"AKGRT ANSGR TURSG ANHYT AGESA RAYSG ISMEN GEDIK OYYAT INFO GLBMD ISFIN GARFA VAKFN LIDFA SEKFK",
 'Sağlık':"MPARK LKMNH SELEC DEVA GENIL TRILC MEDTR RTALB ANGEN TNZTP",
 'Dayanıklı/Elektrik':"ARCLK VESTL VESBE ARZUM KLMSN SILVR EMKEL PRKAB ULUSE GEREL ASTOR SAYAS",
 'Madencilik':"KOZAL KOZAA IPEKE TRALT PRKME CVKMD KRVGD",
 'Tekstil/Diğer':"MAVI YUNSA BLCYT KRTEK SKTAS BOSSA HATEK LUKSK MNDRS ARSAN SNPAM RUBNS ISKPL QUAGR EUREN KONTR OYAKC KAYSE TMSN IMASM BMSTL TKNSA SUWEN EBEBK KOPOL BINHO LYDHO LMKDC GRSEL GRTHO",
}
BIST={}
for _s,_l in _BIST.items():
    for _t in _l.split(): BIST.setdefault(_t+'.IS',_s)
BIST_ENDEKS='XU100.IS'

# Kripto: Yahoo sembolleri. Sabit paralar (USDT, USDC, DAI…) ve sarılmış kopyalar (WBTC, stETH…) alınmaz.
_KR={
 'Ana':"BTC ETH BNB SOL XRP ADA DOGE TRX AVAX DOT LINK LTC BCH XLM ETC ATOM XMR NEAR ICP FIL HBAR VET ALGO TON11419",
 'Katman 1/2':"APT21794 SUI20947 ARB11841 OP INJ SEI TIA22861 STX4847 KAS EGLD FTM S32684 MNT27075 POL28321 MATIC IMX10603 STRK22691 ZK24091 MINA ROSE CELO KAVA FLOW XTZ EOS NEO QTUM ZIL ONE IOTA WAVES KSM XDC THETA TFUEL CFX RON ASTR GLMR SKL METIS CKB XEC BSV DASH ZEC DCR ZEN RVN DGB SC LSK ICX ONT IOST WAXP ZETA DYM TAIKO CORE23254 BERA",
 'DeFi':"UNI7083 AAVE MKR LDO CRV SNX COMP RUNE CAKE 1INCH SUSHI GMX11857 DYDX PENDLE JUP29210 RAY JTO ENA ONDO ETHFI EIGEN YFI BAL LRC ZRX KNC BNT UMA BAND API3 LQTY RPL FXS CVX OSMO KAVA JOE WOO GNO COW AERO29270 MORPHO34104 PYTH W HYPE32196",
 'Yapay zeka/Veri':"TAO22974 RENDER FET GRT6719 AR AKT WLD ARKM OCEAN AGIX NMR IO AIOZ VIRTUAL GLM LPT ANKR STORJ HNT IOTX RLC THETA NOS",
 'Oyun/Metaverse':"SAND MANA AXS GALA ENJ APE18876 ILV IMX10603 BEAM28298 PIXEL RONIN YGG MAGIC ALICE CHZ GMT18069 FLOKI NOT BIGTIME PRIME23711 XAI28374 PORTAL29555",
 'Meme':"SHIB PEPE24478 BONK WIF FLOKI BRETT29743 POPCAT28782 MEW30126 BOME TURBO24911 MOG PNUT DOGS NEIRO TRUMP35336 FARTCOIN PENGU34466 SPX28081 BABYDOGE MEME28301 ELON",
 'Altyapı/Diğer':"QNT CRO OKB LEO BGB GT KCS TWT JASMY ENS BAT ZRO26997 AXL SSV MASK CVC SXP ICX XVG RSR COTI CELR CTSI ACH DENT HOT WIN BTT JST SUN STG SAFE21585 ALT29073 MANTA BLUR GAL ID21846 HOOK EDU ARPA TRB T POWR REQ OGN SUPER SFP ORDI SATS28683 RUNE BICO HIGH LEVER PEOPLE AUDIO GTC DUSK NKN FLUX OM",
}
KRIPTO={}
for _s,_l in _KR.items():
    for _t in _l.split(): KRIPTO.setdefault(_t+'-USD',_s)
KRIPTO_ENDEKS='BTC-USD'

def ad(t):
    """Görünen kısa ad: THYAO.IS → THYAO, SUI20947-USD → SUI."""
    import re
    if t.endswith('.IS'): return t[:-3]
    if t.endswith('-USD'): return re.sub(r'\d+$','',t[:-4]) or t[:-4]
    return t

KOPYA_AD=r'(?i)xstock|tokeni[sz]|\bstock\b|\bstocks\b|\betf\b|\bbacked\b|\bdinari\b|\bshares?\b|\binc\.?$|\bcorp(oration)?\.?$|\bplc$|\bholdings?$'
def hisse_tabani(t):
    """Kripto sembolünden olası hisse kodları: TSLAX → TSLA, NVDAON → NVDA, NFLXB → NFLX, BCSPX → CSPX …"""
    a=ad(t).upper(); o={a}
    for son in ('X','ON','XSTOCK','D','B'):
        if a.endswith(son) and len(a)>len(son)+1: o.add(a[:-len(son)])
    if a[:1] in ('B','D','W') and len(a)>2: o.add(a[1:])
    return o
def abd_dizini(here):
    """Tüm ABD sembolleri (all_stocks.py'nin all_syms.json önbelleği): {kod: (ad, etf_mi)}. Yoksa boş."""
    import os, json as _j
    try: return {x['t']:(x.get('name') or '',bool(x.get('etf'))) for x in _j.load(open(os.path.join(here,'all_syms.json')))}
    except Exception: return {}
def _ad_kok(n):
    """Şirket/fon adının ayırt edici ilk kelimesi: 'Netflix, Inc.' → 'netflix'."""
    import re
    w=[x for x in re.split(r'[^a-z0-9]+',(n or '').lower()) if len(x)>=4 and x not in ('ishares','spdr','vanguard','invesco','global','trust','the','fund','index','class')]
    return w[0] if w else ''
def hisse_kopyasi(t,fiyat,US,isim='',ABD=None,sabit=()):
    """Kripto listesindeki tokenleştirilmiş ABD hissesi / fonu mu?
    1) Ad öyle diyorsa (xStock, tokenized, ETF, Inc. …) evet.
    2) Kod bir ABD hissesine denk gelip fiyatı %5 içinde aynıysa evet (az işlem gören token fiyatı sapabilir).
    3) Tüm ABD dizini (ABD) varsa: kod son ekle (X/ON/B/D) bir ABD hissesine denk geliyor ve token adı o şirketin adını taşıyorsa evet;
       kod birebir bir ABD fonunun (ETF) koduysa ve elle yazılan kripto listesinde (sabit) değilse evet."""
    import re
    if isim and re.search(KOPYA_AD,isim): return True
    for b in hisse_tabani(t):
        u=US.get(b)
        if u and fiyat and abs(fiyat/u-1)<0.05: return True
    if ABD and t not in sabit:
        a=ad(t).upper()
        for b in hisse_tabani(t):
            x=ABD.get(b)
            if not x: continue
            if b!=a:
                k=_ad_kok(x[0])
                if k and isim and k in isim.lower(): return True
            elif x[1] and len(a)>=3: return True
    return False

SABIT_PARA={'USDT','USDC','DAI','FDUSD','TUSD','USDE','USDS','PYUSD','USDD','BUSD','USD1','USDP','GUSD','FRAX','LUSD','EURC','EURS','EURT','USDX','USDB','RLUSD','USDG','USD0','USTC','BSC-USD','SUSDE','SUSDS'}

def kesif(pz):
    """Güncel evren (BIST: tüm hisseler, TradingView → KAP → Yahoo; kripto: Yahoo hazır listesi + piyasa değerine göre tarayıcı). {sembol: ad} döner; olmazsa boş.
    Bu uç bağlantı anahtarı ister; GitHub'da çalışır, kapalı ağlarda çalışmayabilir — o zaman önbellek ve sabit liste kullanılır."""
    import re, json as _j
    out={}
    try:
        if pz=='bist':      # sıra: TradingView → KAP → Yahoo (Yahoo'nun tarayıcısı GitHub'da çoğu zaman 401/429 veriyor ve uzun süre deniyor)
            import bist_kaynak
            out=bist_kaynak.tv_evren(); kay='TradingView'
            if len(out)<300: out=bist_kaynak.kap_evren() or out; kay='KAP'
            if len(out)>=300: print('  evren keşfi (bist) kaynak:',kay); print('  evren keşfi (%s):'%pz,len(out)); return out
            import yfinance as yf
            for o in range(0,1500,250):
                r=yf.screen(yf.EquityQuery('eq',['region','tr']),offset=o,size=250,sortField='dayvolume',sortAsc=False); q=r.get('quotes') or []
                for x in q:
                    s_=x.get('symbol') or ''
                    if re.fullmatch(r'[A-Z0-9]{3,6}\.IS',s_): out[s_]=x.get('shortName') or x.get('longName') or ''
                if len(q)<250: break
        else:
            from yfinance.data import YfData
            d=YfData()
            def al(q):
                for x in q:
                    s_=x.get('symbol') or ''; nm=(x.get('shortName') or x.get('name') or '').replace(' USD','')
                    if not s_.endswith('-USD') or ad(s_).upper() in SABIT_PARA or re.search(r'(?i)wrapped|staked|bridged|\bUSD\b|stablecoin',nm) or re.search(KOPYA_AD,nm): continue
                    p=x.get('regularMarketPrice')
                    if isinstance(p,(int,float)) and 0.985<p<1.015 and re.search(r'(?i)usd|dollar',s_+nm): continue
                    out[s_]=nm
            try:      # 2. yol: Yahoo'nun hazır "tüm kripto paralar" listesi
                for o in range(0,2000,250):
                    r=d.get('https://query1.finance.yahoo.com/v1/finance/screener/predefined/saved',params={'scrIds':'all_cryptocurrencies_us','count':250,'start':o,'formatted':'false','lang':'en-US','region':'US'})
                    q=((r.json().get('finance') or {}).get('result') or [{}])[0].get('quotes') or []; al(q)
                    if len(q)<250: break
            except Exception as e: print('  kripto hazır liste alınamadı:',type(e).__name__)
            print('  kripto keşif (hazır liste):',len(out))
            for o in range(0,2000,250):
                body=dict(offset=o,size=250,sortField='intradaymarketcap',sortType='DESC',quoteType='CRYPTOCURRENCY',userId='',userIdType='guid',
                          query=dict(operator='and',operands=[dict(operator='eq',operands=['currency','USD']),dict(operator='eq',operands=['exchange','CCC'])]))
                r=d.post('https://query1.finance.yahoo.com/v1/finance/screener',data=_j.dumps(body,separators=(',',':')),params={'corsDomain':'finance.yahoo.com','formatted':'false','lang':'en-US','region':'US'})
                q=((r.json().get('finance') or {}).get('result') or [{}])[0].get('quotes') or []
                al(q)
                if len(q)<250: break
    except Exception as e: print('  evren keşfi yapılamadı (%s):'%pz,type(e).__name__)
    print('  evren keşfi (%s):'%pz,len(out))
    return out

def evren(pz,here):
    """Sabit liste + keşfedilen liste (önbellekli). (sektör sözlüğü, ad sözlüğü) döner."""
    import os, json as _j
    sab=dict(PAZAR[pz]['evren']); fn=os.path.join(here,pz+'_evren.json'); K=kesif(pz)
    if len(K)>=100:
        try: _j.dump(K,open(fn,'w'),ensure_ascii=False,separators=(',',':'))
        except Exception: pass
    else:
        try: K=_j.load(open(fn))
        except Exception: K={}
    if pz=='kripto' and K:      # keşif çalıştıysa Yahoo'nun kendi sembolleri esas alınır (elle yazılan numaralı kodlar tutmayabilir)
        ev={t:sab.get(t,'') for t in K}
        for t,s_ in sab.items():
            if ad(t) in {ad(x) for x in K}: continue
            ev[t]=s_
        byad={ad(t):s_ for t,s_ in sab.items()}
        ev={t:(s_ or byad.get(ad(t),'Diğer')) for t,s_ in ev.items()}
    else:
        ev=dict(sab)
        for t in K: ev.setdefault(t,'')
    return ev,K

PAZAR=dict(
    bist=dict(ad='BIST',evren=BIST,endeks=BIST_ENDEKS,endeks_ad='BIST 100',para='TL',min_fiyat=0.0,min_hacim=2e5,min_bar=120,
        test=dict(haftalik=dict(mum='günlük',n=5855,hisse=152,varlik='BIST hissesi',donem='Ara 2023 – Ara 2026',sure='10 işlem günü',R=0.191,kazan=0.392,h1=0.351,h2=0.153,stop=0.353,yil={'2024':0.23,'2025':0.19,'2026':0.148}),   # kısa vade: günlük mum, kapanışta AL (arastirma/bk_kv_kart.py, 15 Ara 2026)
                  aylik=dict(n=2630,hisse=179,varlik='BIST hissesi',donem='Ara 2023 – Ara 2026',sure='30 işlem günü',R=0.153,kazan=0.490,h1=0.450,h2=0.228,stop=0.396,yil={'2024':0.277,'2025':0.133,'2026':0.008},
            ek='Son yıl başa baş. Sınama bugün işlem gören hisselerle yapıldı; listeden çıkanlar yok (sonuç olduğundan iyi görünebilir). Kurulum puanı sonucu öngörmedi.'))),
    kripto=dict(ad='Kripto',evren=KRIPTO,endeks=KRIPTO_ENDEKS,endeks_ad='Bitcoin',para='USD',min_fiyat=0.0,min_hacim=5e5,min_bar=120,cikar=('Geri çekilme',),
        test=dict(haftalik=dict(mum='günlük',n=650,hisse=46,varlik='kripto para',donem='Ara 2023 – Ara 2026',sure='10 gün',R=0.17,kazan=0.372,h1=0.352,h2=0.214,stop=0.371,yil={'2024':0.249,'2025':0.137,'2026':0.054}),   # kısa vade: günlük mum, kapanışta AL (arastirma/bk_kv_kart.py, 15 Ara 2026)
                  aylik=dict(n=1484,hisse=195,varlik='kripto para',donem='2023 – Ara 2026',sure='30 gün',R=0.246,kazan=0.493,h1=0.443,h2=0.274,stop=0.393,yil={'2023':0.61,'2024':0.186,'2025':-0.004,'2026':-0.062},
            ek='Kazancın neredeyse tamamı 2023–2024 yükselişinden; son iki yılda başa baş ya da ekside. “Geri çekilme” kurulumları 2024–2026’da her yıl zarar ettirdiği için listeden çıkarıldı. Sınama bugün hâlâ işlem gören coinlerle yapıldı; batanlar yok (sonuç olduğundan iyi görünür).'))))
