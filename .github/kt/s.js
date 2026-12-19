const pw=require('playwright');const fs=require('fs');fs.mkdirSync('../kv/ss',{recursive:true});
(async()=>{const b=await pw.webkit.launch();const c=await b.newContext({...pw.devices['iPhone 13'],serviceWorkers:'block',deviceScaleFactor:2});
await c.addInitScript(()=>{localStorage.setItem('mkt','"abd"');localStorage.setItem('lang','"tr"');localStorage.setItem('mod','"uzman"');setInterval(()=>{const g=document.getElementById('gate');if(g&&!g.hidden)g.hidden=true},300)});
const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));await p.goto('https://erdeemmyy.github.io/piyasa-app/?v='+Date.now());await p.waitForTimeout(7000);
console.log(' A APPV',await p.evaluate(()=>APPV),'built',await p.evaluate(()=>S.built));
const gor=async()=>{await p.evaluate(()=>{const c=document.getElementById('chart'),v=document.getElementById('view');const r=c.getBoundingClientRect(),vr=v.getBoundingClientRect();v.scrollTop+=r.top-vr.top-90});await p.waitForTimeout(700)};
const sh=async n=>{await p.screenshot({path:`../kv/ss/${n}.jpg`,type:'jpeg',quality:70})};
await p.evaluate(()=>openStock('CCL'));await p.waitForTimeout(5000);
console.log(' A ts',JSON.stringify(await p.evaluate(()=>{const T=detail&&detail.ts;return T?{n:(T.liste||[]).length,ad:(T.liste||[]).map(f=>f.ad+'/'+f.durum),sec:typeof tsSec==='function'?tsSec(T):null}:null})));
console.log(' A det',await p.evaluate(()=>store.get('chartDet',false)),JSON.stringify(await p.evaluate(()=>{const sp=draw.last&&draw.last[1];return sp?{polys:(sp.polys||[]).map(x=>({c:x.color,n:x.pts.length,min:Math.min(...x.pts.map(q=>q[1])),t0:x.pts[0][0]})),lines:(sp.lines||[]).length}:null})));
console.log(' A leg',JSON.stringify(await p.evaluate(()=>(document.getElementById('tsleg')||{}).textContent)));
await gor();await sh('1_ccl_hisse');
const box=await p.evaluate(()=>{const r=document.getElementById('chart').getBoundingClientRect();return {x:r.left,y:r.top,w:r.width,h:r.height}});
await p.touchscreen.tap(box.x+box.w*0.55,box.y+box.h*0.4);await p.waitForTimeout(800);console.log(' A mumb',JSON.stringify(await p.evaluate(()=>{const m=document.querySelector('#chart .mumb');return m?{hidden:m.hidden,t:m.textContent.slice(0,120)}:null})));await sh('2_ccl_mum_dokunma');
for(const tf of ['h','a']){const ok=await p.evaluate(tf=>{const bt=[...document.querySelectorAll('#tfb button')].find(x=>x.dataset.tf.toLowerCase()===tf||x.textContent.trim().toLowerCase()===tf);if(!bt)return 'yok '+[...document.querySelectorAll('#tfb button')].map(x=>x.dataset.tf+':'+x.textContent).join(',');bt.click();return 'ok'},tf);await p.waitForTimeout(3000);await gor();console.log(' A tf',tf,ok,JSON.stringify(await p.evaluate(()=>({tf:detail.tf,bars:draw.last&&draw.last[0].bars.length,not:(document.getElementById('tfv')||{}).textContent}))));await sh('3_ccl_'+tf)}
await p.evaluate(()=>{const v=document.getElementById('view');v.scrollTop=v.scrollHeight});await p.waitForTimeout(600);await sh('4_ccl_en_alt');
await p.evaluate(()=>{detail=null;go('haftalik')});await p.waitForTimeout(2500);
const t=await p.evaluate(()=>{const s=(S.trades.haftalik.long||[]).find(x=>x.t==='CCL')||S.trades.haftalik.long[0];openTrade('haftalik',s);return s.t});await p.waitForTimeout(5000);await gor();await sh('5_islem_'+t);
console.log(' A errs',JSON.stringify(errs.slice(0,5)));await b.close()})();
