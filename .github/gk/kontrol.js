// Görsel kontrol (Koordinatör): iPhone boyutunda tüm ekranları gerçek veriyle gezer,
// üst üste binen yazı, taşma, kesilen yazı, kaydırma ve alt menü örtmesini, grafik etiket çakışmasını bulur.
// Kullanım: HEDEF=canli|yerel node kontrol.js   (yerel: docs/ 8099'dan, data/ canlı siteden)
const pw=require('playwright');const fs=require('fs');
const CANLI='https://erdeemmyy.github.io/piyasa-app/';
const HEDEF=process.env.HEDEF||'canli';
const URL0=HEDEF==='yerel'?'http://127.0.0.1:8099/':CANLI;
const OUT=process.env.OUT||'cikti';fs.mkdirSync(OUT,{recursive:true});
const BUL=[];let EKRAN=0;const ATLANAN=[],DENETLENEMEDI=[],TUR_HATA=[];   // denetim (ChatGPT): atlanan/hatalı ekran 'geçti' sayılmaz
const ekle=(b)=>{const k=[b.tur,b.ekran,b.pz,b.ayrinti].join('|');if(!BUL.some(x=>x.k===k))BUL.push({...b,k})};

// Fiyat çizgisi etiketlerini kaydet (grafik tuvalde çizildiği için DOM'da görünmez)
const HOOK=()=>{window.__PL=[];let LW;Object.defineProperty(window,'LightweightCharts',{configurable:true,get(){return LW},set(v){
  const cc=v.createChart,csm=v.createSeriesMarkers;LW=Object.assign({},v,{createSeriesMarkers:(se,ms,...r)=>{window.__MK=(window.__MK||[]).concat([{se,ms}]);return csm(se,ms,...r)},createChart:(...a)=>{const ch=cc(...a);window.__PL=[];window.__MK=[];window.__CH=ch;const as=ch.addSeries.bind(ch);
    ch.addSeries=(...b)=>{const s=as(...b);const cp=s.createPriceLine.bind(s);s.createPriceLine=o=>{const l=cp(o);window.__PL.push({s,o,l});return l};return s};return ch}});}});
  const gz=()=>{const g=document.getElementById('gate');if(g&&!g.hidden)g.hidden=true};setInterval(gz,300);};

