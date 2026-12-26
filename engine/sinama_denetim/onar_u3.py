"""u3b: ayarda kullanılmamış hisselerin düzeltilmiş evreni (ChatGPT bulgusu 8083365789, d14).
1) Seçim kaydı: SEC karışık sıra (2400) → Yahoo'da >300 gün (indir.py) → bir ara 20 g ort. ≥20 M$ olmuş → ilk evrenin tuttuğu önek. Eski ≥700 gün şartı ileriye baktığı için KALKTI;
   300 günlük geçmiş ve 20 M$ şartı zaten her tarihte o güne kadarki veriyle uygulanır (d4/d5/havuz).
2) Hiçbir hisse geçmişten silinmez. +%300 üstü günler hacme göre ikiye ayrılır: hacim önceki 20 g ortalamasının 2 katından azsa kaydedilmemiş birleştirme (fiyat atlar, işlem yok)
   → bölünme düzeltmesi gibi önceki fiyatlar oranla çarpılır; hacim patlamışsa gerçek hareket → dokunulmaz. Temettü düzeltmesiyle ≤0'a inen seriler yalnız bölünme düzeltmeli fiyattan alınır.
3) bilinen.pkl: her hisse için ≤0 fiyatın ya da +%300 günün İLK görüldüğü tarih (o günden SONRASI için eleme yapılabilir)."""
import pandas as pd, numpy as np, yfinance as yf, csv
def onar(d):
    """(onarılmış seri, gerçek +%300 günleri, kayıtsız birleştirme sayısı, gerçek sayısı). Sınıflandırma hacme dokunulmadan ÖNCE, tek yerde yapılır."""
    d=d.copy(); p=d.Close.pct_change(); vo=d.Volume.shift(1).rolling(20,min_periods=5).mean(); gun=p.index[p>3]; sahte=[x for x in gun if d.Volume[x]<2*vo[x]]; gercek=[x for x in gun if x not in set(sahte)]
    for x in sahte:
        k=1+p[x]; m=d.index<x; d.loc[m,['Open','High','Low','Close']]*=k; d.loc[m,'Volume']=d.Volume[m]/k
    return d,gercek,len(sahte),len(gercek)
def ana():
    D=pd.read_pickle('u3.pkl'); T=[t for t in D if t not in ('SPY','QQQ')]
    top=lambda d:(d.Close*d.Volume).rolling(20).mean().max()
    kisa_=[t for t in T if top(D[t])>=2e7]; eski=[t for t in kisa_ if len(D[t])>=700][:550]; onek=T[:T.index(eski[-1])+1]; sec=[t for t in kisa_ if t in set(onek)]
    Y={}; S=[]; B={}
    for t in sec:
        d=D[t].astype(float); neg=int((d[['Open','High','Low','Close']]<=0).any(axis=1).sum()); d0=d
        if neg:
            r=yf.download(t,start='1989-01-01',end='2026-12-19',auto_adjust=False,progress=False,multi_level_index=False)[['Open','High','Low','Close','Volume']].dropna(subset=['Close']); d=r.astype(float)
        d,ilk,h,g=onar(d)
        ilk+=list(d0.index[(d0[['Open','High','Low','Close']]<=0).any(axis=1)][:1])
        if ilk: B[t]=min(ilk)
        Y[t]=d; S.append((t,len(d),str(d.index[0].date()),str(d.index[-1].date()),t in set(eski),neg,h,g,str(B[t].date()) if t in B else ''))
    pd.to_pickle({**Y,'SPY':pd.read_pickle('u0.pkl')['SPY']},'u3b.pkl'); pd.to_pickle(B,'bilinen.pkl')
    S=pd.DataFrame(S,columns='hisse gun_sayisi ilk son eski_evrende negatif_gun kayitsiz_birlestirme gercek_300 ilk_bilinen'.split()); S.to_csv('u3_secim_kaydi.csv',index=False)
    print('SEC önek',len(onek),'likit olmuş',len(sec),'eski',len(eski),'eklenen kısa geçmiş',int((~S.eski_evrende).sum())); print(S[['negatif_gun','kayitsiz_birlestirme','gercek_300']].gt(0).sum()); q=pd.concat([Y[t].Close.pct_change().rename(t) for t in sec],axis=1); print('kalan <-%75 gün',int((q.loc['2010':]<-.75).sum().sum()), 'son gün 2026-12 öncesi biten seri',int((pd.to_datetime(S.son)<'2026-12-01').sum()))
if __name__=='__main__': ana()
