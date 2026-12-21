"""Ay sonu paneli: yalniz t'de bilinen SEC (ilk bildirilen deger, basvuru tarihi) + haftalik Yahoo."""
import pickle,numpy as np,pandas as pd,sys,bisect
from datetime import date
from collections import Counter,defaultdict
from multiprocessing import Pool
C='/home/user/cache/'
D=lambda s:date.fromisoformat(s).toordinal()
MAXK={'REV'}
def seri(fs):
    """anahtar -> (ceyrek{end:(v,known)}, yillik{...}, an{...})"""
    B=defaultdict(dict)
    cur=Counter(f[2] for f in fs if f[0] in('REV','AST','NI')); sonAST=max((f for f in fs if f[0] in('REV','AST','NI') and f[2]!='shares'),key=lambda f:(f[4],f[2]=='USD'),default=None); u0=sonAST[2] if sonAST else 'USD'
    for k,i,u,s,e,v,fl,fm in fs:
        if u!=u0 and u!='shares': continue
        if v is None: continue
        q=(D(s) if s else None,D(e)); r=(i,float(v),D(fl)); o=B[k].get(q)
        if o is None or (abs(v)>abs(o[1]) if k in MAXK else i<o[0]): B[k][q]=r
    Q,Y,A={}, {}, {}
    for k,d in B.items():
        qs,ys,an={}, {}, {}; per=defaultdict(dict)
        for (s,e),(i,v,f) in d.items():
            if s is None: an[e]=(v,f); continue
            n=e-s
            if 80<=n<=101: qs[e]=(v,f)
            if 340<=n<=385: ys[e]=(v,f)
            if n<=385: per[s][e]=(v,f)
        if k not in('SH','SO'):
            for s,m in per.items():
                E=sorted(m)
                for a,b in zip(E,E[1:]):
                    if 80<=b-a<=101 and b not in qs: qs[b]=(m[b][0]-m[a][0],max(m[b][1],m[a][1]))
        Q[k],Y[k],A[k]=qs,ys,an
    return u0,Q,Y,A
def yak(d,e,tol=12):
    if e in d: return d[e]
    for x in d:
        if abs(x-e)<=tol: return d[x]
    return None
def al(d,e,t):
    r=yak(d,e); return r[0] if r and r[1]<=t else np.nan
def sonn(d,t,yas):
    b=[e for e,(v,f) in d.items() if f<=t and t-e<=yas]
    return max(b) if b else None
def ttm(Q,Y,k,e,t):
    q=Q.get(k,{}); v=[al(q,e-int(91.3*j),t) for j in range(4)]
    if not np.isnan(v).any(): return sum(v)
    return al(Y.get(k,{}),e,t)
