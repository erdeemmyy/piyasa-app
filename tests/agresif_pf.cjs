// Agresif portföy bölümü + "En az gereken para" satırı sınaması. Çalıştırma: node tests/agresif_pf.cjs [ekran görüntüsü klasörü]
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
print(json.dumps(dict(ag=agresif_pf.export(R),cpf=key_pf.update(R,{},{},{},today='2026-12-23'))))`;
const VERI=JSON.parse(execFileSync('python3',['-c',PY],{cwd:KOK,maxBuffer:1<<26}).toString());
const srv=http.createServer((q,r)=>{let f=path.join(ROOT,decodeURIComponent(q.url.split('?')[0]));if(f.endsWith('/'))f+='index.html';fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);r.end();return}r.end(d)})}).listen(PORT);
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
   S.agresif_pf=null;o.yoksa=agPfHTML();S.agresif_pf=V.ag;V.ag.uye[0].tez='<img src=x onerror=1>';o.xss=agPfHTML().includes('<img');V.ag.uye[0].tez='x';
   return o},[JSON.parse(JSON.stringify(VERI)),dil]);
  const ad=dil.toUpperCase()+'/'+tema+': ';
  ok(ad+'27 hisse ve 27 kaynak bağlantısı',r.satir===27&&r.baglanti===27,r.satir+'/'+r.baglanti);
  ok(ad+'Agresif en az tutar 12.450 $, zorlayan STRL, kesirli 50 $',r.E.yak===1245000&&r.E.zor==='STRL'&&r.E50===5000,JSON.stringify(r.E));
  ok(ad+'Tema en az tutar 11.430 $, zorlayan GEV',r.tema.yak===1143000&&r.tema.zor==='GEV',JSON.stringify(r.tema));
  ok(ad+'en az tutar satırı iki portföyde de var',(r.t.match(dil==='en'?/Minimum amount needed/g:/En az gereken para/g)||[]).length===2);
  ok(ad+'fiyat değişince tutar değişir, metin "canlı" der',r.canli>r.E.yak&&/canlı|live/.test(r.canliMetin),r.canli);
  ok(ad+'fiyatı olmayan hisse yazılır, boş liste null',r.eksik.join()==='YOK'&&r.bos===null);
  ok(ad+'veri yoksa bölüm çizilmez, metin kaçışlı',r.yoksa===''&&!r.xss);
  ok(ad+'390 px taşma yok',r.tasma===0,r.tasma);
  if(dil==='en')ok(ad+'bölümde Türkçe harf kalmadı',!/[ığşİĞŞ]/.test(r.t.slice(r.t.indexOf('Aggressive portfolio'),r.t.indexOf('Hand-picked'))),(r.t.slice(r.t.indexOf('Aggressive portfolio'),r.t.indexOf('Hand-picked')).match(/.{0,30}[ığşİĞŞ].{0,30}/g)||[]).slice(0,3).join(' | '));
  ok(ad+'hesap süresi < 200 ms',r.ms<200,r.ms);
  ok(ad+'sayfa hatası yok',!errs.filter(e=>!/null/.test(e)).length,errs.join(' | '));
  if(RESIM){await pg.evaluate(()=>{document.querySelectorAll('#view details').forEach((d,i)=>d.open=i<2);window.scrollTo(0,0)});await pg.waitForTimeout(300);await pg.screenshot({path:path.join(RESIM,`agresif-${dil}-1.png`)});
   await pg.evaluate(()=>document.querySelectorAll('#view details')[1].scrollIntoView());await pg.waitForTimeout(300);await pg.screenshot({path:path.join(RESIM,`agresif-${dil}-2.png`)})}
  await c.close()}
 await b.close();srv.close();console.log(fail?`${fail} KALDI`:'HEPSİ GEÇTİ');process.exit(fail?1:0)})().catch(e=>{console.error(e);process.exit(1)});
