# Denetim #09 (issue #10): bist_kod GBM OOS sinyallerini aynı kodla yeniden üretir (PF_PIYASA_DIR ve ortak.abd_durum ayarı gerekir). Yalnız sınama.
import os, sys
os.environ['OMP_NUM_THREADS']='1'; os.environ['PF_PIYASA_DIR']='/tmp/bk/piyasa_yonu'; os.environ['BIST_DATA']='/tmp/bk/bist_kod/data'
sys.path[:0]=['/tmp/bk','/tmp/bk/bist_kod']; os.chdir('/tmp/bk/bist_kod')
import numpy as np, pandas as pd, bist_dt
from bist import ortak; ortak.abd_durum=bist_dt.abd_durum
import dip_tepe_piyasa as DP
from bist.dt_ortak import walk
D,F=DP.hazirla(); print(len(D),'gün', D.tarih.iloc[0].date(), D.tarih.iloc[-1].date())
for hedef,bcol in (('odip20','bt20'),('tepe','bt_bolge')):
    o=walk(D.assign(bilinme_tarihi=D[bcol]),F,hedef,range(2010,2027),'gbm',leaf=30)
    r,oo=DP.degerlendir(o,D,hedef)
    csv=pd.read_csv(f'/home/user/piyasa-app/engine/bist_kod/sonuclar/oos_{hedef}.csv',parse_dates=['tarih'])
    j=oo[['tarih','p']].merge(csv,on='tarih',suffixes=('_yeni','_csv'))
    print(hedef,'yeniden üretim sinyal günü',r['sinyal_gun'],'| OOS başlangıç',o.tarih.min().date(),'satır',len(o),'| eşikli gün',len(oo),
          '| CSV ile ortak gün',len(j),'p korelasyon',round(np.corrcoef(j.p_yeni,j.p_csv)[0,1],3),'ort |fark|',round((j.p_yeni-j.p_csv).abs().mean(),4))
    o[['tarih','p']].round(4).to_csv(f'/tmp/oos_yeni_{hedef}.csv',index=False)