def b(x,y): return x/y if y and y>0 and np.isfinite(y) else np.nan
def temel(ser,t):
    u,Q,Y,A=ser; r={}
    qR=Q.get('REV',{});e=sonn(qR,t,200); yil=False
    eY=sonn(Y.get('REV',{}),t,560)
    if e is None or (eY and eY>e+20):
        e=eY; yil=True
    if e is None:
        e=sonn(A.get('AST',{}),t,560); r['gelirsiz']=1.
        if e is None: return None
    T=lambda k,g=0: ttm(Q,Y,k,e-g,t)
    R=T('REV');R1=T('REV',365);R2=T('REV',731);R3=T('REV',1096)
    r.update(donem=e,rev=R,g=b(R,R1)-1,g_on=b(R1,R2)-1,usd=float(u=='USD'),yil=float(yil))
    r['g3']=b(R,R3)**(1/3)-1 if R and R>0 else np.nan
    if not yil:
        q=[al(qR,e-int(91.3*j),t) for j in range(9)]
        gq=[b(q[j],q[j+4])-1 for j in range(5)]
        r['gq']=gq[0];r['ivme']=gq[0]-gq[1];r['ivme4']=gq[0]-gq[4];r['ivme2']=float(gq[0]>gq[1]>gq[2]) if np.isfinite(gq[:3]).all() else np.nan
        r['qoq']=b(q[0],q[1])-1
    mx=[ttm(Q,Y,'REV',e-int(91.3*j),t) for j in range(0,13)]; mx=[x for x in mx if np.isfinite(x)]
    r['rev_tepe']=b(R,max(mx)) if mx else np.nan
    def gm(g):
        gp=T('GP',g)
        if not np.isfinite(gp): gp=T('REV',g)-T('COGS',g)
        return b(gp,T('REV',g))
    r['bm']=gm(0);r['d_bm']=r['bm']-gm(365)
    op,op1=T('OP'),T('OP',365);ni,ni1=T('NI'),T('NI',365)
    r['fm']=b(op,R);r['d_fm']=r['fm']-b(op1,R1);r['nm']=b(ni,R);r['ni']=ni;r['op']=op
    r['kara_gecis']=float(op>0>=op1) if np.isfinite(op+op1) else np.nan
    if not yil:
        oq,oq4=al(Q.get('OP',{}),e,t),al(Q.get('OP',{}),e-365,t)
        r['d_fmq']=b(oq,q[0])-b(oq4,q[4])
        def gq1(j):
            p=al(Q.get('GP',{}),e-int(91.3*j),t)
            if not np.isfinite(p): p=q[j]-al(Q.get('COGS',{}),e-int(91.3*j),t)
            return b(p,q[j])
        r['d_bmq']=gq1(0)-gq1(4)
    ocf,cx,cx1=T('OCF'),T('CAP'),T('CAP',365)
    r['fcf']=ocf-(cx if np.isfinite(cx) else 0);r['fcfm']=b(r['fcf'],R);r['cx_s']=b(cx,R);r['cx_g']=b(cx,cx1)-1
    r['rd_s']=b(T('RD'),R);r['rd']=T('RD');r['rd_g']=b(T('RD'),T('RD',365))-1
    a=lambda k,g=0: al(A.get(k,{}),e-g,t)
    ca,st,de,dc=a('CASH'),a('STI'),a('DEBT'),a('DEBTC')
    r['netn']=np.nan_to_num(ca)+np.nan_to_num(st)-np.nan_to_num(de)-np.nan_to_num(dc) if np.isfinite(ca) else np.nan
    r['ast_g']=b(a('AST'),a('AST',365))-1;r['oz_a']=b(a('EQ'),a('AST')) if a('EQ')>0 else (0. if np.isfinite(a('EQ')) else np.nan)
    r['stok_fark']=b(a('INV'),a('INV',365))-1-r['g'];r['rpo_g']=b(a('RPO'),a('RPO',365))-1;r['dr_g']=b(a('DR'),a('DR',365))-1
    r['rpo_s']=b(a('RPO'),R);r['roa']=b(ni,a('AST'));r['roic']=b(op,np.nan_to_num(a('EQ'))+np.nan_to_num(de))
    so=A.get('SO',{});es=sonn(so,t,560)
    if es: r['so']=so[es][0];r['so_t']=so[es][1]
    sh=Q.get('SH',{}) if not yil else Y.get('SH',{});es=sonn(sh,t,560)
    if es:
        r['sh']=sh[es][0];r['sh_t']=sh[es][1];p=yak(sh,es-365)
        if p and p[1]<=t: r['sh1']=p[0];r['sh1_t']=p[1]
    return r
