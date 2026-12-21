import sys, json, pickle
sys.path.insert(0,'/root/claude-science-work/user-b98d692c'); sys.path.insert(0,'/home/user/piyasa-app/engine')
import os; os.chdir('/home/user/piyasa-app/engine')
import uzun_akis as YENI, uzun_akis_eski as ESKI, uzun_otuz as UO, pandas as pd
T=list(UO.HIKAYE)
AK=YENI.cek(T)
pickle.dump(AK,open('/root/claude-science-work/user-b98d692c/.cache/radar/AK.pkl','wb'))
rows=[]
for t in T:
    d=AK.get(t); h=UO.HIKAYE[t][1] if isinstance(UO.HIKAYE[t],(list,tuple)) else None
    te=(d or {}).get('temel') or {}
    eo=ESKI.temel_puan(d)[0] if d else 0; yn=YENI.temel_puan(d)[0] if d else 0
    rows.append(dict(t=t,eski=eo,yeni=yn,nakit_yok=te.get('nakit') is None,borc_yok=te.get('borc') is None,buyume_yok=te.get('buyume') is None,trend_yok=te.get('trend') is None,akis=YENI.puan(d)))
X=pd.DataFrame(rows); X['fark']=X.yeni-X.eski
X['h']=[UO.HIKAYE[t][1] for t in X.t]
X['puan_eski']=(X.h*3.5+X.akis*0.6+X.eski).round(); X['puan_yeni']=(X.h*3.5+X.akis*0.6+X.yeni).round()
X['sira_eski']=X.puan_eski.rank(ascending=False,method='first'); X['sira_yeni']=X.puan_yeni.rank(ascending=False,method='first')
e60=set(X[X.sira_eski<=60].t); y60=set(X[X.sira_yeni<=60].t)
print('ilk 60 değişimi: çıkan',sorted(e60-y60),'giren',sorted(y60-e60))
print('ilk 10 eski',list(X.sort_values('sira_eski').t[:10]),'yeni',list(X.sort_values('sira_yeni').t[:10]))
print(len(X),'değişen',(X.fark!=0).sum(),'ort fark',round(X.fark.mean(),2))
print('nakit yok',X.nakit_yok.sum(),'borç yok',X.borc_yok.sum(),'büyüme yok',X.buyume_yok.sum(),'trend yok',X.trend_yok.sum())
print(X[X.fark!=0].sort_values('fark').head(15).to_string(index=False))
X.to_csv('/root/claude-science-work/user-b98d692c/temel_puan_etki.csv',index=False)
