import sys, os, requests, time
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import isy_mali as I
s=requests.Session()
for kod in ('RYGYO','ZRGYO'):
    v=I._al(kod,'XI_29',[2025,2024,2023,2022],s)
    print('==',kod,len(v))
    for x in v:
        c=str(x.get('itemCode',''))
        if c[:1] in ('3','4') or c in ('1BL','2N','2O','1BC','1BCA') or 'ayrimenkul' in (x.get('itemDescTr') or ''): print(c,'|',(x.get('itemDescTr') or '').strip(),'|',x.get('value1'),x.get('value2'))
