import pandas as pd, numpy as np
import os; K=os.path.dirname(os.path.abspath(__file__)); os.makedirs(os.path.join(K,'veri'),exist_ok=True); os.makedirs(os.path.join(K,'sonuclar'),exist_ok=True)
T=pd.read_csv(os.path.join(K,'sonuclar','islemler.csv'),parse_dates=['t']); T['ay']=T.t.dt.to_period('M'); T['fark']=T.ret-T.rast; T['fark_iz']=T.ret_iz-T.rast
T['donem']=np.where(T.yil<=2021,'2018-21','2022-26')
def tt(s,g):
    m=pd.DataFrame({'s':s,'g':g}).dropna().groupby('g').s.mean()
    return m.mean()/m.std()*np.sqrt(len(m)) if len(m)>2 else np.nan
def sat(ad,X):
    o=[]
    for p,Y in [('2018-21',X[X.donem=='2018-21']),('2022-26',X[X.donem=='2022-26']),('2025-26',X[X.yil>=2025])]:
        o.append(dict(kural=ad,donem=p,islem=len(Y),getiri=100*Y.ret.mean(),rastgele=100*Y.rast.mean(),fark=100*Y.fark.mean(),t_ay=tt(Y.fark,Y.ay),
              kazanan=100*(Y.ret>0).mean(),izsurek=100*Y.ret_iz.mean(),fark_iz=100*Y.fark_iz.mean(),t_iz=tt(Y.fark_iz,Y.ay)))
    return o
R=[]
R+=sat('Motor kurulumları (bugünkü)',T)
R+=sat('+ BTC>SMA200',T[T.btc200]); R+=sat('BTC<SMA200 (rejim ayı)',T[~T.btc200])
R+=sat('+ BTC>SMA50',T[T.btc50])
R+=sat('+ coin>SMA200',T[T.coin200])
R+=sat('+ momentum üst üçte bir',T[T.mom>=2/3]); R+=sat('momentum alt üçte bir',T[T.mom<1/3])
R+=sat('+ BTC>SMA200 + mom üst 1/3',T[T.btc200&(T.mom>=2/3)])
R+=sat('+ hacim>=10M$',T[T.hac>=1e7])
for tip in T.tip.unique(): R+=sat('tip: '+tip,T[T.tip==tip])
R+=sat('skor>=80',T[T.skor>=80]); R+=sat('skor<80',T[T.skor<80])
O=pd.DataFrame(R).round(2); pd.set_option('display.width',250); print(O.to_string(index=False)); O.to_csv(os.path.join(K,'sonuclar','kurulum_ozet.csv'),index=False)
print(T.groupby('yil').agg(n=('ret','size'),getiri=('ret',lambda x:100*x.mean()),fark=('fark',lambda x:100*x.mean()),iz=('ret_iz',lambda x:100*x.mean())).round(2).T)