AY=pd.date_range('2005-01-31','2026-12-31',freq='ME')
def fiyat(p):
    ts=np.array(p['ts']);d=(ts//86400+719163).astype(int)+4 # hafta bitisi cuma
    f=lambda k:np.array([np.nan if x is None else x for x in p[k]],float)
    X=pd.DataFrame({'d':d,'c':f('c'),'a':f('adj'),'v':f('v'),'h':f('h')}).dropna(subset=['c','a'])
    X=X[X.c>0].drop_duplicates('d')
    return X
def sirket(arg):
    t,c,p,fs,sic=arg
    X=fiyat(p)
    if len(X)<8: return None
    d=X.d.values;cl=X.c.values;ad=X.a.values;v=X.v.values
    sp=[((x//86400)+719163,n/m) for x,n,m in p['sp'] if n and m]
    def kat(g): # g gununden sonraki bolunmeler
        z=1.
        for s,o in sp:
            if s>g: z*=o
        return z
    ser=seri(fs) if fs else None; O=[]; onb={}
    fl=sorted({D(x[6]) for x in fs}) if fs else []
    lr=np.diff(np.log(ad),prepend=np.nan)
    for m in AY:
        g=m.toordinal(); i=bisect.bisect_right(d,g)-1
        if i<8 or g-d[i]>14: continue
        r={'t':t,'cik':c,'ay':m,'sic':sic,'c':cl[i],'yas':(d[i]-d[0])/365.25}
        pr=lambda w: ad[i]/ad[i-w]-1 if i>=w else np.nan
        r.update(r1=pr(4),r3=pr(13),r6=pr(26),r12=pr(52),r12_1=ad[i-4]/ad[i-52]-1 if i>=52 else np.nan,r36=pr(156))
        r['z52']=ad[i]/ad[max(0,i-51):i+1].max()-1; r['z5y']=ad[i]/ad[max(0,i-259):i+1].max()-1; r['dip52']=ad[i]/ad[max(0,i-51):i+1].min()-1
        if i>=40: r['ort40']=ad[i]/ad[i-39:i+1].mean()-1
        if i>=50: r['egim40']=ad[i-39:i+1].mean()/ad[i-49:i-9].mean()-1
        if i>=52:
            r['oyn']=np.nanstd(lr[i-51:i+1])*52**.5; r['oyn_dar']=np.nanstd(lr[i-9:i+1])/max(np.nanstd(lr[i-51:i+1]),1e-9)
        dv=np.nan_to_num(v*cl); r['dhac']=dv[max(0,i-12):i+1].mean()/5
        if i>=52: r['hac_art']=dv[i-12:i+1].mean()/max(dv[i-51:i-12].mean(),1)
        if i>=26:
            u=lr[i-25:i+1]>0; r['yuk_hac']=v[i-25:i+1][u].sum()/max(np.nansum(v[i-25:i+1]),1)
        r['fham']=cl[i]*kat(d[i])
        for ad_,ay in(('s12',12),('s24',24),('s36',36)):
            h=(m+pd.DateOffset(months=ay)+pd.offsets.MonthEnd(0)).toordinal()
            if h<=AS_OF:
                j=bisect.bisect_right(d,h)-1
                r[ad_]=ad[j]/ad[i]; 
                if ay==36: r['mak36']=ad[i+1:j+1].max()/ad[i] if j>i else np.nan; r['min36']=ad[i+1:j+1].min()/ad[i] if j>i else np.nan
        h=(m+pd.DateOffset(months=1)+pd.offsets.MonthEnd(0)).toordinal();j=bisect.bisect_right(d,h)-1
        if h<=AS_OF: r['s1']=ad[j]/ad[i]
        if ser and g>fl[0]:
            n=bisect.bisect_right(fl,g); 
            if n not in onb: onb[n]=temel(ser,g)
            f=onb[n]
            if f and g-f['donem']<=(200 if not f.get('yil',1) else 560):
                r.update(f)
                so=f.get('so',np.nan)*kat(f['so_t']) if 'so' in f else np.nan
                sh=f.get('sh',np.nan)*kat(f['sh_t']) if 'sh' in f else np.nan
                if 'sh1' in f: r['seyr']=sh/(f['sh1']*kat(f['sh1_t']))-1 if f['sh1']>0 else np.nan
                n_=np.nanmax([so,sh]) if np.isfinite(so) or np.isfinite(sh) else np.nan
                r['pd']=n_*cl[i] if p.get('cur')=='USD' else np.nan
        O.append(r)
    return pd.DataFrame(O) if O else None
AS_OF=D('2026-12-18')
if __name__=='__main__':
    from indir import live
    P=pickle.load(open(C+'px.pkl','rb'));F=pickle.load(open(C+'facts.pkl','rb'));S={}
    T=live(); L=[]; g=set()
    sec=sys.argv[1].split(',') if len(sys.argv)>1 else None
    for t in sorted(T,key=lambda x:(len(x),x)):
        c=T[t]
        if sec and t not in sec: continue
        if not c or c in g or not P.get(t) : continue
        g.add(c); s=S.get(c) or {}
        L.append((t,c,P[t],(F.get(c) or {}).get('f'),s.get('sic')))
    print(len(L))
    with Pool(4) as pool: O=[x for x in pool.imap_unordered(sirket,L,8) if x is not None]
    X=pd.concat(O,ignore_index=True).drop(columns=['so','so_t','sh','sh_t','sh1','sh1_t'],errors='ignore')
    X.to_pickle(C+('panel_t.pkl' if sec else 'panel.pkl')); print(X.shape)
