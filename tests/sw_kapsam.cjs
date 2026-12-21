// sw.js activate: yalnız Key'in eski kabuk önbellekleri (pf-vNNN) silinir; pf-data, aynı kökteki başka uygulamalar (pf-x, pf-v12-baska, baska-v1) kalır.
const fs=require('fs'),vm=require('vm');
const src=fs.readFileSync(__dirname+'/../docs/sw.js','utf8');
let silinen=[],act=null,hata=0;
const mevcut=['pf-v240','pf-v241','pf-data','pf-baska','pf-v12-baska','pf-datax','baska-v1','pf-v'];
const ctx={self:{addEventListener:(t,f)=>{if(t==='activate')act=f},clients:{claim:()=>{}},skipWaiting:()=>{}},
 caches:{keys:async()=>mevcut.slice(),delete:async k=>{silinen.push(k);return true},open:async()=>({addAll:async()=>{},put:async()=>{}}),match:async()=>null},
 fetch:async()=>({ok:true,clone(){return this}}),URL,Request:function(u){this.url=u},location:{origin:'https://x'},Response:function(){},console};
vm.createContext(ctx);vm.runInContext(src,ctx);
const C=vm.runInContext('C',ctx);
(async()=>{let p;act({waitUntil:x=>{p=x}});await p;
 const bek=mevcut.filter(k=>/^pf-v\d+$/.test(k)&&k!==C);
 const ok=(a,m)=>{console.log((a?'✓ ':'✗ ')+m);if(!a)hata++};
 ok(C==='pf-v'+(src.match(/pf-v(\d+)/)||[])[1],'C = '+C);
 for(const k of mevcut){const s=silinen.includes(k);ok(s===bek.includes(k),k+(s?' silindi':' kaldı'))}
 console.log(hata?'HATA '+hata:'HEPSİ GEÇTİ');process.exit(hata?1:0)})();
