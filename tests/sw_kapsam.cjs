// sw.js activate: yalnız Key'in eski önbellekleri silinir. Şart: ad /^pf-(v\d+|data)$/, C ve DC değil,
// ve içinde uygulama kapsamında (registration.scope) en az bir kayıt var. Aynı kökteki başka uygulamalar kalır.
const fs=require('fs'),vm=require('vm');
const src=fs.readFileSync(__dirname+'/../docs/sw.js','utf8');
const SC='https://x.github.io/piyasa-app/',BASKA='https://x.github.io/baska/';
const CS=src.match(/const C='(pf-v\d+)'/)[1];
const ic={[CS]:[SC+'app.js'],'pf-v239':[SC+'app.js'],'pf-v1':[SC+'index.html'],'pf-data':[SC+'data/summary.json'],
 'pf-v7':[BASKA+'a.js'],'pf-data-b':[SC+'x'],'pf-baska':[SC+'y'],'baska-v1':[SC+'z'],'pf-v8':[]};
const mevcut=Object.keys(ic);let silinen=[],act=null,hata=0;
const ctx={self:{addEventListener:(t,f)=>{if(t==='activate')act=f},clients:{claim:()=>{}},skipWaiting:()=>{},registration:{scope:SC}},
 caches:{keys:async()=>mevcut.slice(),delete:async k=>{silinen.push(k);return true},
  open:async k=>({keys:async()=>(ic[k]||[]).map(url=>({url})),addAll:async()=>{},put:async()=>{}}),match:async()=>null},
 fetch:async()=>({ok:true,clone(){return this}}),URL,Request:function(u){this.url=u},location:{origin:'https://x.github.io'},Response:function(){},console};
vm.createContext(ctx);vm.runInContext(src,ctx);
const C=vm.runInContext('C',ctx);
(async()=>{let p;act({waitUntil:x=>{p=x}});await p;
 const ok=(a,m)=>{console.log((a?'✓ ':'✗ ')+m);if(!a)hata++};
 const bek=['pf-v239','pf-v1'].filter(k=>k!==C);
 ok(C===CS,'C = '+C);
 ok(!silinen.includes(C),C+' (güncel) kaldı');
 for(const k of mevcut){const s=silinen.includes(k);ok(s===bek.includes(k),k+(s?' silindi':' kaldı'))}
 console.log(hata?'HATA '+hata:'HEPSİ GEÇTİ');process.exit(hata?1:0)})();