const DENETLE=()=>{const R=[],vw=innerWidth,vh=innerHeight;const sel=e=>{let s=e.tagName.toLowerCase();if(e.id)s+='#'+e.id;else if(e.classList.length)s+='.'+[...e.classList].slice(0,2).join('.');const p=e.parentElement;return (p&&p.id!=='view'&&p.tagName!=='BODY'?(p.id?'#'+p.id:p.classList[0]?'.'+p.classList[0]:p.tagName.toLowerCase())+' > ':'')+s};
  const txt=e=>(e.textContent||'').replace(/\s+/g,' ').trim().slice(0,50);
  const cs=e=>getComputedStyle(e);const view=document.getElementById('view'),nav=document.getElementById('tabs'),hdr=document.getElementById('top');
  const gorunur=e=>{{const d=e.closest('details:not([open])');if(d&&!e.closest('summary'))return false}for(let a=e;a&&a!==document.body;a=a.parentElement){const c=cs(a);if(c.display==='none'||c.visibility==='hidden'||+c.opacity===0)return false}return true};
  // görünen dikdörtgen: taşmayı kesen atalarla kesiştir
  const kirp=(r,e)=>{let x1=r.left,y1=r.top,x2=r.right,y2=r.bottom;for(let a=e;a&&a!==document.documentElement;a=a.parentElement){const c=cs(a);if(c.overflowX!=='visible'||c.overflowY!=='visible'){const q=a.getBoundingClientRect();if(c.overflowX!=='visible'){x1=Math.max(x1,q.left);x2=Math.min(x2,q.right)}if(c.overflowY!=='visible'){y1=Math.max(y1,q.top);y2=Math.min(y2,q.bottom)}}}return x2-x1>1&&y2-y1>1?{x1,y1,x2,y2}:null};
  const yatayKap=e=>{for(let a=e.parentElement;a&&a!==document.body;a=a.parentElement){const c=cs(a);if(/auto|scroll|hidden|clip/.test(c.overflowX))return a}return null};
  // 1) sayfa yatay taşması
  const de=document.documentElement;if(de.scrollWidth>vw+1)R.push({tur:'sayfa yatay taşıyor',ayrinti:`genişlik ${de.scrollWidth}px > ekran ${vw}px`});
  const els=[...view.querySelectorAll('*'),...(hdr?hdr.querySelectorAll('*'):[])].filter(e=>!e.closest('#chart canvas')&&e.tagName!=='CANVAS');
  els.forEach(e=>{const r=e.getBoundingClientRect();if(r.width<1||r.height<1||!gorunur(e))return;
    if(r.right>vw+1&&!yatayKap(e))R.push({tur:'ekrandan taşan öğe',ayrinti:`${sel(e)} sağ ${Math.round(r.right)}px "${txt(e)}"`});
    const c=cs(e);const kendiYazi=[...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim());
    if(kendiYazi&&e.id!=='livebadge'&&(/hidden|clip/.test(c.overflowX))&&e.scrollWidth>e.clientWidth+2&&c.textOverflow!=='ellipsis'&&c.webkitLineClamp==='none')R.push({tur:'kesilen yazı (yatay)',ayrinti:`${sel(e)} "${txt(e)}"`});
    if(kendiYazi&&(/hidden|clip/.test(c.overflowY))&&e.scrollHeight>e.clientHeight+3&&(c.webkitLineClamp==='none'||!c.webkitLineClamp))R.push({tur:'kesilen yazı (dikey)',ayrinti:`${sel(e)} "${txt(e)}"`});
    if(/^(BUTTON|A)$/.test(e.tagName)&&kendiYazi&&c.overflowX==='visible'&&[...e.childNodes].some(t=>{if(t.nodeType!==3||!t.textContent.trim())return false;const rg=document.createRange();rg.selectNodeContents(t);const q=rg.getBoundingClientRect();return q.right>r.right+2||q.left<r.left-2}))R.push({tur:'düğme yazısı taşıyor',ayrinti:`${sel(e)} "${txt(e)}"`});});
  // 2) üst üste binen yazılar (metin satırı dikdörtgenleriyle)
  const parca=[];const tw=document.createTreeWalker(view,NodeFilter.SHOW_TEXT);let n;while((n=tw.nextNode())){if(!n.textContent.trim())continue;const e=n.parentElement;if(!e||e.closest('svg,canvas,#chart table')||!gorunur(e))continue;const rg=document.createRange();rg.selectNodeContents(n);[...rg.getClientRects()].forEach(r=>{if(r.width<2||r.height<4)return;const k=kirp(r,e);if(k)parca.push({...k,e,t:n.textContent.trim().slice(0,30)})})}
  if(hdr){const tw2=document.createTreeWalker(hdr,NodeFilter.SHOW_TEXT);while((n=tw2.nextNode())){if(!n.textContent.trim())continue;const e=n.parentElement;if(!gorunur(e))continue;const rg=document.createRange();rg.selectNodeContents(n);[...rg.getClientRects()].forEach(r=>{const k=kirp(r,e);if(k)parca.push({...k,e,t:n.textContent.trim().slice(0,30),h:1})})}}
  // svg yazıları (grafik üstü formasyon etiketleri)
  view.querySelectorAll('svg text').forEach(e=>{const r=e.getBoundingClientRect();if(r.width>1&&gorunur(e)){const k=kirp(r,e);if(k)parca.push({...k,e,t:e.textContent.trim().slice(0,30),svg:1})}});
  let say=0;for(let i=0;i<parca.length&&say<40;i++)for(let j=i+1;j<parca.length;j++){const a=parca[i],b=parca[j];if(a.e===b.e||!!a.h!==!!b.h||a.e.contains(b.e)||b.e.contains(a.e))continue;const w=Math.min(a.x2,b.x2)-Math.max(a.x1,b.x1),h=Math.min(a.y2,b.y2)-Math.max(a.y1,b.y1);if(w<=2||h<=3)continue;const kucuk=Math.min((a.x2-a.x1)*(a.y2-a.y1),(b.x2-b.x1)*(b.y2-b.y1));if(w*h<0.25*kucuk)continue;
    R.push({tur:a.svg||b.svg?'grafikte üst üste binen etiket':'üst üste binen yazı',ayrinti:`"${a.t}" [${sel(a.e)}] ↔ "${b.t}" [${sel(b.e)}] (${Math.round(w)}×${Math.round(h)}px, y≈${Math.round(a.y1)})`});say++;break}
  // 3) grafik: fiyat çizgisi etiketleri birbirine çok yakın, çizimler görünen alanın dışında
  if(document.getElementById('chart')&&!window.__CH)R.push({tur:'_grafik',ayrinti:'grafik nesnesi yakalanamadı'});
  if(window.__CH&&document.getElementById('chart')&&document.getElementById('chart').offsetHeight){try{const ch=window.__CH;const PL=(window.__PL||[]).map(x=>({...x,o:(x.l&&x.l.options)?x.l.options():x.o})).filter(x=>x.o.axisLabelVisible!==false);const pane=ch.panes?ch.panes()[0]:null;const H=pane&&pane.getHeight?pane.getHeight():document.getElementById('chart').offsetHeight;
    const ys=PL.map(x=>({y:x.s.priceToCoordinate(x.o.price),t:x.o.title||String(x.o.price)})).filter(x=>x.y!=null&&x.y>=0&&x.y<=H).sort((a,b)=>a.y-b.y);
    for(let i=1;i<ys.length;i++)if(ys[i].y-ys[i-1].y<13)R.push({tur:'grafikte üst üste binen etiket',ayrinti:`fiyat etiketleri "${ys[i-1].t}" ve "${ys[i].t}" ${Math.round(ys[i].y-ys[i-1].y)}px arayla`});
    R.push({tur:'_grafik',ayrinti:`fiyat etiketi ${PL.length}, görünen ${ys.length}`});
    try{const ts=ch.timeScale();const B=(window.draw&&draw.last&&draw.last[0].bars)||[];const by=new Map(B.map(b=>[b[0],b]));const P=[];(window.__MK||[]).forEach(({se,ms})=>(ms||[]).forEach(m=>{if(!m.text)return;const x=ts.timeToCoordinate(m.time);const b=by.get(m.time);const pr=m.price!=null?m.price:b?(m.position==='belowBar'?b[3]:b[2]):null;if(x==null||pr==null)return;const y=se.priceToCoordinate(pr);if(y==null||y<0||y>H)return;P.push({x,y:y+(m.position==='belowBar'?14:m.position==='aboveBar'?-14:0),w:m.text.length*6.2,t:m.text})}));
      let k=0;for(let i=0;i<P.length&&k<3;i++)for(let j=i+1;j<P.length;j++){const a=P[i],c=P[j];if(Math.abs(a.x-c.x)<(a.w+c.w)/2-2&&Math.abs(a.y-c.y)<11){R.push({tur:'grafikte üst üste binen etiket',ayrinti:`işaret yazıları "${a.t}" ve "${c.t}" (${Math.round(Math.abs(a.x-c.x))}px yatay, ${Math.round(Math.abs(a.y-c.y))}px dikey)`});k++;break}}}catch(e){}
    const D=window.draw&&draw.last;const sp=D&&D[1];const cnd=typeof candle!=='undefined'?candle:null;
    if(sp&&cnd){const disari=[];const bak=(v,ad)=>{const y=cnd.priceToCoordinate(v);if(y!=null&&(y<-4||y>H+4))disari.push(`${ad} ${v} (y=${Math.round(y)}, grafik 0–${Math.round(H)})`)};
      const tsOn=!store.get('chartDet',false)&&typeof tsAcik==='function'&&tsAcik(D[0].bars);   // uygulama gibi: formasyon çizimi açıkken sade grafikte sp çizgileri çizilmez
      if(!tsOn){(sp.lines||[]).forEach(l=>{bak(l.p1[1],'çizgi');bak(l.p2[1],'çizgi')});(sp.polys||[]).forEach(p=>{const vs=p.pts.map(q=>q[1]);bak(Math.min(...vs),'yay/çokgen alt');bak(Math.max(...vs),'yay/çokgen üst')});}
      disari.slice(0,4).forEach(d=>R.push({tur:'çizim grafiğin dışına taşıyor',ayrinti:d}))}}catch(e){R.push({tur:'grafik denetimi hata',ayrinti:String(e).slice(0,80)})}}
  return R};

