import ortak as o,time,cProfile,pstats
D=o.yukle('sen'); s=D['SPY']; f=set(s.index[0::30])
a=time.time(); p=cProfile.Profile(); p.enable(); r=o.kur(('S001',D['S001'],s,f,'2009-12-01')); p.disable(); print(len(r),time.time()-a,o._EV['v'].mean()); pstats.Stats(p).sort_stats('cumtime').print_stats(14)
