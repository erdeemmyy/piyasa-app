"""Run python engine/indicator_lab.py on deney/chatgpt-spy-500.
Independent indicator implementations, not vendor outputs.
Reference https://help.trendspider.com/kb/indicators
2010-25 historical sensitivity check, no untouched holdout.
"""
import numpy as np
import pandas as pd
from exposure500 import account,DATA,YEARS

def wma(s,n):
    v=np.arange(1,n+1)
    return s.rolling(n).apply(lambda x: x@v/v.sum(),raw=True)

def features(s):
    # Daily KAMA(10,2,30), HMA(55), close-based Ulcer(14).
    path=s.diff().abs().rolling(10).sum()
    er=s.diff(10).abs().div(path.where(path>0)).fillna(0)
    alpha=(er*(2/3-2/31)+2/31)**2
    k=s.copy().astype(float)
    k.iloc[:9]=np.nan
    k.iloc[9]=s.iloc[:10].mean()
    z=k.to_numpy(copy=True)
    for i in range(10,len(z)):
        z[i]=z[i-1]+alpha.iat[i]*(s.iat[i]-z[i-1])
    hull=wma(2*wma(s,27)-wma(s,55),7)
    ulcer=((100*(s/s.rolling(14).max()-1))**2).rolling(14).mean()**.5
    return pd.DataFrame(dict(KAMA=z,HMA=hull,Ulcer=ulcer),index=s.index)

def monthly(s):
    d=features(s)
    m=s.index.to_period('M')
    close=s.groupby(m).last()
    cop=wma(100*(close.pct_change(11)+close.pct_change(14)),10)
    # Own overlays. Risk-off means target 50%, otherwise 100%.
    flags=pd.DataFrame(dict(Trend=close<close.rolling(10).mean(),
        KAMA=(s<d.KAMA).groupby(m).last(),
        Hull=(d.HMA.diff()<0).groupby(m).last(),
        Ulcer=(d.Ulcer>d.Ulcer.rolling(252).quantile(.8)).groupby(m).last(),
        Coppock=cop<0))
    targets=(1-.5*flags.astype(float)).reindex(m-1)
    targets.index=s.index
    targets['SPY']=1.
    return targets

def study(s):
    w=monthly(s)
    cut='2019-06-03'
    pd.testing.assert_frame_equal(w.loc[:cut],monthly(s.loc[:cut]))
    assert w.loc["2010":"2025"].notna().all().all()
    rows=[]
    for rule in w:
        for y in YEARS:
            p=s.loc[str(y)]
            end,dd,_=account(p,w[rule])
            rows.append((rule,y,end,dd))
    return pd.DataFrame(rows,columns=['rule','year','end','dd'])

def stats(t):
    r=t.end/500-1
    return pd.Series(dict(median=t.end.median(),worst=t.end.min(),loss=(r<0).sum(),
        geo=np.expm1(np.log1p(r).mean())*100,DD=t.dd.min()*100,sharpe=r.mean()/r.std(ddof=1)))

