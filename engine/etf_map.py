"""Hisse -> kaldıraçlı LONG / ters (SHORT) ETF eşlemesi. Kaynak: Direxion, ProShares, coil.trade, snowball-analytics (Aralık 2026 listeleri).
Tek-hisse ETF'i yoksa sektör (SOXL/SOXS, LABU/LABD) veya endeks (TQQQ/SQQQ) ETF'i verilir."""
SINGLE={
 'NVDA':('NVDL 2x','NVD -2x / NVDD -1x'),'TSLA':('TSLL 2x','TSLQ -2x / TSLS -1x'),'AMD':('AMDL 2x','AMDD -1x'),
 'PLTR':('PLTU 2x','PLTZ -2x / PLTD -1x'),'MSTR':('MSTU 2x','MSTZ -2x'),'COIN':('CONL 2x','CONI -2x'),
 'AAPL':('AAPU 2x','AAPD -1x'),'MSFT':('MSFU 2x','MSFD -1x'),'AMZN':('AMZU 2x','AMZD -1x'),'GOOGL':('GGLL 2x','GGLS -1x'),
 'META':('METU 2x','METD -1x'),'AVGO':('AVL 2x','AVS -1x'),'TSM':('TSMX 2x','TSMZ -1x'),'MU':('MUU 2x','MUD -1x'),
 'SMCI':('SMCX 2x','SMCZ -2x'),'NFLX':('NFXL 2x','NFXS -1x'),'CRWD':('CRWL 2x',None),'ORCL':('ORCU 2x','ORCS -1x'),
 'HOOD':('HODU 2x',None),'RKLB':('RKLX 2x',None),'IONQ':('IONX 2x',None),'NBIS':('NBIL 2x',None),'OKLO':('OKLL 2x',None),
 'ASTS':('ASTX 2x',None),'SOFI':('SOFA 2x',None),'INTC':('LINT 2x',None),'MRVL':('MRVU 2x',None),'QCOM':('QCMU 2x','QCMD -1x'),
 'UBER':('UBRL 2x',None),'CRCL':('CRCG 2x',None),'BE':('BEX 2x',None),'COST':('COSW 2x',None),'DELL':('DLLL 2x',None),
 'ASML':('ASMU 2x',None),'SPCX':('LOFF 2x','SNK -2x'),'CSCO':('CSCL 2x','CSCS -1x'),'PANW':('PALU 2x','PALD -1x'),
 'LLY':('ELIL 2x',None),'WDC':('WDCC 2x',None),'SHOP':('SHPU 2x',None),'PYPL':('PYPU 2x',None),'ADBE':('ADBU 2x',None),'TXN':('TXNU 2x',None),
}
SEMI=set('MU NVDA AMD SNDK SKHY AXTI ARM QCOM KLAC ALAB AMKR INTC TSM AVGO CRDO MRVL LITE AMAT ASML TER COHR NVTS MCHP MXL AAOI AEHR SIMO VICR DRAM GLW APH CIEN ANET SMCI DELL HPE'.split())
BIO=set('NTLA TWST MRNA SDGR ILMN TEM ARKG LLY'.split())
MACRO={'QQQ':('TQQQ 3x / QLD 2x','SQQQ -3x / QID -2x'),'SPY':('UPRO 3x / SSO 2x','SPXU -3x / SDS -2x'),
       'GLD':('UGL 2x','GLL -2x'),'SLV':('AGQ 2x','ZSL -2x'),'BTC-USD':('BITU 2x','SBIT -2x / BITI -1x')}
def etfs(t,sector=''):
    """(long, short, tür) – tür: 'hisse' | 'sektör' | 'endeks' | 'makro'"""
    if t in MACRO: return MACRO[t]+('makro',)
    sec=('SOXL 3x','SOXS -3x') if (t in SEMI or sector=='Donanım/Yarı iletken') else ('LABU 3x','LABD -3x') if (t in BIO or sector=='Biyoteknoloji') else ('TQQQ 3x','SQQQ -3x')
    kind='sektör' if sec[0].startswith(('SOXL','LABU')) else 'endeks'
    if t in SINGLE:
        L,S=SINGLE[t]
        return (L, S if S else sec[1]+f' ({kind})', 'hisse' if S else 'hisse/'+kind)
    return sec+(kind,)

# ---- kaldıraçlı ETF evreni (enstrüman olarak analiz edilir) ----
import re as _re
def _parse(s):
    out=[]
    for part in (s or '').split('/'):
        m=_re.match(r'\s*([A-Z]+)\s+(-?\d+(?:\.\d+)?)x',part)
        if m: out.append((m.group(1),m.group(2)))
    return out
ETF_UNIV={}
for u,(L,S) in SINGLE.items():
    for tk_,lev in _parse(L)+_parse(S): ETF_UNIV[tk_]=f'{u} {lev}x'
for u,(L,S) in MACRO.items():
    nm={'QQQ':'Nasdaq-100','SPY':'S&P 500','GLD':'Altın','SLV':'Gümüş','BTC-USD':'Bitcoin'}[u]
    for tk_,lev in _parse(L)+_parse(S): ETF_UNIV[tk_]=f'{nm} {lev}x'
ETF_UNIV.update({'SOXL':'Yarı iletken 3x','SOXS':'Yarı iletken -3x','LABU':'Biyoteknoloji 3x','LABD':'Biyoteknoloji -3x'})
