"""ChatGPT'nin örneği (8083365789): tek yuva, A gün 0-2, B gün 1-8 ve 4-8 → A ve ikinci B alınmalı. Ayrıca açık pozisyon varken aynı hisse ikinci kez alınmamalı."""
import d6_2040 as d6, hizli as h, pandas as pd, numpy as np
G=pd.bdate_range('2020-01-01',periods=12); f=pd.DataFrame(dict(Open=10.,High=10.,Low=10.,Close=10.,Volume=1e6),index=G); E=h.Ev('sen',{'SPY':f,'A':f,'B':f})
def s(t,a,b): return dict(t=t,gun=G[a],giris_t=G[a],giris_f=10.,cikis_t=G[b],cikis_f=10.,cikis_an='acilis',r=0.,sahte=False,gun_say=b-a)
def al(L,y): return [(k.t,G.get_loc(k.giris_t)) for k in d6.portf(E,pd.DataFrame(L),y,0)[1].itertuples()]
assert al([s('A',0,2),s('B',1,8),s('B',4,8)],1)==[('A',0),('B',4)]
assert al([s('A',0,2),s('B',1,8),s('B',4,8)],2)==[('A',0),('B',1)]          # B gerçekten açık → ikinci B yok
assert al([s('B',1,4),s('B',4,8)],2)==[('B',1),('B',4)]                       # açılışta satılan aynı gün yeniden alınabilir
print('kilit testleri geçti')
