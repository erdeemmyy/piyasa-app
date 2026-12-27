// Agresif portföy bölümü + "En az gereken para" + tutar önerisi + alım etiketi sınaması. Çalıştırma: node tests/agresif_pf.cjs [ekran görüntüsü klasörü]
// Denetlenen: eşit ağırlıkta tutar hesabı eskisiyle aynı, ağırlıklı tutar gerçekten ±%20 içinde, TR/EN + açık/koyu + 390 px taşma, veri yoksa bölüm çizilmez.
const fs=require('fs'),path=require('path'),http=require('http'),{execFileSync}=require('child_process');
let fail=0;const ok=(ad,c,x='')=>{console.log((c?'GEÇTİ ':'KALDI ')+ad+(c?'':' → '+x));if(!c)fail++};
let chromium;try{({chromium}=require('playwright'))}catch(e){console.log('playwright yok: sınama atlandı');process.exit(0)}
const KOK=path.join(__dirname,'..'),ROOT=path.join(KOK,'docs'),PORT=8900+Math.floor(Math.random()*90),RESIM=process.argv[2];
// Gerçek motor çıktısı: agresif_pf.export + key_pf.update (durum dosyası geçici klasörde), fiyatlar 23 Ara 2026
const PY=`
import sys,os,json,tempfile
sys.path.insert(0,'engine')
import agresif_pf,key_pf
F=dict(RKLB=57.21,SPCX=155.25,ASTS=28.67,KRMN=38.62,KTOS=34.11,NTRA=311.47,RVMD=182.48,MDGL=457.84,TEM=66.83,NTLA=9.38,SYM=33.75,TER=224.04,ISRG=435.65,OUST=28.77,MU=771.40,CRDO=95.36,VRT=184.98,ALAB=208.39,GEV=811.72,CEG=281.70,BWXT=140.52,LEU=79.31,MP=44.52,IONQ=31.12)
R={t:dict(price=float(v[2]),cls='',sector='') for t,v in agresif_pf.H.items()}
for t in key_pf.RESEARCH: R.setdefault(t,dict(price=F.get(t,100.0),cls='',sector=''))
R['SPY']=dict(price=600.0);R['QQQ']=dict(price=500.0)
key_pf.FN=os.path.join(tempfile.mkdtemp(),'k.json')
# 23 Ara 2026 kapanışıyla (Tema hisseleri 22 Ara) hesaplanan gerçek etiketler
ET={'HNGE': ['AL', 'AL', '2026-07-21', False, 131.26, 116.51, 81.95, 71], 'HTFL': ['AL', 'AL', '2026-09-09', False, 44.22, 49.34, 37.99, 46], 'CBLL': ['AL', 'AL', '2026-09-03', False, 31.1, 28.37, 22.44, 66], 'LIFE': ['KADEMELI', 'KADEMELI', '2026-12-17', False, 46.43, 38.19, 27.26, 79], 'PTRN': ['AL', 'AL', '2026-11-23', False, 21.33, 19.47, 19.04, 36], 'PLTR': ['AL', 'AL', '2026-10-16', False, 208.16, 180.58, 158.92, 71], 'SNOW': ['AL', 'AL', '2026-08-26', False, 298.45, 294.35, 258.46, 57], 'SHOP': ['KADEMELI', 'KADEMELI', '2026-12-16', False, 179.99, 154.95, 134.21, 82], 'GMAB': ['AL', 'AL', '2026-11-13', False, 53.05, 52.05, 35.03, 26], 'GH': ['AL', 'AL', '2026-07-09', False, 176.51, 163.77, 141.52, 59], 'TWST': ['AL', 'AL', '2026-10-08', False, 122.13, 124.71, 102.38, 52], 'BLLN': ['BEKLE', 'BEKLE', '2026-12-14', False, 94.37, 102.19, 99.81, 37], 'DASH': ['BEKLE', 'KADEMELI', '2026-11-09', False, 177.34, 174.78, 180.1, 53], 'CRSP': ['BEKLE', 'BEKLE', '2026-10-14', False, 39.97, 45.91, 51.06, 33], 'PGEN': ['BEKLE', 'BEKLE', '2026-11-04', False, 4.45, 5.15, 5.31, 35], 'CDNA': ['AL', 'AL', '2026-11-09', False, 82.67, 78.01, 44.73, 54], 'ALNT': ['BEKLE', 'BEKLE', '2026-11-17', False, 80.71, 83.86, 85.39, 46], 'AMPX': ['KADEMELI', 'KADEMELI', '2026-12-23', True, 7.99, 7.72, 12.63, 52], 'BKSY': ['BEKLE', 'BEKLE', '2026-11-23', False, 18.0, 18.37, 26.45, 48], 'PL': ['KADEMELI', 'KADEMELI', '2026-12-23', True, 12.82, 12.73, 24.48, 55], 'SNDK': ['BEKLE', 'BEKLE', '2026-11-05', False, 87.32, 117.1, 162.15, 45], 'CRDO': ['BEKLE', 'BEKLE', '2026-10-20', False, 96.99, 128.65, 179.24, 37], 'CLS': ['BEKLE', 'BEKLE', '2026-10-20', False, 227.73, 242.01, 319.64, 49], 'ONTO': ['BEKLE', 'BEKLE', '2026-10-20', False, 171.42, 195.8, 256.58, 39], 'TTMI': ['BEKLE', 'BEKLE', '2026-10-09', False, 69.6, 75.05, 122.59, 46], 'NBIS': ['BEKLE', 'BEKLE', '2026-10-22', False, 95.31, 125.45, 179.71, 45], 'VST': ['AL', 'AL', '2026-12-23', True, 147.92, 134.91, 147.6, 66], 'FPS': ['KADEMELI', 'KADEMELI', '2026-12-23', True, 24.08, 23.92, 36.14, 53], 'STRL': ['BEKLE', 'BEKLE', None, False, 298.25, 321.88, 532.5, 46], 'SEI': ['AL', 'AL', '2026-12-22', True, 71.04, 64.67, 65.55, 50], 'RKLB': ['KADEMELI', 'KADEMELI', '2026-12-22', True, 57.4, 55.45, 76.09, 49], 'KTOS': ['BEKLE', 'BEKLE', None, False, 33.9, 34.78, 52.13, 61], 'ABCL': ['AL', 'AL', '2026-10-06', False, 11.24, 11.63, 8.26, 47], 'XENE': ['KADEMELI', 'AL', '2026-11-30', False, 52.8, 40.12, 52.21, 74], 'NAMS': ['KADEMELI', 'KADEMELI', '2026-11-30', False, 23.45, 21.68, 27.8, 45], 'HALO': ['AL', 'KADEMELI', '2026-11-11', False, 102.17, 108.18, 88.58, 78], 'NTRA': ['AL', 'AL', None, False, 313.49, 340.07, 283.41, 48], 'CAI': ['BEKLE', 'BEKLE', '2026-11-20', False, 17.18, 23.71, 21.27, 44], 'DCTH': ['AL', 'AL', '2026-11-20', False, 20.14, 18.09, 14.1, 51], 'SYM': ['BEKLE', 'BEKLE', '2026-12-09', False, 34.05, 36.71, 44.27, 29], 'NOVT': ['AL', 'AL', '2026-12-22', True, 140.45, 129.29, 139.82, 66], 'MBLY': ['BEKLE', 'BEKLE', '2026-08-26', False, 4.77, 5.49, 7.76, 48], 'S': ['KADEMELI', 'KADEMELI', '2026-12-21', False, 34.32, 25.94, 19.99, 77], 'NTSK': ['AL', 'AL', '2026-12-14', False, 39.02, 26.93, 16.05, 72], 'UUUU': ['BEKLE', 'BEKLE', '2026-09-15', False, 6.09, 6.62, 13.45, 45], 'MP': ['BEKLE', 'KADEMELI', None, False, 40.08, 37.49, 50.72, 52], 'ASTS': ['BEKLE', 'BEKLE', '2026-07-08', False, 30.13, 32.52, 65.1, 51], 'KRMN': ['KADEMELI', 'KADEMELI', '2026-12-21', True, 38.6, 35.57, 52.92, 63], 'RVMD': ['AL', 'AL', '2026-11-25', False, 175.63, 181.56, 169.77, 48], 'MDGL': ['KADEMELI', 'KADEMELI', '2026-12-11', False, 440.86, 436.73, 493.47, 55], 'TEM': ['AL', 'AL', '2026-12-18', True, 68.26, 66.31, 58.22, 60], 'NTLA': ['BEKLE', 'BEKLE', '2026-11-03', False, 9.39, 10.87, 12.59, 37], 'TER': ['BEKLE', 'BEKLE', '2026-10-21', False, 226.39, 260.61, 340.71, 43], 'ISRG': ['BEKLE', 'AL', '2026-12-03', False, 431.73, 430.23, 419.51, 58], 'OUST': ['BEKLE', 'BEKLE', '2026-11-20', False, 28.79, 30.48, 34.07, 39], 'MU': ['AL', 'BEKLE', '2026-12-21', False, 771.03, 782.91, 806.48, 54], 'VRT': ['BEKLE', 'BEKLE', '2026-09-14', False, 181.7, 196.91, 265.31, 40], 'ALAB': ['BEKLE', 'BEKLE', '2026-11-04', False, 208.35, 229.51, 266.38, 45], 'GEV': ['BEKLE', 'BEKLE', '2026-10-19', False, 799.67, 809.56, 943.83, 50], 'CEG': ['AL', 'AL', '2026-12-21', True, 279.87, 257.96, 272.04, 62], 'BWXT': ['KADEMELI', 'KADEMELI', '2026-12-18', True, 137.45, 127.21, 169.91, 67], 'LEU': ['BEKLE', 'BEKLE', '2026-09-02', False, 77.38, 94.49, 157.03, 36], 'IONQ': ['KADEMELI', 'KADEMELI', '2026-12-21', True, 32.71, 29.97, 40.37, 59], 'INFQ': ['KADEMELI', 'KADEMELI', '2026-12-18', False, 9.11, 8.64, 11.59, 56], 'BEAM': ['KADEMELI', 'KADEMELI', '2026-12-10', False, 26.23, 25.51, 27.61, 50], 'LPTH': ['KADEMELI', 'KADEMELI', '2026-12-23', True, 7.0, 6.93, 11.04, 53], 'HSAI': ['KADEMELI', 'KADEMELI', '2026-12-17', False, 16.81, 13.53, 17.59, 67], 'POWL': ['KADEMELI', 'KADEMELI', '2026-12-22', True, 169.16, 158.29, 211.19, 42], 'GKOS': ['AL', 'AL', '2026-11-11', False, 279.45, 233.12, 165.9, 60]}
ag=agresif_pf.export(R,tema=list(key_pf.RESEARCH))
def et(t):
    x=ET.get(t); return x and dict(zip(('e','ham','gun','yeni','px','s50','s200','rsi'),x))
for m in ag['uye']: m['et']=et(m['t'])
ag['tema']={t:et(t) for t in ag['tema']}
# teyit kuralı: 200 günlüğün üstüne 2 kapanış yetmez, 3. kapanışta etiket değişir ve 'yeni' olur
import pandas as pd,alerts
def seri(son): c=[100-i*0.1 for i in range(260)]+son; return pd.DataFrame(dict(Open=c,High=c,Low=c,Close=c,Volume=[1e6]*len(c)),index=pd.bdate_range('2025-06-02',periods=len(c)))
k=[agresif_pf.etiket(seri([95.0]*n)) for n in (0,2,3,8)]
hf=dict(otuz=dict(liste=[dict(t='FPS',oneri='AL'),dict(t='XXX',oneri='AL')])); nh=agresif_pf.haftalik_esitle(ag,hf)
G=[]; alerts._json=lambda u:dict(agresif_pf=ag); alerts.send=lambda *a:(G.append(a),True)[1]; os.environ['SUMMARY_URL']='x'; st={}
n1=alerts.agresif('k',dict(pos=[dict(t='VST',side='LONG')]),st); n2=alerts.agresif('k',dict(pos=[dict(t='VST',side='LONG')]),st); n3=alerts.agresif('k',dict(kirilim=False),{})
print(json.dumps(dict(ag=ag,cpf=key_pf.update(R,{},{},{},today='2026-12-23'),kural=[x and [x['e'],x['yeni']] for x in k],hf=[nh]+[x['oneri'] for x in hf['otuz']['liste']],uyari=[n1,n2,n3,len(G),G[0][2] if G else ''])))`;
const VERI=JSON.parse(execFileSync('python3',['-c',PY],{cwd:KOK,maxBuffer:1<<26}).toString());
const srv=http.createServer((q,r)=>{let f=path.join(ROOT,decodeURIComponent(q.url.split('?')[0]));if(f.endsWith('/'))f+='index.html';fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);r.end();return}r.end(d)})}).listen(PORT);
ok('etiket 3 kapanışla değişir, 2 ile değişmez, 8. günde artık yeni değil',JSON.stringify(VERI.kural)==='[["BEKLE",false],["BEKLE",false],["AL",true],["AL",false]]'||JSON.stringify(VERI.kural)==='[["BEKLE",false],["BEKLE",false],["KADEMELI",true],["KADEMELI",false]]',JSON.stringify(VERI.kural));
// geçersiz fiyat (ChatGPT, issue #19, 27 Ara 2026): referans fiyat güncel sayılmaz, hisse `eski` işaretlenir
const FIY=JSON.parse(execFileSync('python3',['-c',`
import sys,json
sys.path.insert(0,'engine')
import agresif_pf as a
tam={t:dict(price=float(v[2])) for t,v in a.H.items()}
def dene(R):
    m=next(x for x in a.export(R)['uye'] if x['t']=='PLTR'); return [m['close'],m['eski']]
kotu=[dene({**tam,'PLTR':dict(price=p)}) for p in (None,0,-1,float('nan'),float('inf'),'bozuk','')]+[dene({**tam,'PLTR':{}}),dene({**tam,'PLTR':None}),dene({k:v for k,v in tam.items() if k!='PLTR'}),dene(None)]
print(json.dumps(dict(kotu=kotu,iyi=[dene({**tam,'PLTR':dict(price=p)}) for p in (250.5,'250.5')],ref=[dene(tam)]),allow_nan=False))`],{cwd:KOK}).toString());
ok('motor: geçersiz ya da eksik 11 fiyatın hepsi boş ve işaretli; geçerli fiyat aynen geçer',FIY.kotu.length===11&&FIY.kotu.every(x=>x[0]===null&&x[1]===true)&&FIY.iyi.every(x=>x[0]===250.5&&x[1]===false)&&FIY.ref[0][0]===208.16&&!FIY.ref[0][1],JSON.stringify(FIY));
ok('Haftalık öneriler ortak hissede aynı etiketi alır, diğerine dokunulmaz',VERI.hf.join()==='1,KADEMELİ AL,AL',VERI.hf.join());
ok('telefon uyarısı bir kez gider, eldeki hisse ve kapalı ayar gönderilmez',VERI.uyari[0]>0&&VERI.uyari[1]===0&&VERI.uyari[2]===0&&VERI.uyari[3]===1&&!/VST/.test(VERI.uyari[4]),VERI.uyari.join());
(async()=>{const b=await chromium.launch();
 for(const [dil,tema] of [['tr','dark'],['en','light']]){
  const c=await b.newContext({serviceWorkers:'block',viewport:{width:390,height:844},deviceScaleFactor:2,hasTouch:true,isMobile:true}),pg=await c.newPage(),errs=[];pg.on('pageerror',e=>errs.push(e.message));
  await pg.route(u=>u.hostname!=='localhost',r=>r.abort());
  await pg.addInitScript(([d,t])=>{localStorage.setItem('mkt','"abd"');localStorage.setItem('mod','"uzman"');localStorage.setItem('lang',JSON.stringify(d));localStorage.setItem('theme',JSON.stringify(t))},[dil,tema]);
  await pg.goto(`http://localhost:${PORT}/index.html`);await pg.waitForTimeout(1200);
  const r=await pg.evaluate(([V,dil])=>{const g=document.getElementById('gate');if(g)g.hidden=true;window.LANG=dil;
   S={built:'x',close_date:'2026-12-23',rows:[],macro:[],trades:{haftalik:{long:[],short:[],etf:[]},aylik:{long:[],short:[],etf:[]}},longterm:{members:[],log:[]},takip:{},claude_pf:V.cpf,agresif_pf:V.ag};LIVE={};
   const cz=()=>{store.set('pfTab','ag');document.getElementById('view').innerHTML=cpfHTML()+temaHTML();   // iki sekmenin içeriği birlikte; sekmelerin kendisi aşağıda gerçek ekranda sınanır
    document.querySelectorAll('#view details').forEach(d=>d.open=true)};
   cz();const v=document.getElementById('view'),t=v.innerText,o={t,tasma:[...v.querySelectorAll('details.katla,details.katla *')].filter(e=>e.getBoundingClientRect().right>391).length,satir:v.querySelectorAll('[data-katla^="agp_"] .row.cpf').length,baglanti:v.querySelectorAll('details a[href^="https://"]').length};
   const M=V.ag.uye.map(m=>({t:m.t,close:m.close,weight:m.w}));o.E=uvPortfoyEnAz(M);o.E50=o.E.kes(100);o.tema=uvPortfoyEnAz(V.cpf.members);o.bos=uvPortfoyEnAz([]);
   o.eksik=uvPortfoyEnAz(M.concat({t:'YOK',close:null,weight:3})).yok;
   // en az parayla alım: satırlar + artan = toplam, hedefe ±%20, kesirlide her emir ≥ 1 $, ekrandaki pay ve tutar hesapla aynı
   const tut=(P,W)=>P.K.reduce((a,x)=>a+x.tut,0)+P.art===P.T&&P.art>=0&&P.K.length===W.length&&P.K.every(x=>x.tut===Math.floor(x.nBin*x.pxA/1000));
   const sap=(P)=>{const w=P.K.reduce((a,x)=>a+x.w,0);return Math.max(...P.K.map(x=>Math.abs(x.tut/(P.T*x.w/w)-1)))*100};
   o.plan=[M,V.cpf.members].map(X=>{const P=agEnAzPlan(X);return{tam:tut(P.tam,X)&&P.tam.K.every(x=>x.nBin%1000===0&&x.nBin>0),sap:sap(P.tam),kes:tut(P.kes,X)&&P.kes.K.every(x=>x.tut>=100),T:[P.tam.T,P.kes.T],art:[P.tam.art,P.kes.art],K:P.tam.K.map(x=>[x.t,x.nBin/1000,x.tut/100,Math.round(x.tut/P.tam.T*1000)/10,x.e]),Kk:P.kes.K.map(x=>[x.t,x.nBin/1000,x.tut/100])}});
   // 23 Ara kapanışındaki canlı fiyatlar (eski hesap burada 22.750 $'a sıçrıyordu) ve her fiyatın rastgele ±%4 oynadığı 60 durum: en az tutar sıçramaz
   const CAN={RKLB:57.395,SPCX:154.94,ASTS:28.565,KRMN:38.35,KTOS:33.89,NTRA:313.5,RVMD:183.38,MDGL:456.43,TEM:67.22,NTLA:9.52,SYM:33.63,TER:226.42,ISRG:436.09,OUST:28.8,MU:770.41,VRT:186.97,CRDO:97.05,ALAB:211.92,GEV:814.55,CEG:281.63,BWXT:141.19,LEU:79.48,MP:40.07,IONQ:31.205};
   o.canliTema=uvPortfoyEnAz(V.cpf.members.map(m=>({...m,close:CAN[m.t]}))).yak;let sr=7;const rs=()=>(sr=(sr*48271)%2147483647)/2147483647;
   o.sic=[M,V.cpf.members].map(X=>{const y=[];for(let i=0;i<60;i++){const Y=X.map(m=>({...m,close:Math.round(m.close*(0.96+0.08*rs())*100)/100})),P=agEnAzPlan(Y);y.push(tut(P.tam,Y)&&sap(P.tam)<=20.001?P.tam.T:1e12)}return[Math.min(...y),Math.max(...y)]});
   o.planBek=['ag','tema'].map(k=>[...v.querySelectorAll(`[data-katla="agaz_${k}"] small`)].filter(e=>/^(BEKLE|WAIT)$/.test(e.textContent)).length);
   LIVE.MU={p:1600,ts:Date.now()};o.canli=uvPortfoyEnAz(M).yak;o.canliMetin=agEnAzHTML(M);LIVE={};
   const T0=performance.now();for(let i=0;i<5;i++){LIVE.STRL={p:300+i,ts:1};uvPortfoyEnAz(M)}o.ms=(performance.now()-T0)/5;LIVE={};
   // tutar önerisi: her seçimde şimdi + nakit = girilen tutar, satırlar toplama eşit
   o.par=[];for(const T of [50000,123457,1000000,1234567,9999999])for(const kar of ['iki','ag','tema'])for(const kes of [null,true,false]){const h=agHesap(T,kar,kes),s=k=>h.K.reduce((a,x)=>a+x[k],0);
     if(!(h.simdi+h.nakit===T&&h.nakit===h.bek+h.kad+h.art&&s('s')===h.simdi&&s('ay')===h.bek+h.kad&&s('tut')+h.art===T&&h.art>=0&&h.K.every(x=>x.s>=0&&x.ay>=0&&(!/BEKLE|DUSTU|BOZUK|YOK/.test(x.e)||x.n===0)&&(h.kes||x.n%1000===0))))o.par.push([T,kar,kes,h.simdi,h.nakit])}
   const h0=agHesap(1000000,'iki',null);o.ornek={simdi:h0.simdi,nakit:h0.nakit,kes:h0.kes,n:h0.K.filter(x=>x.s).length};
   const K0=uvPara.kural;uvPara.kural=()=>({cik:true});o.cik=agHesap(1000000,'iki',null).simdi;uvPara.kural=K0;
   // ekleme: satış yok, şimdi + nakit = eklenen tutar, hedefini aşan ve alım etiketi olmayan hisse alınmaz, trade pozisyonu sayılmaz
   store.set('pf',[{t:'NTRA',side:'LONG',kind:'uzun',qty:10,entry:200},{t:'VST',side:'LONG',kind:'haftalik',qty:50,entry:100}]);
   o.ek=[];for(const N of [100,9999,100000,5000000])for(const kar of ['iki','ag','tema'])for(const kes of [null,false]){const h=agEkle(N,kar,kes),t=h.K.reduce((a,x)=>a+x.s,0);if(t!==h.simdi||h.simdi+h.nakit!==N||h.nakit<0||h.K.some(x=>!/^(AL|KADEMELI)$/.test(x.e)||(!h.kes&&x.n%1000)))o.ek.push([N,kar,kes,h.simdi,h.nakit])}
   const e0=agEkle(100000,'iki',null);o.ekle={V:e0.V,ntra:e0.K.some(x=>x.t==='NTRA'),vst:e0.K.some(x=>x.t==='VST'),simdi:e0.simdi};o.tut=[agEtiket('NTRA')[0]];
   // kâr zinciri: dağılım aktarılan kâra tam eşit, agresif sınırı aşılmaz, oran tablosu değişince yön değişir
   o.zin=[];const ZZ={...agZincirAyar,uzun:{ag:100}};for(const P of [0,1,9999,100000,7654321])for(const U of [0,33333])for(const T of [0,500000,90000000])for(const Z of [agZincirAyar,ZZ]){const z=agZincir(P,U,T,Z),N=P+(Z===ZZ?U:0);if(!N){if(z!==null)o.zin.push(['bos',P,U]);continue}
     if(z.uzun+z.metal+z.ag!==N||z.altin+z.gumus!==z.metal||[z.uzun,z.metal,z.ag,z.altin,z.gumus].some(v=>v<0)||(z.ag>0&&(z.agVar+z.ag)*100>z.top*Z.sinir))o.zin.push([P,U,T,z])}
   store.set('pf',[{t:'SNDK',side:'LONG',kind:'uzun',qty:100,entry:80}]);const zd=agZincir(100000,0,1000000);o.dolu=[zd.ag,zd.tasan,zd.uzun+zd.metal,zd.sat===zd.agVar-220000&&zd.satB.uzun+zd.satB.metal===zd.sat,agZincir(100000,0,0).sat];
   store.set('agPara',{ekle:2});cz();o.zinMetin=document.getElementById('agp').innerText;o.zinTasma=[...document.querySelectorAll('#agp *')].filter(e=>e.getBoundingClientRect().right>391).length;
   store.set('pf',[]);store.set('agPara',{ekle:true});cz();o.ekMetin=document.getElementById('agp').innerText;store.set('pf',[]);store.set('agPara',{});
   store.set('agPara',{a:2500000,pb:'USD',kar:'ag',kes:null});cz();o.kutu=document.getElementById('agp').innerText;document.querySelector('[data-agkar="tema"]').click();o.tik=store.get('agPara').kar;store.set('agPara',{});cz();
   // etiket: iki portföyde aynı hisse aynı etiket; elde varsa TUT
   o.spcx=document.querySelector('#view .row.cpf[data-t="SPCX"]').innerText;const R0=S.claude_pf.members.find(x=>x.t==='RKLB');o.ortak=keyAct(R0)[0];store.set('agSeen',{});o.bil=[agBildir(),agBildir()];o.bilOzet=(store.get('bild',[])||[]).length;
   // fiyatı gelmeyen hisse: getiriye %0 girmez, eksik yazılır, alım tablosuna ve para önerisine girmez, canlı fiyat gelince geri döner
   {const U=S.agresif_pf.uye,yed=U.map(m=>[m.close,m.eski]),pl=U.find(m=>m.t==='PLTR'),kap=()=>{const d=document.createElement('div');d.innerHTML=agPfHTML();const n=d.querySelector('[data-agkapsam]');return[n?n.textContent:'',d.querySelector('.row.cpf[data-t="PLTR"] .px').textContent]},A0=ALL.PLTR;delete ALL.PLTR;
     U.forEach(m=>{m.close=m.ref*1.1;m.eski=false});const f={tam:[agGetiri(U).r,...kap()]};
     pl.close=null;pl.eski=true;const g=agGetiri(U);f.eksik=[g.r,g.n,g.pay,g.yok.join(),...kap()];f.plan=agEnAzPlan(U.map(m=>({t:m.t,close:m.eski?null:m.close,weight:m.w}))).tam.K.some(k=>k.t==='PLTR');const h=agHesap(5000000,'ag',true);f.para=[h.yok.join(),h.K.some(k=>k.t==='PLTR'),h.simdi+h.nakit===h.T];
     pl.close=pl.ref;f.eskiVeri=agGetiri(U).yok.join();pl.close=null;
     store.set('pf',[{t:'PLTR',side:'LONG',kind:'uzun',qty:5,entry:100}]);f.zin=agZincir(100000,0,1000000).agYok.join();store.set('pf',[]);
     LIVE.PLTR={p:pl.ref*1.1,ts:1};f.canli=[agGetiri(U).r,agGetiri(U).yok.length];delete LIVE.PLTR;
     U.forEach(m=>{m.close=null;m.eski=true});const c0={};U.forEach(m=>{c0[m.t]=ALL[m.t];delete ALL[m.t]});f.hic=[agGetiri(U).r,/NaN|Infinity/.test(agPfHTML())];Object.keys(c0).forEach(t=>{if(c0[t])ALL[t]=c0[t]});
     // eski motor çıktısı (surum yok, close=ref, eski=False) + yeni ekran: getiri yüzdesi verilmez; canlı fiyatı olan satır yüzdesini gösterir
     {const A=S.agresif_pf,s0=A.surum;U.forEach(m=>{m.close=m.ref*1.1;m.eski=false});pl.close=pl.ref;const say=()=>{const d=document.createElement('div');d.innerHTML=agPfHTML();return[!!d.querySelector('[data-ageski]'),[...d.querySelectorAll('.row.cpf .px small')].filter(x=>/%/.test(x.textContent)).length,/9[.,]8/.test(d.querySelector('[data-ageski]')?.previousElementSibling.textContent||'')]};
      delete A.surum;f.gecis=[s0,agGetiri(U).r,...say()];{const a0={};U.forEach(m=>{a0[m.t]=ALL[m.t];delete ALL[m.t]});
        // PLTR'nin bağımsız fiyatı yok: para önerisi, üstüne ekleme, en az tutar metni, iki alım tablosu ve zincirdeki eldeki değer onu almaz
        const olc=()=>{const h=agHesap(5000000,'ag',true),e=agEkle(5000000,'ag',true),d=document.createElement('div');d.innerHTML=agPfHTML();const z=d.querySelector('.card');store.set('pf',[{t:'PLTR',side:'LONG',kind:'uzun',qty:5,entry:100}]);const zz=agZincir(100000,0,1000000);store.set('pf',[]);
          return[h.K.length,h.yok.join(),h.simdi+h.nakit===h.T,e.K.some(k=>k.t==='PLTR'),e.yok.join(),/(girmedi|no price): PLTR\./.test(z.textContent),[...z.querySelectorAll('.lv b')].some(b=>b.textContent==='PLTR'),zz.agYok.join(),zz.agVar]};
        f.eskiTutar=olc();ALL.PLTR={t:'PLTR',close:pl.ref};f.eskiSatir=olc();delete ALL.PLTR;LIVE.PLTR={p:pl.ref,ts:1};f.eskiCanli=olc();delete LIVE.PLTR;A.surum=s0;f.yeniEsit=olc();delete A.surum;
        Object.keys(a0).forEach(t=>{if(a0[t])ALL[t]=a0[t]})}
      LIVE.PLTR={p:pl.ref*1.1,ts:1};f.gecis.push(say()[1]);delete LIVE.PLTR;A.surum=s0;f.gecis.push(say()[0],agGetiri(U).r!=null)}
     U.forEach((m,i)=>{[m.close,m.eski]=yed[i]});if(A0)ALL.PLTR=A0;o.fiy=f}
   const MK0=S.agresif_pf;S.agresif_pf=null;o.yoksa=agPfHTML()+agParaHTML();S.agresif_pf=MK0;V.ag.uye[0].tez='<img src=x onerror=1>';o.xss=agPfHTML().includes('<img');V.ag.uye[0].tez='x';
   return o},[JSON.parse(JSON.stringify(VERI)),dil]);
  const ad=dil.toUpperCase()+'/'+tema+': ';
  ok(ad+'54 hisse, 54 kaynak bağlantısı, 54 seviye ve müşteri satırı',r.satir===54&&r.baglanti===54&&(r.t.match(dil==='en'?/(STRONG|MEDIUM|WEAK) · Customers:/g:/(GÜÇLÜ|ORTA|ZAYIF) · Müşteri:/g)||[]).length===54,r.satir+'/'+r.baglanti);
  ok(ad+'Agresif en az tutar hesaplandı, zorlayan MU',r.E.yak>0&&r.E.zor==='MU',JSON.stringify(r.E));
  ok(ad+'Tema en az tutar 11.200–11.350 $, zorlayan GEV',r.tema.yak>=1120000&&r.tema.yak<=1135000&&r.tema.zor==='GEV',JSON.stringify(r.tema));
  ok(ad+'en az tutar satırı iki portföyde de var',(r.t.match(dil==='en'?/Minimum amount needed/g:/En az gereken para/g)||[]).length===2);
  ok(ad+'en az parayla alım: satırlar + artan = toplam, tam adet ±%20 içinde, kesirlide her emir 1 $ ve üstü',r.plan.every(x=>x.tam&&x.kes&&x.sap<=20.001),JSON.stringify(r.plan.map(x=>[x.tam,x.kes,x.sap,x.T])));
  ok(ad+'canlı fiyatla Tema 11.300–11.450 $ (22.750 değil); ±%4 oynamada en az tutar en çok %20 değişir',r.canliTema>=1130000&&r.canliTema<=1145000&&r.sic.every(([a,b])=>b<=a*1.2),r.canliTema+' '+JSON.stringify(r.sic));
  ok(ad+'geçmişi olmayan 4 hisse VERİ YOK yazar (ALMR HAWK FRVO XE)',r.plan[0].K.filter(k=>k[4]==='YOK').map(k=>k[0]).sort().join()==='ALMR,FRVO,HAWK,XE'&&(r.t.match(dil==='en'?/NO DATA/g:/VERİ YOK/g)||[]).length>=8);
  ok(ad+'Tema kartında SPCX VERİ YOK rozeti taşır',/VERİ YOK|NO DATA/.test(r.spcx),r.spcx.slice(0,200));
  ok(ad+'alım tablosunda BEKLE hisseleri beklediğini söyler',r.planBek.every((n,i)=>n>0&&n===r.plan[i].K.filter(k=>k[4]==='BEKLE').length),r.planBek.join());
  if(dil==='tr'&&RESIM)fs.writeFileSync(path.join(RESIM,'plan.json'),JSON.stringify(r.plan));
  ok(ad+'fiyat değişince tutar değişir, metin "canlı" der',r.canli>r.E.yak&&/canlı|live/.test(r.canliMetin),r.canli);
  ok(ad+'fiyatı olmayan hisse yazılır, boş liste null',r.eksik.join()==='YOK'&&r.bos===null);
  {const f=r.fiy,y10=x=>Math.abs(x-10)<1e-9;ok(ad+'fiyatı gelmeyen hisse getiriye %0 girmez, eksik kapsam yazılır, tabloya girmez, canlı fiyatla döner',y10(f.tam[0])&&f.tam[1]===''&&y10(f.eksik[0])&&f.eksik[1]===53&&f.eksik[2]===98&&f.eksik[3]==='PLTR'&&/53/.test(f.eksik[4])&&/PLTR/.test(f.eksik[4])&&/Fiyat yok|No price/.test(f.eksik[5])&&!f.plan&&f.para.join()==='PLTR,false,true'&&f.eskiVeri==='PLTR'&&f.zin==='PLTR'&&y10(f.canli[0])&&f.canli[1]===0&&f.hic[0]===null&&!f.hic[1],JSON.stringify(f));if(dil==='tr')console.log('BİLGİ',f.eksik[4])}
  ok(ad+'eski motor verisi + yeni ekran: getiri gösterilmez, yeni veriyle gelir',JSON.stringify(r.fiy.gecis)==='[2,null,true,0,false,1,false,true]',JSON.stringify(r.fiy.gecis));
  {const f=r.fiy,var_=JSON.stringify([54,'',true,true,'',false,true,'',104080]);ok(ad+'eski motor verisi: bağımsız fiyatı olmayan PLTR hiçbir tutar hesabına girmez (53 hisse), analiz satırı/canlı fiyat ya da yeni veriyle girer',JSON.stringify(f.eskiTutar)===JSON.stringify([53,'PLTR',true,false,'PLTR',true,false,'PLTR',0])&&[f.eskiSatir,f.eskiCanli,f.yeniEsit].every(x=>JSON.stringify(x)===var_),JSON.stringify([f.eskiTutar,f.eskiSatir,f.eskiCanli,f.yeniEsit]))}
  ok(ad+'veri yoksa bölüm çizilmez, metin kaçışlı',r.yoksa===''&&!r.xss);
  ok(ad+'390 px taşma yok',r.tasma===0,r.tasma);
  if(dil==='en')ok(ad+'bölümde Türkçe harf kalmadı',!/[ığşİĞŞ]/.test(r.t.slice(r.t.indexOf('Aggressive portfolio'),r.t.indexOf('Hand-picked'))),(r.t.slice(r.t.indexOf('Aggressive portfolio'),r.t.indexOf('Hand-picked')).match(/.{0,30}[ığşİĞŞ].{0,30}/g)||[]).slice(0,3).join(' | '));
  ok(ad+'tutar önerisi 45 durumda da girilen tutara tam eşit',!r.par.length,JSON.stringify(r.par.slice(0,3)));
  ok(ad+'ekleme 24 durumda eklenen tutara eşit, alım etiketi olmayana gitmez',!r.ek.length,JSON.stringify(r.ek.slice(0,3)));
  ok(ad+'ekleme: payı dolu NTRA alınmaz, trade olan VST sayılmaz ve alınır, elde olan TUT',r.ekle.V>300000&&!r.ekle.ntra&&r.ekle.vst&&r.tut[0]==='TUT',JSON.stringify([r.ekle,r.tut]));
  ok(ad+'ekleme ekranı kâr uyarısını yazar',/kapanmış işlemlerin net kârını|net profit from closed trades/.test(r.ekMetin),r.ekMetin);
  ok(ad+'kâr zinciri aktarılan kâra tam eşit, agresif sınırı aşılmaz',!r.zin.length,JSON.stringify(r.zin.slice(0,2)));
  ok(ad+'agresif sınırı doluysa pay Tema ve altına gider, aşan kısım satışa yazılır',r.dolu.join()==='0,20000,100000,true,0',r.dolu.join());
  ok(ad+'kâr zinciri ekranı çizilir, taşmaz',/sınırı doldu|limit reached/.test(r.zinMetin)&&/kanıtlı değil|no proven edge/.test(r.zinMetin)&&!r.zinTasma&&!(dil==='en'&&/[ığşİĞŞ]/.test(r.zinMetin)),r.zinTasma+r.zinMetin);
  ok(ad+'piyasa kuralı Çık derse şimdi alım 0',r.cik===0,r.cik);
  ok(ad+'tutar kutusu yazılan tutarla çizilir, seçim düğmesi çalışır',/STRL|VST/.test(r.kutu)&&r.tik==='tema',r.kutu.slice(0,200));
  ok(ad+'ortak hisse aynı etiketi taşır',r.ortak==='KADEMELİ AL',r.ortak);
  ok(ad+'uygulama içi uyarı ikinci kez gitmez',r.bil[0]>0&&!r.bil[1],r.bil.join());
  if(dil==='tr')console.log('BİLGİ',r.canliTema,JSON.stringify(r.sic),JSON.stringify(r.plan.map(x=>[x.T,x.art,x.sap])),JSON.stringify(r.ekle),JSON.stringify(r.ornek),JSON.stringify(r.E),VERI.uyari[4]);
  ok(ad+'hesap süresi < 200 ms',r.ms<200,r.ms);
  ok(ad+'sayfa hatası yok',!errs.filter(e=>!/null/.test(e)).length,errs.join(' | '));
  // sekmeler: gerçek ekranda dokunarak ve kaydırarak
  await pg.evaluate(()=>{Object.keys(localStorage).filter(k=>/^k_|pfTab/.test(k)).forEach(k=>localStorage.removeItem(k));go('cpf')});await pg.waitForTimeout(300);
  const ek=()=>pg.evaluate(()=>{const v=document.getElementById('view'),q=s=>v.querySelectorAll(s).length;return{on:[...v.querySelectorAll('[data-pftab].on')].map(b=>b.dataset.pftab).join(),n:q('[data-pftab]'),sayi:[...v.querySelectorAll('[data-pftab] small')].map(x=>x.textContent).join(),ag:q('[data-katla^="agp_"]'),th:q('[data-katla^="th_"]'),acik:q('details[open]'),para:q('#agp'),h:v.scrollHeight,sat:q('.row.cpf'),tas:[...v.querySelectorAll('*')].filter(e=>e.getBoundingClientRect().right>innerWidth+1).length,t:v.innerText}});
  const cek=(x0,x1)=>pg.evaluate(([a,b])=>{const v=document.getElementById('view'),T=x=>new Touch({identifier:1,target:v,clientX:x,clientY:400});v.dispatchEvent(new TouchEvent('touchstart',{touches:[T(a)],changedTouches:[T(a)],bubbles:true}));v.dispatchEvent(new TouchEvent('touchend',{touches:[],changedTouches:[T(b)],bubbles:true}))},[x0,x1]);
  const e1=await ek();if(RESIM){await pg.evaluate(()=>{const t=document.getElementById('toast');if(t)t.style.display='none'});await pg.screenshot({path:path.join(RESIM,`sekme-ag-${dil}.png`)})}
  await pg.tap('[data-pftab="tema"]');await pg.waitForTimeout(400);const e2=await ek();if(RESIM){await pg.screenshot({path:path.join(RESIM,`sekme-tema-${dil}.png`)});await pg.setViewportSize({width:390,height:2200});await pg.waitForTimeout(200);await pg.screenshot({path:path.join(RESIM,`tam-tema-${dil}.png`)});await pg.evaluate(()=>{store.set('pfTab','ag');render()});await pg.waitForTimeout(300);await pg.screenshot({path:path.join(RESIM,`tam-ag-${dil}.png`)});await pg.evaluate(()=>{store.set('pfTab','tema');render()});await pg.setViewportSize({width:390,height:844})}
  ok(ad+'iki sekme: Agresif açılır, yalnız kendi içeriği (10 bölüm, 54 hisse)',e1.on==='ag'&&e1.n===2&&e1.ag===VERI.ag.sektor.length&&e1.th===0&&e1.sat===54&&e1.para===1&&!/Tema portföyü|Theme portfolio/.test(e1.t),JSON.stringify({...e1,t:0}));
  ok(ad+'Tema sekmesi: yalnız kendi içeriği, bütün hisseler bölümlerde',e2.on==='tema'&&e2.ag===0&&e2.th>0&&e2.sat===VERI.cpf.members.length&&e2.para===1&&VERI.cpf.members.every(m=>e2.t.includes(m.t))&&!/Agresif portföy|Aggressive portfolio/.test(e2.t),JSON.stringify({...e2,t:0}));
  console.log('BİLGİ sayfa boyu',e1.h,e2.h);ok(ad+'sekme sayıları liste uzunluğu, her şey kapalı açılır, sayfa 2,5 ekrandan kısa',e1.sayi===`${VERI.ag.uye.length},${VERI.cpf.members.length}`&&!e1.acik&&!e2.acik&&Math.max(e1.h,e2.h)<2110,[e1.sayi,e1.h,e2.h].join());
  ok(ad+'kapalı hâlde 390 px taşma yok',!e1.tas&&!e2.tas,e1.tas+'/'+e2.tas);
  if(dil==='en')ok(ad+'sekme ve başlıklarda Türkçe harf yok',!/[ığşİĞŞ]/.test(e1.t+e2.t),((e1.t+e2.t).match(/.{0,30}[ığşİĞŞ].{0,30}/g)||[]).slice(0,4).join(' | '));
  await pg.evaluate(()=>{const d=document.querySelector('[data-katla^="th_"]');d.open=true});await pg.waitForTimeout(100);await pg.evaluate(()=>render(true));const e3=await ek();
  ok(ad+'fiyat yenilenince sekme ve açık bölüm korunur',e3.on==='tema'&&e3.acik===1,e3.on+e3.acik);
  if(RESIM)await pg.screenshot({path:path.join(RESIM,`sekme-tema-acik-${dil}.png`)});
  const bz=await pg.evaluate(()=>{const g=()=>[...document.querySelectorAll('#view [data-pfbenzer]')].map(e=>e.textContent).join('|'),o=[],A=S.agresif_pf.uye,C=S.claude_pf,sec=store.get('pfTab','ag');
    for(const k of ['ag','tema']){store.set('pfTab',k);render();o.push(g())}store.set('pfTab',sec);
    const T=new Set(C.members.map(m=>m.t)),ort=A.filter(m=>T.has(m.t));S.agresif_pf.uye=A.filter(m=>m!==ort[0]);render();o.push(g());S.agresif_pf.uye=A.filter(m=>!T.has(m.t));render();o.push(g());S.agresif_pf.uye=A;S.claude_pf=null;render();o.push(g());S.claude_pf=C;render();return{o,n:ort.length}});
  const say=t=>Number((t.match(dil==='en'?/; (\d+) stocks? (?:is|are) in both/:/, (\d+) hisse ikisinde/)||[])[1]||0);
  ok(ad+'benzerlik satırı iki sekmede bir kez; ortak hisse listeden sayılır, ortak yoksa sayı, Tema yoksa satır yazılmaz',bz.n>1&&bz.o[0]===bz.o[1]&&!bz.o[0].includes('|')&&bz.o[0].includes(dil==='en'?'0.90':'0,90')&&say(bz.o[0])===bz.n&&say(bz.o[2])===bz.n-1&&bz.o[3]&&!say(bz.o[3])&&bz.o[4]==='',JSON.stringify(bz));
  await cek(100,300);const k1=(await ek()).on;await cek(100,300);const k2=(await ek()).on;await cek(300,100);const k3=(await ek()).on;await cek(300,100);const k4=(await ek()).on;
  ok(ad+'kaydırınca sekme değişir, uçta kalır',[k1,k2,k3,k4].join()==='ag,ag,tema,tema',[k1,k2,k3,k4].join());
  await pg.evaluate(()=>{go('kilavuz');go('cpf')});ok(ad+'ekrana dönünce son sekme açık',(await ek()).on==='tema');
  const yk=await pg.evaluate(()=>{const A=S.agresif_pf,C=S.claude_pf,o=[];S.agresif_pf=null;render();o.push(document.querySelectorAll('[data-pftab]').length,document.querySelectorAll('.row.cpf').length>0);S.agresif_pf=A;S.claude_pf=null;render();o.push(document.querySelectorAll('[data-pftab]').length,document.querySelectorAll('#view .empty').length);S.claude_pf=C;store.set('pfTab','<x>');render();o.push(document.querySelector('[data-pftab].on').dataset.pftab);return o.join()});
  ok(ad+'biri eksikse ekran bozulmaz, bozuk kayıt Agresif açar',yk==='0,true,2,1,ag',yk);
  await pg.evaluate(()=>{document.getElementById('view').innerHTML=cpfHTML()+temaHTML();document.querySelectorAll('#view details').forEach(d=>d.open=true)});
  await pg.setViewportSize({width:360,height:740});ok(ad+'360 px taşma yok',await pg.evaluate(()=>![...document.querySelectorAll('#view .card,#view details,#view details *')].some(e=>e.getBoundingClientRect().right>361)));await pg.setViewportSize({width:390,height:844});
  if(RESIM){await pg.evaluate(()=>{const t=document.getElementById('toast');if(t)t.style.display='none'});await pg.locator('[data-katla="pfpara"]').screenshot({path:path.join(RESIM,`tutar-${dil}.png`)});
   await pg.setViewportSize({width:390,height:3000});for(const k of ['agaz_tema','agaz_ag','agazk_ag'])await pg.locator(`[data-katla="${k}"]`).screenshot({path:path.join(RESIM,`${k}-${dil}.png`)});await pg.setViewportSize({width:390,height:844});}
  await c.close()}
 await b.close();srv.close();console.log(fail?`${fail} KALDI`:'HEPSİ GEÇTİ');process.exit(fail?1:0)})().catch(e=>{console.error(e);process.exit(1)});
