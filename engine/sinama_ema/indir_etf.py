import pandas as pd, sys, yfinance as yf, time
S='XLB XLC XLE XLF XLI XLK XLP XLRE XLU XLV XLY SMH IBB XBI KRE XOP OIH XME GDX GDXJ ITB XHB XRT IYT KWEB TAN URA GLD SLV QQQ IWM SPY SOXL SOXS NUGT DUST FAS FAZ TECL TECS TQQQ SQQQ TNA TZA LABU LABD ERX ERY'.split()
F='FSELX FSPTX FSPHX FBIOX FSENX FSUTX FIDSX FSRBX FSCHX FSAIX FSAGX FSRPX FDFAX FSAVX FSDAX FSRFX FSPCX FSLBX FSCSX FSLEX FDCPX FSTCX FBMPX FSHCX FSMEX'.split()
D={}
for t in S+F:
    for k in range(3):
        try:
            d=yf.download(t,start='1989-01-01',end='2026-12-19',auto_adjust=True,progress=False,multi_level_index=False)[['Open','High','Low','Close','Volume']].dropna(subset=['Close'])
            if len(d)>250: D[t]=d; break
        except Exception as e: print(t,type(e).__name__); time.sleep(3)
pd.to_pickle(D,'/tmp/sd/ek.pkl'); print(len(D),[t for t in S+F if t not in D]); print({t:str(d.index[0].date()) for t,d in D.items()})
