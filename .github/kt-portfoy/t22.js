const {chromium,webkit,devices}=require('playwright');const B=process.argv[2]==='webkit'?webkit:chromium;const URL_=process.argv[3]||'http://localhost:8765/index.html';
(async()=>{const b=await B.launch();const ctx=await b.newContext({serviceWorkers:'block',acceptDownloads:true,...(process.argv[2]==='webkit'?devices['iPhone 13']:{})});const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
await pg.route(/finnhub|ntfy\.sh|api\.github|yahoo/,r=>r.abort());
await pg.addInitScript(()=>{if(sessionStorage.getItem('x'))return;sessionStorage.setItem('x',1);const s=(k,v)=>localStorage.setItem(k,JSON.stringify(v));
 s('mkt','abd');s('ownerOK',true);s('ghtok','github_pat_GIZLI');s('ownerSK','SK');s('fhkey','FH');s('member',{name:'A'});s('did','abc');
 s('pf',[{id:'p1',t:'AAA',kind:'haftalik',entry:100,stop:95}]);s('pfk',[{id:'k1',t:'BBB',entry:1,exit:2}]);s('pfal',[{id:'a1',t:'AAA',p:120}]);
 s('ntfy','konu123');s('notif',true);s('kirilim',false);s('bldLog',[{t:'AAA',b:'x',ts:1}]);s('bldRead',{q:1});s('mod','uzman');s('pa',{para:{usd:1000}});s('dw_AAA',[{k:'line'}]);s('klCiz_AAA',[{name:'x'}]);s('theme','light')});
await pg.goto(URL_);await pg.waitForTimeout(2000);
await pg.evaluate(()=>{const g=document.getElementById('gate');if(g)g.remove();S=S||{built:'x',trades:{haftalik:{long:[],short:[],etf:[]},aylik:{long:[],short:[],etf:[]}},longterm:{members:[]},macro:[],takip:{}};go('port')});await pg.waitForTimeout(800);
const share=await pg.evaluate(()=>({canShare:!!navigator.canShare,share:!!navigator.share,ua:navigator.userAgent.slice(0,60)}));console.log('share',JSON.stringify(share));
// indirme düğmesi
let dl=null;const dP=pg.waitForEvent('download',{timeout:5000}).catch(()=>null);await pg.evaluate(()=>document.getElementById('pfexp').click());dl=await dP;
let txt;if(dl){const p=await dl.path();txt=require('fs').readFileSync(p,'utf8');console.log('indirildi',dl.suggestedFilename())}else{console.log('download olayı yok (paylaşım yolu?)');txt=await pg.evaluate(()=>JSON.stringify(pfYedekVeri()))}
const j=JSON.parse(txt);console.log('v',j.v,'ayar',Object.keys(j.ayar).sort().join(','),'gizli var mı',/GIZLI|"SK"|"FH"|abc/.test(txt));
// telefonu sıfırla, yeni uygulama gibi
await pg.evaluate(()=>{localStorage.clear();localStorage.setItem('mkt','"abd"')});await pg.reload();await pg.waitForTimeout(2000);
await pg.evaluate(()=>{const g=document.getElementById('gate');if(g)g.remove();S=S||{built:'x',trades:{haftalik:{long:[],short:[],etf:[]},aylik:{long:[],short:[],etf:[]}},longterm:{members:[]},macro:[],takip:{}};go('port')});await pg.waitForTimeout(800);
require('fs').writeFileSync('/tmp/pwt/yedek.json',txt);
const fcP=pg.waitForEvent('filechooser',{timeout:5000});await pg.evaluate(()=>document.getElementById('pfimp').click());const fc=await fcP;await fc.setFiles('/tmp/pwt/yedek.json');await pg.waitForTimeout(2500);
const after=await pg.evaluate(()=>{const o={};['pf','pfk','pfal','ntfy','notif','kirilim','bldLog','mod','pa','dw_AAA','klCiz_AAA','theme','ghtok','ownerSK','fhkey','member'].forEach(k=>o[k]=localStorage.getItem(k));return o});
console.log(JSON.stringify(after));
// eski biçim
await pg.waitForTimeout(1500);await pg.evaluate(()=>{const g=document.getElementById('gate');if(g)g.remove();S=S||{built:'x',trades:{haftalik:{long:[],short:[],etf:[]},aylik:{long:[],short:[],etf:[]}},longterm:{members:[]},macro:[],takip:{}};go('port')});await pg.waitForTimeout(800);
require('fs').writeFileSync('/tmp/pwt/eski.json',JSON.stringify({v:1,pf:[{id:'p9',t:'ZZZ',entry:5}],pfk:[],pfal:[]}));
const fc2P=pg.waitForEvent('filechooser',{timeout:5000});await pg.evaluate(()=>document.getElementById('pfimp').click());const fc2=await fc2P;await fc2.setFiles('/tmp/pwt/eski.json');await pg.waitForTimeout(1500);
console.log('eski biçim sonrası pf',await pg.evaluate(()=>PF().map(x=>x.id).join(',')));
console.log('hatalar',errs.filter(e=>!/null|S is/.test(e)));await b.close()})();