// alt menü içeriği örtüyor mu: en alta kaydırıp son içeriğin altını menünün üstüyle karşılaştır
const ALT=()=>{const view=document.getElementById('view'),nav=document.getElementById('tabs');if(!nav||!nav.offsetHeight)return null;const sc=view.scrollHeight>view.clientHeight+2?view:document.scrollingElement;sc.scrollTop=sc.scrollHeight;return new Promise(r=>setTimeout(()=>{const nt=nav.getBoundingClientRect().top;let mx=0,son='';view.querySelectorAll('*').forEach(e=>{if(e.closest('#chart'))return;{const d=e.closest('details:not([open])');if(d&&!e.closest('summary'))return}let q=e.getBoundingClientRect();if(q.height<1||q.width<1)return;for(let x=e;x&&x!==document.body;x=x.parentElement){const k=getComputedStyle(x);if(k.display==='none'||k.visibility==='hidden'||+k.opacity===0||k.position==='fixed')return;if(x!==view&&k.overflowY!=='visible'){const z=x.getBoundingClientRect();q={bottom:Math.min(q.bottom,z.bottom),top:Math.max(q.top,z.top)};if(q.bottom-q.top<1)return}}if(!(e.textContent||'').trim()&&!/BUTTON|INPUT|IMG|SELECT/.test(e.tagName))return;if(q.bottom>mx){mx=q.bottom;son=(e.textContent||e.tagName).replace(/\s+/g,' ').trim().slice(0,40)}});r({nt:Math.round(nt),mx:Math.round(mx),son,sc:sc===view?'view':'sayfa'})},400))};

