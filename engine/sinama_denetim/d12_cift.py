import ortak as o,pandas as pd,numpy as np,sys
for u in sys.argv[1:]:
    R=pd.read_pickle(f'd5_{u}.pkl'); K='CANLI kurulum, kendi stop/hedefiyle'
    for L in ('2a','2h'):
        q=R[R.L==L]; ay={ad:pd.concat([o.PM.aylik(c[c.index>='2010']) for c in g[g.tohum>=0].c],axis=1).mean(axis=1) for ad,g in q.groupby('sinyal')}
        b1=ay[K]; b2=o.PM.aylik(q[(q.sinyal==K)&(q.tohum<0)].c.iloc[0].loc['2010':]); z=ay['Rastgele gün/hisse (negatif kontrol)']
        print(u,L,'canlı(hacim sıralı)−rastgele giriş t',o.PM.nwt((b2-z).dropna()),'canlı(rastgele seçim)−rastgele giriş t',o.PM.nwt((b1-z).dropna()))
        print('   ',{ad[:26]:(o.PM.nwt((b1-m).dropna()),o.PM.nwt((m-z).dropna())) for ad,m in ay.items() if ad!=K})
