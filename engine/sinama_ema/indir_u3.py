import sys; sys.argv=['x','yok']
src=open('/tmp/dn/engine/sinama_denetim/indir.py').read().split("w=sys.argv[1]")[0]; exec(src)
S=pd.read_csv('/tmp/dn/engine/sinama_denetim/sonuc/u3_secim_kaydi.csv'); T=list(S.hisse); D=indir(T); pd.to_pickle(D,'/tmp/sd/u3.pkl'); print('bitti',len(T),len(D))
