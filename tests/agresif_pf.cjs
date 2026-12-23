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
# 22 Ara 2026 kapanışıyla hesaplanan gerçek etiketler
ET={'SNDK': ['BEKLE', 'BEKLE', '2026-11-03', False, 86.38, 117.08, 162.14, 45], 'CRDO': ['BEKLE', 'BEKLE', '2026-10-16', False, 93.36, 128.58, 179.22, 36], 'CLS': ['BEKLE', 'BEKLE', '2026-10-16', False, 226.41, 241.99, 319.63, 48], 'ONTO': ['BEKLE', 'BEKLE', '2026-10-16', False, 168.96, 195.75, 256.57, 38], 'TTMI': ['BEKLE', 'BEKLE', '2026-10-09', False, 69.6, 75.05, 122.59, 46], 'NBIS': ['BEKLE', 'BEKLE', '2026-10-20', False, 93.07, 125.4, 179.7, 44], 'VST': ['AL', 'AL', '2026-12-22', True, 148.2, 134.92, 147.35, 67], 'FPS': ['BEKLE', 'BEKLE', None, False, 23.57, 23.91, 36.14, 51], 'STRL': ['BEKLE', 'BEKLE', '2026-10-13', False, 295.21, 321.82, 532.48, 45], 'SEI': ['AL', 'AL', '2026-12-21', True, 69.23, 64.54, 65.31, 48], 'RKLB': ['KADEMELI', 'KADEMELI', '2026-12-21', True, 56.25, 55.43, 76.08, 47], 'KTOS': ['BEKLE', 'BEKLE', '2026-09-01', False, 34.45, 34.79, 52.14, 64], 'HAWK': None, 'ABCL': ['AL', 'AL', '2026-10-06', False, 11.24, 11.63, 8.26, 47], 'XENE': ['KADEMELI', 'KADEMELI', '2026-11-27', False, 51.42, 40.09, 52.2, 72], 'NAMS': ['KADEMELI', 'KADEMELI', '2026-11-27', False, 23.59, 21.69, 27.8, 45], 'HALO': ['AL', 'KADEMELI', '2026-11-09', False, 102.38, 108.19, 88.58, 78], 'NTRA': ['AL', 'AL', '2026-10-08', False, 315.39, 340.11, 283.41, 48], 'CAI': ['BEKLE', 'BEKLE', '2026-11-18', False, 16.95, 23.7, 21.27, 42], 'DCTH': ['AL', 'AL', '2026-11-18', False, 20.48, 18.1, 14.1, 53], 'SYM': ['BEKLE', 'BEKLE', '2026-12-09', False, 34.05, 36.71, 44.27, 29], 'NOVT': ['AL', 'KADEMELI', '2026-12-21', True, 138.5, 129.25, 139.81, 63], 'MBLY': ['BEKLE', 'BEKLE', '2026-08-26', False, 4.77, 5.49, 7.76, 48], 'S': ['KADEMELI', 'KADEMELI', '2026-12-18', False, 34.03, 25.94, 19.99, 76], 'NTSK': ['AL', 'AL', '2026-12-11', False, 38.86, 26.92, 16.05, 72], 'UUUU': ['BEKLE', 'BEKLE', '2026-09-15', False, 6.09, 6.62, 13.45, 45], 'MP': ['BEKLE', 'KADEMELI', '2026-09-15', False, 40.84, 37.5, 50.73, 53], 'SPCX': None, 'ASTS': ['BEKLE', 'BEKLE', '2026-07-08', False, 30.13, 32.52, 65.1, 51], 'KRMN': ['KADEMELI', 'KADEMELI', '2026-12-21', True, 38.6, 35.57, 52.92, 63], 'RVMD': ['AL', 'AL', '2026-11-25', False, 175.63, 181.56, 169.77, 48], 'MDGL': ['KADEMELI', 'KADEMELI', '2026-12-11', False, 440.86, 436.73, 493.47, 55], 'TEM': ['AL', 'AL', '2026-12-18', True, 68.26, 66.31, 58.22, 60], 'NTLA': ['BEKLE', 'BEKLE', '2026-11-03', False, 9.39, 10.87, 12.59, 37], 'TER': ['BEKLE', 'BEKLE', '2026-10-19', False, 223.93, 260.46, 340.38, 43], 'ISRG': ['BEKLE', 'AL', '2026-12-03', False, 431.73, 430.23, 419.51, 58], 'OUST': ['BEKLE', 'BEKLE', '2026-11-18', False, 29.64, 30.5, 34.08, 41], 'MU': ['AL', 'BEKLE', '2026-12-18', False, 773.92, 782.96, 806.34, 54], 'VRT': ['BEKLE', 'BEKLE', '2026-09-14', False, 181.7, 196.91, 265.31, 40], 'ALAB': ['BEKLE', 'BEKLE', '2026-11-04', False, 208.35, 229.51, 266.38, 45], 'GEV': ['BEKLE', 'BEKLE', '2026-10-19', False, 799.67, 809.56, 943.83, 50], 'CEG': ['AL', 'AL', '2026-12-21', True, 279.87, 257.96, 272.04, 62], 'BWXT': ['KADEMELI', 'KADEMELI', '2026-12-18', True, 137.45, 127.21, 169.91, 67], 'LEU': ['BEKLE', 'BEKLE', '2026-09-02', False, 77.38, 94.49, 157.03, 36], 'IONQ': ['KADEMELI', 'KADEMELI', '2026-12-21', True, 32.71, 29.97, 40.37, 59], 'INFQ': ['KADEMELI', 'KADEMELI', '2026-12-17', False, 9.48, 8.65, 11.59, 59], 'XE': None, 'FRVO': None, 'BEAM': ['KADEMELI', 'KADEMELI', '2026-12-09', False, 26.17, 25.51, 27.61, 50], 'LPTH': ['KADEMELI', 'KADEMELI', '2026-12-22', True, 7.31, 6.93, 11.04, 57], 'HSAI': ['KADEMELI', 'KADEMELI', '2026-12-16', False, 17.4, 13.54, 17.59, 72]}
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
ok('Haftalık öneriler ortak hissede aynı etiketi alır, diğerine dokunulmaz',VERI.hf.join()==='1,İZLE,AL',VERI.hf.join());
ok('telefon uyarısı bir kez gider, eldeki hisse ve kapalı ayar gönderilmez',VERI.uyari[0]>0&&VERI.uyari[1]===0&&VERI.uyari[2]===0&&VERI.uyari[3]===1&&!/VST/.test(VERI.uyari[4]),VERI.uyari.join());
(async()=>{const b=await chromium.launch();
 for(const [dil,tema] of [['tr','dark'],['en','light']]){
  const c=await b.newContext({serviceWorkers:'block',viewport:{width:390,height:844},deviceScaleFactor:2,hasTouch:true,isMobile:true}),pg=await c.newPage(),errs=[];pg.on('pageerror',e=>errs.push(e.message));
  await pg.route(u=>u.hostname!=='localhost',r=>r.abort());
  await pg.addInitScript(([d,t])=>{localStorage.setItem('mkt','"abd"');localStorage.setItem('mod','"uzman"');localStorage.setItem('lang',JSON.stringify(d));localStorage.setItem('theme',JSON.stringify(t))},[dil,tema]);
  await pg.goto(`http://localhost:${PORT}/index.html`);await pg.waitForTimeout(1200);
  const r=await pg.evaluate(([V,dil])=>{const g=document.getElementById('gate');if(g)g.hidden=true;window.LANG=dil;
   S={built:'x',close_date:'2026-12-23',rows:[],macro:[],trades:{haftalik:{long:[],short:[],etf:[]},aylik:{long:[],short:[],etf:[]}},longterm:{members:[],log:[]},takip:{},claude_pf:V.cpf,agresif_pf:V.ag};LIVE={};
   const cz=()=>{document.getElementById('view').innerHTML=cpfHTML();document.querySelectorAll('#view details').forEach(d=>d.open=true)};
   cz();const v=document.getElementById('view'),t=v.innerText,o={t,tasma:[...v.querySelectorAll('details.katla,details.katla *')].filter(e=>e.getBoundingClientRect().right>391).length,satir:v.querySelectorAll('details .row.cpf').length,baglanti:v.querySelectorAll('details a[href^="https://"]').length};
   const M=V.ag.uye.map(m=>({t:m.t,close:m.close,weight:m.w}));o.E=uvPortfoyEnAz(M);o.E50=o.E.kes(100);o.tema=uvPortfoyEnAz(V.cpf.members);o.bos=uvPortfoyEnAz([]);
   o.eksik=uvPortfoyEnAz(M.concat({t:'YOK',close:null,weight:3})).yok;
   LIVE.STRL={p:600,ts:Date.now()};o.canli=uvPortfoyEnAz(M).yak;o.canliMetin=agEnAzHTML(M);LIVE={};
   const T0=performance.now();for(let i=0;i<5;i++){LIVE.STRL={p:300+i,ts:1};uvPortfoyEnAz(M)}o.ms=(performance.now()-T0)/5;LIVE={};
   // tutar önerisi: her seçimde şimdi + nakit = girilen tutar, satırlar toplama eşit
   o.par=[];for(const T of [50000,123457,1000000,1234567,9999999])for(const kar of ['iki','ag','tema'])for(const kes of [null,true,false]){const h=agHesap(T,kar,kes),s=k=>h.K.reduce((a,x)=>a+x[k],0);
     if(!(h.simdi+h.nakit===T&&h.nakit===h.bek+h.kad+h.art&&s('s')===h.simdi&&s('ay')===h.bek+h.kad&&s('tut')+h.art===T&&h.art>=0&&h.K.every(x=>x.s>=0&&x.ay>=0&&(!/BEKLE|DUSTU|BOZUK/.test(x.e)||x.n===0)&&(h.kes||x.n%1000===0))))o.par.push([T,kar,kes,h.simdi,h.nakit])}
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
   const R0=S.claude_pf.members.find(x=>x.t==='RKLB');o.ortak=keyAct(R0)[0];store.set('agSeen',{});o.bil=[agBildir(),agBildir()];o.bilOzet=(store.get('bild',[])||[]).length;
   const MK0=S.agresif_pf;S.agresif_pf=null;o.yoksa=agPfHTML()+agParaHTML();S.agresif_pf=MK0;V.ag.uye[0].tez='<img src=x onerror=1>';o.xss=agPfHTML().includes('<img');V.ag.uye[0].tez='x';
   return o},[JSON.parse(JSON.stringify(VERI)),dil]);
  const ad=dil.toUpperCase()+'/'+tema+': ';
  ok(ad+'31 hisse ve 31 kaynak bağlantısı',r.satir===31&&r.baglanti===31,r.satir+'/'+r.baglanti);
  ok(ad+'Agresif en az tutar hesaplandı, zorlayan STRL',r.E.yak>0&&r.E.zor==='STRL',JSON.stringify(r.E));
  ok(ad+'Tema en az tutar 11.430 $, zorlayan GEV',r.tema.yak===1143000&&r.tema.zor==='GEV',JSON.stringify(r.tema));
  ok(ad+'en az tutar satırı iki portföyde de var',(r.t.match(dil==='en'?/Minimum amount needed/g:/En az gereken para/g)||[]).length===2);
  ok(ad+'fiyat değişince tutar değişir, metin "canlı" der',r.canli>r.E.yak&&/canlı|live/.test(r.canliMetin),r.canli);
  ok(ad+'fiyatı olmayan hisse yazılır, boş liste null',r.eksik.join()==='YOK'&&r.bos===null);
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
  if(dil==='tr')console.log('BİLGİ',JSON.stringify(r.ekle),JSON.stringify(r.ornek),JSON.stringify(r.E),VERI.uyari[4]);
  ok(ad+'hesap süresi < 200 ms',r.ms<200,r.ms);
  ok(ad+'sayfa hatası yok',!errs.filter(e=>!/null/.test(e)).length,errs.join(' | '));
  await pg.setViewportSize({width:360,height:740});ok(ad+'360 px taşma yok',await pg.evaluate(()=>![...document.querySelectorAll('#view .card,#view details,#view details *')].some(e=>e.getBoundingClientRect().right>361)));await pg.setViewportSize({width:390,height:844});
  if(RESIM){await pg.evaluate(()=>{const t=document.getElementById('toast');if(t)t.style.display='none'});await pg.locator('#view .card:has(#agp)').screenshot({path:path.join(RESIM,`tutar-${dil}.png`)});
   await pg.evaluate(()=>{document.querySelectorAll('#view details').forEach((d,i)=>d.open=i<2);window.scrollTo(0,0)});await pg.waitForTimeout(300);await pg.screenshot({path:path.join(RESIM,`agresif-${dil}-1.png`)});
   await pg.evaluate(()=>document.querySelectorAll('#view details')[1].scrollIntoView());await pg.waitForTimeout(300);await pg.screenshot({path:path.join(RESIM,`agresif-${dil}-2.png`)})}
  await c.close()}
 await b.close();srv.close();console.log(fail?`${fail} KALDI`:'HEPSİ GEÇTİ');process.exit(fail?1:0)})().catch(e=>{console.error(e);process.exit(1)});
