const {webkit,devices}=require('playwright');
const L=s=>console.log(' A '+String(s).replace(/\s+/g,' '));
(async()=>{const b=await webkit.launch();const c=await b.newContext({...devices['iPhone 13'],deviceScaleFactor:2,serviceWorkers:'block'});
await c.addInitScript(()=>{const s=(k,v)=>{if(localStorage.getItem(k)==null)localStorage.setItem(k,JSON.stringify(v))};s('mkt','abd');s('lang','tr');s('mod','uzman');s('dipOpen',true);setInterval(()=>{const g=document.getElementById('gate');if(g)g.style.display='none'},200)});
const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('https://erdeemmyy.github.io/piyasa-app/?t='+Date.now(),{waitUntil:'networkidle'});await p.waitForTimeout(5000);
L('APPV '+await p.evaluate(()=>APPV)+' built '+await p.evaluate(()=>S.built));
L('dvix '+await p.evaluate(()=>JSON.stringify((S.yon||{}).dvix||null).slice(0,300)));
await p.evaluate(()=>document.querySelectorAll('#view details').forEach(d=>d.open=true));for(let k=0;k<3;k++){await p.evaluate(()=>[...document.querySelectorAll('#view *')].filter(x=>x.children.length===0&&/^\s*Aç\s*▾?\s*$/.test(x.textContent)).forEach(x=>x.click()));await p.waitForTimeout(800)}
const t=await p.evaluate(()=>document.querySelector('#view').innerText);
const f=k=>{const i=t.indexOf(k);return i<0?'YOK':t.slice(Math.max(0,i-60),i+220)};
L('ozet satiri: '+f('Dinamik VIX'));L('bolum: '+f('Dinamik VIX · yalnız bilgi'));L('dip karti: '+f('yalnız bilgi içindir'));
await p.evaluate(()=>{const e=[...document.querySelectorAll('#view *')].find(x=>x.children.length<4&&(x.innerText||'').includes('Dinamik VIX · yalnız bilgi'));if(e)e.scrollIntoView({block:'start'})});await p.waitForTimeout(600);
await p.screenshot({path:'../kv/ss/01-dvix.jpg',type:'jpeg',quality:72});
await p.evaluate(()=>{const e=[...document.querySelectorAll('#view *')].find(x=>x.children.length<4&&(x.innerText||'').includes('yalnız bilgi içindir'));if(e)e.scrollIntoView({block:'center'})});await p.waitForTimeout(600);
await p.screenshot({path:'../kv/ss/02-dip.jpg',type:'jpeg',quality:72});
L('radar '+await p.evaluate(async()=>{const r=S.longterm&&S.longterm.radar;if(r)return 'summary gecici='+r.gecici+' liste='+(r.liste||[]).length;try{const x=await (await fetch(DB+'uzun/_liste.json?'+S.built)).json();const rr=x.radar||x;return 'uzun gecici='+rr.gecici+' liste='+((rr.liste||[]).length)}catch(e){return 'radar alanı bulunamadı: '+Object.keys(S.longterm||{}).join(',')}}));
L('IRDM takip '+await p.evaluate(()=>{const T=S.takip||{};return ['haftalik','aylik'].map(w=>{const A=[...((T[w]||{}).acik||[]),...((T[w]||{}).kapanan||[]),...((T[w]||{}).son||[])];const k=A.find(x=>x.t==='IRDM');return w+':'+(k?k.durum+'/'+(k.veri_yok||'')+'/'+String(k.neden||'').slice(0,60):'yok')}).join(' ')}));
L('JS hata '+errs.length+' '+errs.slice(0,3).join(' / '));await b.close()})().catch(e=>L('HATA '+e.message)).finally(()=>process.exit(0));
