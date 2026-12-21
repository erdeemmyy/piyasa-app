"""Iceriden alim (Form 4, kod P). Tanimlar sonuca bakilmadan sabit: son 6 ay, basvuru tarihi <= t, yalniz yonetici/yonetim kurulu.
I1 kume: >=2 farkli kisi ve toplam >=100 bin $. I2: CEO/CFO >=100 bin $. I3: toplam alim >= piyasa degerinin %0,1'i."""
import urllib.request,zipfile,io,os,time,sys
from kural import *
D_=C+'f345/'
def indir():
    for y in range(2010,2027):
        for q in(1,2,3,4):
            fn=f'{D_}{y}q{q}.pkl'
            if os.path.exists(fn): continue
            u=f'https://www.sec.gov/files/structureddata/data/insider-transactions-data-sets/{y}q{q}_form345.zip'
            for i in range(3):
                try:
                    b=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0 (research-bot)'}),timeout=60).read();break
                except urllib.error.HTTPError as e:
                    b=None
                    if e.code==404: break
                    time.sleep(5)
                except Exception: b=None;time.sleep(5)
            if not b: print('yok',y,q);continue
            z=zipfile.ZipFile(io.BytesIO(b));rd=lambda n,c:pd.read_csv(z.open(n+'.tsv'),sep='\t',usecols=c,dtype=str,quoting=3,on_bad_lines='skip')
            t=rd('NONDERIV_TRANS',['ACCESSION_NUMBER','TRANS_CODE','TRANS_SHARES','TRANS_PRICEPERSHARE','TRANS_ACQUIRED_DISP_CD']);t=t[(t.TRANS_CODE=='P')&(t.TRANS_ACQUIRED_DISP_CD=='A')]
            t['val']=pd.to_numeric(t.TRANS_SHARES,errors='coerce')*pd.to_numeric(t.TRANS_PRICEPERSHARE,errors='coerce')
            v=t.groupby('ACCESSION_NUMBER').val.sum()
            s=rd('SUBMISSION',['ACCESSION_NUMBER','FILING_DATE','ISSUERCIK']).set_index('ACCESSION_NUMBER')
            o=rd('REPORTINGOWNER',['ACCESSION_NUMBER','RPTOWNERCIK','RPTOWNER_RELATIONSHIP','RPTOWNER_TITLE']);o=o[o.ACCESSION_NUMBER.isin(v.index)].drop_duplicates('ACCESSION_NUMBER')
            o=o.join(v,on='ACCESSION_NUMBER').join(s,on='ACCESSION_NUMBER');o.to_pickle(fn);time.sleep(.3)
def bayrak():
    import glob
    A=pd.concat([pd.read_pickle(f) for f in sorted(glob.glob(D_+'*q*.pkl'))]);A['g']=pd.to_datetime(A.FILING_DATE,format='%d-%b-%Y',errors='coerce');A['cik']=pd.to_numeric(A.ISSUERCIK)
    r=A.RPTOWNER_RELATIONSHIP.fillna('');A=A[r.str.contains('Director|Officer')&(A.val>0)&(A.val<1e9)]
    A['ust']=A.RPTOWNER_TITLE.fillna('').str.contains(r'chief exec|\bceo\b|chief fin|\bcfo\b|principal (?:exec|fin)',case=False)
    print('alim kaydi',len(A),A.g.min(),A.g.max());O=[]
    for m in pd.date_range('2010-06-30','2026-12-31',freq='ME'):
        w=A[(A.g<=m)&(A.g>m-pd.DateOffset(months=6))];g=w.groupby('cik').agg(kisi=('RPTOWNERCIK','nunique'),top=('val','sum'))
        g['ust']=w[w.ust].groupby('cik').val.sum();g['ay']=m;O.append(g.reset_index())
    return pd.concat(O),A.g.max()
if __name__=='__main__':
    if sys.argv[1]=='indir': indir();sys.exit()
    B,son=bayrak();U=pd.read_pickle(C+'U.pkl').merge(B,on=['cik','ay'],how='left')
    U[['kisi','top','ust']]=U[['kisi','top','ust']].fillna(0);U=U[U.ay<=son+pd.Timedelta(days=5)]
    I1=(U.kisi>=2)&(U.top>=1e5);I2=U.ust>=1e5;I3=U.top>=.001*U.pd;dus=U.z5y<=-.5;uc=U.re>=.5
    R={'I1 kume':I1,'I2 CEO/CFO':I2,'I3 >=%0,1':I3,'I1+dusmus':I1&dus,'I1+dusmus+ucuz':I1&dus&uc,'dusmus+ucuz, alim yok':dus&uc&~I1,'D7+I1':U.D7&I1,'D7, alim yok':U.D7&~I1,'fs2>=.8+I1':(U.fs2>=.8)&I1,'fs2>=.8, alim yok':(U.fs2>=.8)&~I1}
    P=[('2010','2013-12-31'),('2014','2016-12-31'),('2017','2020-12-31'),('2021','2023-11-30')]
    T=U[U.s36.notna()&(U.ay<='2023-11-30')].copy();T['kat']=T.s36.clip(upper=50);T['ke']=T.groupby(['ay','ko']).kat.transform('mean')
    rng=np.random.default_rng(5);O=[]
    for k,m in R.items():
        q=T[m[T.index]];g=np.array([(z.kat.sum(),z.ke.sum(),len(z)) for _,z in q.groupby('t')]);b=[]
        for _ in range(2000): s=g[rng.integers(0,len(g),len(g))].sum(0);b.append((s[0]-s[1])/s[2])
        d=dict(k=k,n=len(q),sirket=q.t.nunique(),x5=q.K5.mean()*100,x3=q.K3.mean()*100,yari=q.Y.mean()*100,med=q.s36.median(),ort=q.kat.mean(),es=q.ke.mean(),lo=np.quantile(b,.025),hi=np.quantile(b,.975))
        for i,(a,c) in enumerate(P,1): w=q[(q.ay>=a)&(q.ay<=c)];d[f'e{i}']=w.kat.mean()/w.ke.mean()
        for a,c,f in(('2023-12-01','2024-11-30','s24'),('2024-12-01','2025-11-30','s12')):
            v=U[(U.ay>=a)&(U.ay<=c)&U[f].notna()];w=v.assign(e=v.groupby(['ay','ko'])[f].transform('mean'))[m[v.index]];d[f]=w[f].clip(upper=50).mean();d[f+'_es']=w.e.mean()
        O.append(d)
    D=pd.DataFrame(O).set_index('k');print(D.round(2).to_string());D.to_csv('iceriden.csv')
    s=U[U.D7&I1&(U.ay==U.ay.max())];print(U.ay.max(),s[['t','kisi','top','ust']].to_string())
