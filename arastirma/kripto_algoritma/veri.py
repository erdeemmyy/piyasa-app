import yfinance as yf, pandas as pd, time, sys, os
import os; K=os.path.dirname(os.path.abspath(__file__)); os.makedirs(os.path.join(K,'veri'),exist_ok=True); os.makedirs(os.path.join(K,'sonuclar'),exist_ok=True)
C="BTC ETH BNB SOL XRP ADA DOGE TRX AVAX LINK DOT LTC BCH XLM ATOM ETC XMR FIL ALGO NEAR UNI AAVE ICP HBAR VET FTT EOS XEM MIOTA DASH ZEC WAVES NEO BSV QTUM OMG ZIL ICX BAT LUNC MATIC SHIB XTZ THETA MKR SNX COMP CRV SAND MANA AXS GRT EGLD KSM CHZ ENJ 1INCH SUSHI YFI ZRX KNC LRC RUNE FTM CELO ONE HOT XNO DCR SC DGB RVN LSK STEEM ARDR BNT REP STORJ ANKR OCEAN KAVA BAND".split()
ALT={'UNI':'UNI7083','GRT':'GRT6719','ICP':'ICP','1INCH':'1INCH','RUNE':'RUNE','SUSHI':'SUSHI','COMP':'COMP5692','REP':'REP','XNO':'XNO','FTM':'FTM','OMG':'OMG'}
out={}
def get(ts):
    d=yf.download([t+'-USD' for t in ts],start='2017-01-01',end='2026-12-12',progress=False,group_by='ticker',auto_adjust=True,threads=True)
    r={}
    for t in ts:
        try:
            x=d[t+'-USD'][['Open','High','Low','Close','Volume']].dropna(subset=['Close'])
            x=x[x.Close>0]
            if len(x)>300: r[t]=x
        except Exception: pass
    return r
for i in range(0,len(C),30): out.update(get(C[i:i+30]))
miss=[c for c in C if c not in out]
alt=[ALT[c] for c in miss if c in ALT and ALT[c]!=c]
if alt:
    r=get(alt)
    for c in miss:
        if c in ALT and ALT[c] in r: out[c]=r[ALT[c]]
print(len(out),'coin; eksik:',[c for c in C if c not in out])
for c,x in out.items(): print(c,x.index[0].date(),x.index[-1].date(),len(x),end=' | ')
pd.to_pickle(out,os.path.join(K,'veri','gunluk.pkl'))