def main():
    data=pd.read_csv(DATA/'yahoo.csv',index_col=0,parse_dates=True)
    constant=features(pd.Series(np.full(320,100.)))
    assert np.allclose(constant.iloc[-1],[100,100,0])
    assets='SPY XLK XLF XLE XLV XLI XLY XLP XLU XLB'.split()
    runs={k:study(data[k].dropna().sort_index()) for k in assets}
    spy=runs['SPY']
    def summary(df):
        return pd.DataFrame({r:stats(g) for r,g in df.groupby('rule')}).T
    scores=summary(spy)
    print(scores.round(3))
    assert round(scores.loc['Trend','median'],2)==567.12
    assert round(scores.loc['SPY','median'],2)==575.10
    sector=pd.concat({k:summary(runs[k]) for k in assets[1:]})
    for r in scores.index:
        a,b=sector.xs(r,level=1),sector.xs('Trend',level=1)
        good=(a.geo>b.geo)&(a.DD>b.DD)
        print(r,'sector joint wins',good.sum(),'vs hold',sum(a.geo>sector.xs('SPY',level=1).geo))
    # Worst-year deletion, including all 16 omissions for both rules.
    drops=pd.DataFrame({y:summary(spy[spy.year!=y]).DD for y in YEARS}).T
    print('trend minus hold DD, percentage points', (drops.Trend-drops.SPY).round(2).to_dict())
    print('worst DD years',spy.loc[spy.groupby('rule').dd.idxmin(),['rule','year']])
    for y in [2020,2022]:
        print(y,summary(spy[spy.year!=y]).DD.round(3).to_dict())
    pd.concat(runs,names=['asset','row']).reset_index().drop(columns='row').to_csv('annual_indicator_lab.csv',index=False)
    import matplotlib.pyplot as plt
    fig,ax=plt.subplots(figsize=(8,4.7))
    for label,row in scores.iterrows():
        color='#156658' if label=='Trend' else '#263B67' if label=='SPY' else '#BE522C'
        ax.scatter(-row.DD,row.geo,c=color,s=68)
        ax.annotate({'Trend':'10 ay','SPY':'Al-tut'}.get(label,label),(-row.DD,row.geo),xytext=(7,5),textcoords='offset points',color=color,weight='bold')
    ax.margins(.26)
    ax.set_xlabel('Yıl içi en büyük düşüş büyüklüğü (%)')
    ax.set_ylabel('Yıllık bileşik net getiri (%)')
    ax.set_title('SPY   /   Daha yüksek getiri ve daha küçük düşüş sol üstte',loc='left',weight='bold')
    ax.grid(alpha=.18)
    fig.text(.10,.025,'2010–2025  •  Her yıl 500 USD  •  Emir başına 1,50 USD + %0,10  •  Nakit getirisi sıfır',fontsize=9)
    fig.tight_layout(rect=(0,.06,1,1))
    fig.savefig('indicator-lab.png',dpi=150)
    from pathlib import Path
    template="""<!doctype html><html lang="tr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Key • Gösterge karşılaştırması</title>
<style>body{background:#0b1521;color:#eaf1fa;max-width:860px;margin:auto;padding:25px 14px;font:15px/1.5 system-ui}h1{font-size:clamp(23px,5vw,36px);margin:8px 0}small,b{color:#7ce6c8}p,summary{color:#bccbdb}select{font:inherit;color:white;background:#203349;border:1px solid #53677d;padding:9px;border-radius:8px;margin:6px 6px 12px 0}section{border-radius:16px;background:#142438;padding:14px;margin:12px 0;overflow:auto}table{width:100%;font-size:14px;font-variant-numeric:tabular-nums;border-collapse:collapse;white-space:nowrap}td,th{text-align:right;padding:10px 7px;border-bottom:1px solid #293d51}td:first-child,th:first-child{text-align:left;position:sticky;left:0;background:#142438}th{color:#a7bacb;font-size:12px}summary{cursor:pointer}a{color:#94dfce}h3{margin:8px 0}label{display:inline-block}#msg{color:#f3d09a}</style>
<small>KEY   /   ABD   •   ARAŞTIRMA</small><h1>Gösterge karşılaştırması</h1><p>2010–2025 • Her yıl 500 USD ile ayrı bir deneme. Bir yılın etkisini görmek için o yılı dışarıda bırak.</p>
<label>Varlık<br><select id="asset"></select></label><label>Hariç tutulan yıl<br><select id="omit"></select></label>
<section><b id="summary"></b><div id="msg"></div><table><thead><tr><th>Yöntem</th><th>Net / yıl</th><th>En sert düşüş</th><th>Medyan $</th><th>Zarar yılı</th><th>Sharpe</th></tr></thead><tbody id="results"></tbody></table></section>
<section><h3>Yıllık sonuçlar</h3><select id="rule" aria-label="Karşılaştırılan yöntem"></select> <span>ve al-tut</span><table><thead><tr><th>Yıl</th><th>Model $</th><th>Al-tut $</th><th>Fark $</th></tr></thead><tbody id="annual"></tbody></table></section>
<details open><summary>Hangi koşulda SPY veya seçili ETF payı %50’ye düşüyor?</summary>
<p>10 ay • Kapanış son 10 ay sonunun ortalamasının altında.<br>KAMA • Kapanış, 10/2/30 uyarlanabilir ortalamanın altında.<br>Hull • 55 günlük Hull ortalaması önceki güne göre düşüyor.<br>Ulcer • 14 günlük kapanış bazlı düşüş endeksi son 252 seansın 80. yüzdeliğini aşıyor.<br>Coppock • 11 ve 14 aylık değişim toplamının 10 aylık ağırlıklı ortalaması negatif.</p>
<p>Diğer durumda hedef %100. Önceki ay sonu verisiyle ilk seans kapanışında, hedef değişince işlem. Yıl sonunda satış. Parçalı pay, emir başına 1,50 USD + %0,10, nakit getirisi sıfır. Yıllık getiri geometrik ortalama, düşüş yıl içi zirveden en büyük kayıp, Sharpe yıllık getiri dizisinden ve sıfır risksiz faizle hesaplandı. Vergi ve kur hariç. Dışarıda bırakılan yıl performans hesabından çıkarılır, geçmiş gösterge serisinden silinmez.</p>
<p>Bu kurallar bağımsız simülasyonlardır. <a href="https://help.trendspider.com/kb/indicators">TrendSpider kataloğu</a> yöntem seçiminde kullanıldı. Gerçek emir yok. Veriler piyasa-app içindeki yahoo.csv dosyasından. Sektörler birbiriyle ilişkili ve dönem daha önce kullanıldı.</p></details>
<script>
const data=DATAHERE, $=id=>document.getElementById(id), names={SPY:'Al-tut',Trend:'10 ay',Coppock:'Coppock',Ulcer:'Ulcer',Hull:'Hull',KAMA:'KAMA'},fmt=x=>x.toFixed(2).replace('.',','),pct=x=>'%'+fmt(100*x),avg=v=>v.reduce((a,b)=>a+b,0)/v.length;
function options(id,values){$(id).innerHTML=values.map(([k,v])=>'<option value="'+k+'">'+v+'</option>').join('');$(id).onchange=render}
options('asset',Array.from(new Set(data.map(d=>d.asset)),x=>[x,x]));options('omit',[['','Hiçbiri'],...Array.from({length:16},(_,i)=>[2010+i,2010+i])]);options('rule',Object.entries(names).slice(1));
function render(){
const list=k=>data.filter(d=>d.asset===$('asset').value&&d.rule===k&&String(d.year)!==$('omit').value);
const base=list('SPY'),n=base.length;
const rows=Object.keys(names).map(k=>{
 const a=list(k),v=a.map(d=>d.end).sort((a,b)=>a-b),r=v.map(x=>x/500-1),mean=avg(r);
 return {k,geo:Math.exp(avg(r.map(x=>Math.log1p(x))))-1,dd:Math.min(...a.map(d=>d.dd)),med:(v[Math.floor(n/2)]+v[Math.floor((n-1)/2)])/2,bad:r.filter(x=>x<0).length,sh:mean/Math.sqrt(avg(r.map(x=>(x-mean)**2))*n/(n-1))}});
$('summary').textContent=$('asset').value+' • '+n+' yıl';
$('msg').textContent='10 aylık kuralı hem getiride hem düşüşte geçen aday sayısı '+rows.slice(2).filter(x=>x.geo>rows[1].geo&&x.dd>rows[1].dd).length+' / 4';
const tr=arr=>'<tr>'+arr.map(x=>'<td>'+x+'</td>').join('')+'</tr>';
$('results').innerHTML=rows.map(x=>tr([names[x.k],pct(x.geo),pct(x.dd),fmt(x.med),x.bad+'/'+n,fmt(x.sh)])).join('');
$('annual').innerHTML=list($('rule').value).map((x,i)=>tr([x.year,fmt(x.end),fmt(base[i].end),fmt(x.end-base[i].end)])).reverse().join('')}
render()
</script></html>"""
    raw=pd.read_csv("annual_indicator_lab.csv").to_json(orient='records',double_precision=14)
    Path('Key-Gosterge.html').write_text(template.replace('DATAHERE',raw),encoding='utf-8')
if __name__=='__main__':
    main()