// yatay kayan satırlar (Chromium, gerçek dokunmatik olay)
const YATAYLAR=()=>{const out=[];document.querySelectorAll('#view *').forEach((e,i)=>{const c=getComputedStyle(e);if(/auto|scroll/.test(c.overflowX)&&e.scrollWidth>e.clientWidth+8&&e.offsetHeight>10&&!e.closest('#chart')){e.dataset.gkx=i;out.push({i,ad:(e.id?'#'+e.id:'.'+[...e.classList].slice(0,2).join('.'))+' "'+(e.textContent||'').replace(/\s+/g,' ').trim().slice(0,30)+'"'})}});return out};

async function surukle(cdp,x1,y1,x2,y2){const N=8;await cdp.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x:x1,y:y1}]});for(let k=1;k<=N;k++){await cdp.send('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x:x1+(x2-x1)*k/N,y:y1+(y2-y1)*k/N}]});await new Promise(r=>setTimeout(r,16))}await cdp.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});await new Promise(r=>setTimeout(r,500))}

async function ekranlar(p,pz){const V=['home','haftalik','aylik','risk','uzun','otuz','agresif','kirilim','cpf','gurus','analist','port','arac','more','news','draw','settings','bildirim','kilavuz'];if(pz==='abd')V.splice(4,0,'opsiyon','paper');
  const ev=await p.evaluate(()=>{const L=((S.trades||{}).haftalik||{}).long||[];const A=((S.trades||{}).aylik||{}).long||[];const m=((S.longterm||{}).members||[]);return {h:L.slice(0,2).map(x=>x.t),a:A.slice(0,1).map(x=>x.t),u:m.slice(0,1).map(x=>x.t)}});
  const list=V.map(v=>({ad:v,f:`go(${JSON.stringify(v)})`}));
  ev.h.forEach(t=>list.push({ad:'2 haftalık işlem '+t,f:`openTrade('haftalik',S.trades.haftalik.long.find(x=>x.t===${JSON.stringify(t)}))`}));
  ev.a.forEach(t=>list.push({ad:'2 aylık işlem '+t,f:`openTrade('aylik',S.trades.aylik.long.find(x=>x.t===${JSON.stringify(t)}))`}));
  [...new Set([...ev.h,...ev.u,...(pz==='abd'?['RKLB','NFLX']:[])])].forEach(t=>list.push({ad:'hisse '+t,f:`openStock(${JSON.stringify(t)})`}));const h0=ev.h[0]||ev.u[0];if(h0)['w','mo'].forEach(tf=>list.push({ad:'hisse '+h0+' '+tf,f:`openStock(${JSON.stringify(h0)}).then?0:0;setTimeout(()=>setTF(${JSON.stringify(tf)}),3500)`}));return list}

async function tur(b,cihaz,pz,lang,dokun){const ctx=await b.newContext({...pw.devices[cihaz],serviceWorkers:'block'});
  await ctx.addInitScript(([m,l,md])=>{localStorage.setItem('mkt',JSON.stringify(m));localStorage.setItem('lang',JSON.stringify(l));localStorage.setItem('ilkAcilis','false');localStorage.setItem('mod',JSON.stringify(md))},[pz,lang,cihaz==='iPhone SE'?'basit':'uzman']);await ctx.addInitScript(HOOK);
  if(HEDEF==='yerel')await ctx.route(/127\.0\.0\.1:8099\/data\//,async r=>{const u=r.request().url().replace('http://127.0.0.1:8099/',CANLI);try{const res=await ctx.request.get(u);await r.fulfill({response:res})}catch(e){await r.abort()}});
  const p=await ctx.newPage();const hata=[];p.on('pageerror',e=>hata.push(e.message));const cdp=dokun?await ctx.newCDPSession(p):null;
  await p.goto(URL0+'?gk='+Date.now(),{waitUntil:'load'});await p.waitForTimeout(6000);
  const apv=await p.evaluate(()=>typeof APPV!=='undefined'?APPV:'?');const etiket=`${pz}/${lang}/${cihaz.replace('iPhone ','i')}${cihaz==='iPhone SE'?'/basit':''}${dokun?'/dokunmatik':''}`;console.log(' B tur',etiket,'APPV',apv);
  const list=await ekranlar(p,pz);
  for(const s of list){const ad=s.ad;try{await p.evaluate(f=>{if(typeof detail!=='undefined'&&detail&&!/^open/.test(f)){detail=null}return (0,eval)(f)},s.f);await p.waitForTimeout(/ (w|mo)$/.test(ad)?8000:/^(2 |hisse)/.test(ad)?4500:2200);
    const gercek=await p.evaluate(()=>typeof view!=='undefined'?view:'');if(!/^(2 |hisse)/.test(ad)&&gercek&&gercek!==ad){console.log(' B atlandı',etiket,ad,'→',gercek);ATLANAN.push(`[${etiket}] ${ad} → ${gercek}`);continue}
    if(!dokun){(await p.evaluate(DENETLE)).forEach(x=>x.tur==='_grafik'?console.log(' B grafik',etiket,ad,x.ayrinti):ekle({...x,ekran:ad,pz:etiket}));
      const a=await p.evaluate(ALT);if(a&&a.mx>a.nt+1)ekle({tur:'alt menü içeriği örtüyor',ekran:ad,pz:etiket,ayrinti:`son içerik "${a.son}" alt ${a.mx}px, menü üstü ${a.nt}px (${a.mx-a.nt}px örtülü)`});
      await p.screenshot({path:`${OUT}/${etiket.replace(/\//g,'_')}_${ad.replace(/[^\wçğıöşü]+/gi,'_')}.jpg`,type:'jpeg',quality:55,fullPage:false})}
    else{const Y=await p.evaluate(YATAYLAR);for(const y of Y.slice(0,6)){const bilgi=await p.evaluate(i=>{const e=document.querySelector(`[data-gkx="${i}"]`);if(!e)return null;e.scrollIntoView({block:'center'});e.scrollLeft=0;const r=e.getBoundingClientRect();return {x:r.left,w:Math.min(r.width,innerWidth),y:r.top+r.height/2,v:view,d:!!detail,vh:(document.getElementById('tabs')||{getBoundingClientRect:()=>({top:innerHeight})}).getBoundingClientRect().top}},y.i);if(!bilgi||bilgi.y<60||bilgi.y>bilgi.vh-30)continue;await p.waitForTimeout(250);
        await surukle(cdp,bilgi.x+bilgi.w*0.85,bilgi.y,bilgi.x+bilgi.w*0.15,bilgi.y+3);
        const son=await p.evaluate(i=>{const e=document.querySelector(`[data-gkx="${i}"]`);return {sl:e?e.scrollLeft:-1,v:view,d:!!detail,bag:!!(e&&e.isConnected)}},y.i);
        if(son.v!==bilgi.v||son.d!==bilgi.d)ekle({tur:'yatay kaydırma sayfayı değiştirdi',ekran:ad,pz:etiket,ayrinti:`${y.ad}: ${bilgi.v} → ${son.v}`});
        else if(son.sl<=0)ekle({tur:'yatay satır parmakla kaymıyor',ekran:ad,pz:etiket,ayrinti:y.ad});
        if(son.v===bilgi.v&&son.sl>0&&ad!=='draw'){const hedef=await p.evaluate(i=>{const e=document.querySelector(`[data-gkx="${i}"]`);if(!e)return null;const r=e.getBoundingClientRect();const k=[...e.querySelectorAll('button,.chip,a')].find(x=>{const q=x.getBoundingClientRect();return q.left>r.left+r.width*0.4&&q.right<r.right-4&&q.width>20});if(!k)return null;const q=k.getBoundingClientRect();return {x:q.left+q.width/2,y:q.top+q.height/2,t:(k.textContent||'').trim().slice(0,25)}},y.i);
          if(hedef){await cdp.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x:hedef.x,y:hedef.y}]});await cdp.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});await p.waitForTimeout(1200);
            const gor=await p.evaluate(()=>{const out=[];document.querySelectorAll('#view *').forEach(e=>{const c=getComputedStyle(e);if(!/auto|scroll/.test(c.overflowX)||e.scrollWidth<=e.clientWidth+8)return;const on=e.querySelector('.on');if(!on)return;const r=e.getBoundingClientRect(),q=on.getBoundingClientRect();if(q.right>r.right+2||q.left<r.left-2)out.push((on.textContent||'').trim().slice(0,25)+' (satır kaydırması '+e.scrollLeft+'px)')});return out});
            gor.forEach(g=>ekle({tur:'dokununca seçilen düğme ekrandan çıkıyor',ekran:ad,pz:etiket,ayrinti:`"${hedef.t}" dokunuldu → seçili "${g}"`}));
            await p.evaluate(f=>{if(typeof detail!=='undefined'&&detail&&!/^open/.test(f))detail=null;return (0,eval)(f)},s.f);await p.waitForTimeout(1500);await p.evaluate(YATAYLAR)}}
        if(son.v!==bilgi.v){await p.evaluate(f=>(0,eval)(f),s.f);await p.waitForTimeout(1500)}}
      const dk=await p.evaluate(()=>{const v=document.getElementById('view');const sc=v.scrollHeight>v.clientHeight+2?v:document.scrollingElement;sc.scrollTop=0;const nt=(document.getElementById('tabs')||{getBoundingClientRect:()=>({top:innerHeight})}).getBoundingClientRect().top;return {uzun:sc.scrollHeight>sc.clientHeight+40,ad:sc===v?'view':'sayfa',y:Math.round(nt-60)}});
      if(dk.uzun){await surukle(cdp,200,dk.y,200,Math.max(140,dk.y-380));const t=await p.evaluate(()=>{const v=document.getElementById('view');const sc=v.scrollHeight>v.clientHeight+2?v:document.scrollingElement;return sc.scrollTop});if(t<20)ekle({tur:'sayfa parmakla aşağı kaymıyor',ekran:ad,pz:etiket,ayrinti:`kaydırma ${t}px`})}}
    EKRAN++;   // yalnız denetimi sonuna kadar biten ekran sayılır
  }catch(e){const m=String(e.message||e).slice(0,100);DENETLENEMEDI.push(`[${etiket}] ${ad}: ${m}`);ekle({tur:'ekran denetlenemedi',ekran:ad,pz:etiket,ayrinti:m})}}
  hata.forEach(h=>ekle({tur:'JS hatası',ekran:'-',pz:etiket,ayrinti:h.slice(0,120)}));await ctx.close()}

