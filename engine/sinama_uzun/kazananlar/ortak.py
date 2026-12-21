import numpy as np,pandas as pd,pickle,warnings; warnings.filterwarnings('ignore')
C='/home/user/cache/'
YAZ={7370,7371,7372,7373,7374}
def yukle(fn='panel.pkl'):
    X=pd.read_pickle(C+fn); S=pickle.load(open(C+'sub.pkl','rb')); X['sic']=pd.to_numeric(X.cik.map({k:v.get('sic') for k,v in S.items() if v}),errors='coerce')
    X=X[X.sic!=6770].copy(); u=X.usd==1
    X['fs']=np.where(u&(X.rev>0),X.pd/X.rev,np.nan); X['fk']=np.where(u,X.ni/X.pd,np.nan); X['fcfv']=np.where(u,X.fcf/X.pd,np.nan)
    X['nn_pd']=np.where(u,X.netn/X.pd,np.nan); X['rd_pd']=np.where(u,X.rd/X.pd,np.nan); X['lpd']=np.log(X.pd)
    X=X.sort_values(['t','ay']); X['fs_kendi']=X.fs/X.groupby('t').fs.transform(lambda s:s.rolling(36,min_periods=18).median())
    X['sic2']=X.sic//100; X['sic3']=X.sic//10
    X['yazilim']=X.sic.isin(YAZ); X['finans']=X.sic.between(6000,6799)
    X['uygun']=(X.pd>=1e8)&(X.dhac>=5e5)&(X.fham>=2)
    Z=X[X.uygun]; g=Z.groupby(['ay','sic3'])
    a=g.agg(sek_r6=('r6','median'),sek_r12=('r12','median'),sek_g=('gq','median'),sek_ivme=('ivme',lambda s:(s>0).mean()),sek_n=('t','size')).reset_index()
    a.loc[a.sek_n<5,['sek_r6','sek_r12','sek_g','sek_ivme']]=np.nan
    X=X.merge(a,on=['ay','sic3'],how='left')
    X['K5']=np.where(X.s36.notna(),X.s36>=5,np.nan);X['K3']=np.where(X.s36.notna(),X.s36>=3,np.nan);X['Y']=np.where(X.s36.notna(),X.s36<=.5,np.nan)
    q=X[X.uygun].groupby('ay').s36.quantile(.99); X['K1']=np.where(X.s36.notna(),X.s36>=X.ay.map(q),np.nan)
    return X
OZ=['lpd','fs','fs_kendi','fk','fcfv','nn_pd','rd_pd','g','g3','g_on','gq','ivme','ivme4','qoq','rev_tepe','bm','d_bm','d_bmq','fm','d_fm','d_fmq','fcfm','cx_s','cx_g','rd_s','rd_g','ast_g','oz_a','stok_fark','rpo_g','rpo_s','dr_g','roa','roic','seyr','yas','r1','r3','r6','r12_1','r36','z52','z5y','dip52','ort40','egim40','oyn','oyn_dar','hac_art','yuk_hac','dhac','sek_r6','sek_r12','sek_g','sek_ivme']
