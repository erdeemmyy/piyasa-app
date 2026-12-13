import requests, time, json
U='https://www.isyatirim.com.tr/_layouts/15/IsYatirim.Website/Common/Data.aspx/MaliTablo'
H={'Accept':'*/*','Accept-Language':'tr-TR,tr;q=0.9','X-Requested-With':'XMLHttpRequest','User-Agent':'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0 Safari/537.36','Referer':'https://www.isyatirim.com.tr/tr-tr/analiz/hisse/Sayfalar/sirket-karti.aspx?hisse=THYAO'}
def al(kod,grup,yillar):
    p=dict(companyCode=kod,exchange='TRY',financialGroup=grup,_=int(time.time()*1000))
    for i,y in enumerate(yillar,1): p[f'year{i}']=y; p[f'period{i}']=12
    r=requests.get(U,params=p,headers=H,timeout=30); return r.status_code,r.json() if r.status_code==200 else r.text[:200]
for kod,grup,yl in (('THYAO','XI_29',[2025,2024,2023,2022]),('THYAO','XI_29',[2011,2010,2009,2008]),('AKBNK','UFRS',[2025,2024,2010,2008]),('AKBNK','XI_29',[2025,2024,2023,2022])):
    s,j=al(kod,grup,yl); print('==',kod,grup,yl,s, j.get('ok') if isinstance(j,dict) else j)
    if isinstance(j,dict):
        for x in (j.get('value') or [])[:400]: print(x.get('itemCode'),'|',x.get('itemDescTr'),'|',x.get('value1'),x.get('value2'),x.get('value3'),x.get('value4'))