(async()=>{const wk=await pw.webkit.launch(),cr=await pw.chromium.launch();
  const T=[[wk,'iPhone 13','abd','tr',0],[wk,'iPhone 13','abd','en',0],[wk,'iPhone 13','bist','tr',0],[wk,'iPhone 13','kripto','tr',0],[wk,'iPhone SE','abd','tr',0],[cr,'iPhone 13','abd','tr',1],[cr,'iPhone 13','bist','tr',1]];
  const sec=(process.env.TURLAR||'').split(',').filter(Boolean);
  for(const [b,c,pz,l,d] of T){if(sec.length&&!sec.includes(`${pz}-${l}-${c}-${d}`))continue;try{await tur(b,c,pz,l,d)}catch(e){const m=String(e).slice(0,200);console.log(' B tur hata',pz,l,c,m);TUR_HATA.push(`${pz}/${l}/${c}${d?'/dokunmatik':''}: ${m}`)}}
  await wk.close();await cr.close();
  const g={};BUL.forEach(x=>{(g[x.tur]=g[x.tur]||[]).push(x)});let md=`# Görsel kontrol (${HEDEF})\n\n${EKRAN} ekran denetlendi · ${DENETLENEMEDI.length} ekran hata verdi (denetlenemedi) · ${ATLANAN.length} ekran atlandı (başka sayfaya yönleniyor, denetlenmedi) · ${TUR_HATA.length} tur çalışmadı · ${BUL.length} bulgu.\n`;
  if(TUR_HATA.length){md+=`\n## ÇALIŞMAYAN TUR (${TUR_HATA.length}): bu turun ekranları hiç denetlenmedi\n`;TUR_HATA.forEach(x=>md+=`- ${x}\n`)}
  if(ATLANAN.length){md+=`\n## atlanan ekran (${ATLANAN.length}): denetlenmedi\n`;ATLANAN.slice(0,60).forEach(x=>md+=`- ${x}\n`)}
  Object.entries(g).sort((a,b)=>b[1].length-a[1].length).forEach(([t,L])=>{md+=`\n## ${t} (${L.length})\n`;L.slice(0,60).forEach(x=>md+=`- [${x.pz}] ${x.ekran}: ${x.ayrinti}\n`)});
  fs.writeFileSync(`${OUT}/rapor.md`,md);console.log(md.split('\n').map(s=>' B '+s).join('\n'));
  if(process.env.GITHUB_STEP_SUMMARY)fs.appendFileSync(process.env.GITHUB_STEP_SUMMARY,md);
  if(TUR_HATA.length||DENETLENEMEDI.length){console.log(`::error::Görsel kontrol eksik: ${TUR_HATA.length} tur çalışmadı, ${DENETLENEMEDI.length} ekran denetlenemedi`);process.exitCode=1}})();
