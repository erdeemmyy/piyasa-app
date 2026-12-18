import sys, numpy as np, yfinance as yf
sys.path.insert(0,'engine'); import ts_formasyon as T
for t,k in (('ORCL',0),('UAL',3),('UAL',0),('AVAV',0),('AVAV',7)):
    df=yf.download(t,period='3y',interval='1d',auto_adjust=False,progress=False,multi_level_index=False)[['Open','High','Low','Close','Volume']].dropna()
    e=len(df)-k; df=df.iloc[:e]; A=T.diziler(df); H,L,C,atr=A['H'],A['L'],A['C'],A['ATR']; n=len(C); at=atr[-1]
    print('==',t,df.index[-1].date(),'atr',round(at,2))
    for W in (250,200,130,80,50):
        s=max(0,n-W); a=s+int(np.argmax(H[s:n-12])); ph=T._piv(H,3,True); ph=ph[(ph>a+4)&(ph<=n-4)]
        u=T._ust_cizgi(H,C,ph,a,n,at)
        print(' W',W,'a',df.index[a].date(),round(H[a],2),'u',u and (str(df.index[u[0]].date()),round(u[1],3),u[2]),'sonuc',[(r['ad'],r['durum'],str(df.index[r['gun']].date())) for r in T._kama_ucgen(A,W)],'neden',T._NEDEN[0])
        if u:
            xb,mu,tu=u; fu=lambda x:H[a]+mu*(x-a)
            pl=T._piv(L,3,False); pl=pl[(pl>=a)&(pl<=n-4)]; zl=T._zarf(pl,L[pl],False)
            print('   zl',[(str(df.index[x].date()),round(y,1)) for x,y in zl][:8],'son kapanış',round(C[-1],2),'fu',round(fu(n-1),2))
