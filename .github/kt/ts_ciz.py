"""Geçici: TrendSpider görsellerindeki hisselerde ts_formasyon taraması + koyu temada örnek çizim."""
import sys, os, json, numpy as np, yfinance as yf, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
sys.path.insert(0,'engine'); import ts_formasyon as T
S=sys.argv[1].split(','); OUT='engine/sinama_abd/ts_cizim'; os.makedirs(OUT,exist_ok=True)
X=yf.download(S,period='3y',interval='1d',auto_adjust=False,group_by='ticker',progress=False,threads=True)
BG='#131722'; GR='#26A69A'; RD='#EF5350'; sonuc={}
def ciz(t,df,R,fn):
    n=len(df); bas=min([r['bas'] for r in R]+[n-150]); s=max(0,min(bas-10,n-120)); s=max(s,n-420); v=df.iloc[s:]; x=np.arange(len(v))
    fig=plt.figure(figsize=(13,6.2),facecolor=BG); ax=fig.add_axes([0.05,0.24,0.88,0.68],facecolor=BG); av=fig.add_axes([0.05,0.06,0.88,0.16],facecolor=BG,sharex=ax)
    up=v.Close.values>=v.Open.values; col=np.where(up,GR,RD)
    ax.vlines(x,v.Low,v.High,color=col,lw=0.7); ax.bar(x,np.abs(v.Close-v.Open).values+1e-9,bottom=np.minimum(v.Open,v.Close).values,color=col,width=0.65)
    av.bar(x,v.Volume.values,color=col,width=0.65,alpha=0.6)
    for r in R:
        c=r['cizim']
        for l in c['lines']:
            ax.plot([l['p1'][0]-s,l['p2'][0]-s],[l['p1'][1],l['p2'][1]],color='#E5E7EB' if l['color']==T.CIZ else l['color'],lw=l.get('width',1.8)*0.9,ls='--' if l.get('dashed') else '-',solid_capstyle='round')
        for m in c['markers']:
            i=m['i']-s
            if i<0: continue
            yc=(v.High.values[i]+v.Low.values[i])/2
            ax.scatter([i],[yc],s=520 if r['tur']!='ortalama' else 260,facecolors=(0.09,0.64,0.29,0.18) if m['color']==T.YUK else (0.86,0.15,0.15,0.18) if m['color']==T.ASA else 'none',edgecolors=m['color'] if m['color']!=T.CIZ else '#E5E7EB',linewidths=1.6)
        for k in c['kutular']:
            i1=k['i1']-s; i2=k['i2']-s
            ax.add_patch(Rectangle((i1,k['alt']),i2-i1+3,k['ust']-k['alt'],facecolor=(0.23,0.47,0.79,0.22),edgecolor='#3A78C9',lw=1))
            if k['text']: ax.text(i1+(i2-i1)/2,k['ust'],k['text'],color='#E5E7EB',fontsize=8,ha='center',va='bottom',bbox=dict(facecolor='#1E3A5F',edgecolor='#3A78C9',boxstyle='round,pad=0.25'))
    for a in (ax,av):
        a.tick_params(colors='#9CA3AF',labelsize=8); [sp.set_color('#2A2E39') for sp in a.spines.values()]; a.grid(color='#1F2430',lw=0.5)
    ax.yaxis.tick_right(); av.set_yticks([])
    tk=np.linspace(0,len(v)-1,8).astype(int); av.set_xticks(tk); av.set_xticklabels([v.index[i].strftime('%d %b %y') for i in tk]); plt.setp(ax.get_xticklabels(),visible=False)
    mx=max([l['p2'][0]-s for r in R for l in r['cizim']['lines']]+[len(v)]); ax.set_xlim(-2,mx+6)
    ad=' · '.join(f"{r['ad']} ({r['durum']}, {df.index[r['gun']].strftime('%d.%m')})" for r in R)
    fig.text(0.05,0.95,f'{t}  GÜNLÜK',color='white',fontsize=15,weight='bold'); fig.text(0.05,0.925,ad,color='#9CA3AF',fontsize=9)
    fig.text(0.93,0.95,'sınanmamış · bilgi',color='#6B7280',fontsize=8,ha='right')
    fig.savefig(fn,dpi=110,facecolor=BG); plt.close(fig)
for t in S:
    try: df=X[t][['Open','High','Low','Close','Volume']].dropna(subset=['Close'])
    except Exception: print(t,'veri yok'); sonuc[t]='veri yok'; continue
    if len(df)<100: print(t,'kısa',len(df)); sonuc[t]=f'kısa {len(df)}'; continue
    A=T.diziler(df); bul={}
    for k in range(0,11):                     # son 10 işlem günündeki her gün için o günkü veriyle tara
        e=len(df)-k; R=T.tara(df.iloc[:e],T.dilim(A,0,e))
        for r in R:
            r['asof']=str(df.index[e-1].date()); o=bul.get(r['ad'])
            if o is None or (r['durum']=='kırılım' and o['durum']!='kırılım'): bul[r['ad']]=r      # en yeni; kırılım varsa o
    R=list(bul.values()); sonuc[t]=[dict(ad=r['ad'],durum=r['durum'],gun=str(df.index[r['gun']].date()),asof=r['asof'],seviye=round(r['seviye'],2)) for r in R]
    print(t,sonuc[t])
    sec=sorted([r for r in R if r['tur'] not in ('ortalama','bosluk')],key=lambda r:(r['durum']!='kırılım',-r['gun']))
    fin=[r for r in R if r['tur']=='fincan'][:1]
    cizilen=fin or ([r for r in R if r['tur']=='ortalama'][:1]+[r for r in R if r['tur']=='bosluk'][:1]+sec[:1])
    if cizilen: ciz(t,df,cizilen,f'{OUT}/{t}.png')
json.dump(sonuc,open(f'{OUT}/karsilastir.json','w'),ensure_ascii=False,indent=1)
