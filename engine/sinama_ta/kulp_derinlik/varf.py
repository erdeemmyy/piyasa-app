import sys,inspect,numpy as np
sys.path.insert(0,'/home/user/piyasa-app/engine')
import ts_formasyon as F
src=inspect.getsource(F.ts_fincan)
old="if r < n - SON and z(K) - z(float(np.min(L[r:n]))) > 0.65 * (z(K) - z(lo)): continue"
assert old in src
src=src.replace("sik=True):","sik=True, kd=0.65):",1)
src=src.replace(old,"kdo = (z(K) - z(float(np.min(L[r:n])))) / (z(K) - z(lo)) if r < n - SON else 0.0\n        if kdo > kd: continue")
src=src.replace("puan = (round(geri_al, 1), r - a)","puan = (round(geri_al, 1), r - a); KDO[0] = kdo")
src=src.replace("if en is None or puan > en[0]: en = (puan, a, r, K, brk, kulp, yay, son, uy, bos, kes, ben)","if en is None or puan > en[0]: en = (puan, a, r, K, brk, kulp, yay, son, uy, bos, kes, ben); KDO[1] = kdo")
src=src.replace("benzerlik=round(ben, 2),","benzerlik=round(ben, 2), kulp_der=round(KDO[1], 2), sag=int(r),")
ns=dict(F.__dict__); ns['KDO']=[0,0]; exec(src,ns)
ts_fincan=ns['ts_fincan']
def haftalik(A,kd): return ts_fincan(A, W=260, en_az=12, oran=0, N=3, fiyat=0.7, bos_en=0.18, sik=False, kd=kd)
def aylik(A,kd): return ts_fincan(A, W=300, en_az=8, en_cok=0.85, log=True, oran=0, N=2, son_k=12, fiyat=0.7, bos_en=0.18, sik=False, kd=kd)
def gunluk(A,kd): return ts_fincan(A, kd=kd)
