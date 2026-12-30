// Venu gibi çanak (30 Ara, erdem "venu gibi çiz"; Teknik analiz 6a996dee, cizim.dolgu): fincan yayı ile direnç arası
// açık renk dolgu çizilir; çanak seçiliyse grafik çanağa açılır: zaman solda çanak boyunun %20'si, sağda gelecek yay + 3 mum; fiyat dip − 0,6×derinlik … kenar + 0,6×derinlik.
// Çalıştırma: node tests/canak_dolgu.cjs
const fs=require('fs'),path=require('path'),http=require('http');
let fail=0;const ok=(ad,c,x='')=>{console.log((c?'GEÇTİ ':'KALDI ')+ad+(c?'':' → '+x));if(!c)fail++};
let chromium;try{({chromium}=require('playwright'))}catch(e){console.log('ATLANDI: playwright yok, bu sınama çalışmadı (geçti sayılmaz)');process.exit(process.env.CI?1:0)}
const ROOT=path.join(__dirname,'..','docs');
const srv=http.createServer((q,r)=>{const u=decodeURIComponent(q.url.split('?')[0]);fs.readFile(path.join(ROOT,u.endsWith('/')?u+'index.html':u),(e,d)=>{if(e){r.writeHead(404);r.end();return}r.end(d)})}).listen(0,async()=>{
  const b=await chromium.launch(),pg=await b.newPage({viewport:{width:390,height:800}}),errs=[];pg.on('pageerror',e=>errs.push(e.message));await pg.route(u=>u.hostname!=='localhost',r=>r.abort());
  await pg.goto(`http://localhost:${srv.address().port}/index.html`);await pg.waitForTimeout(800);
  if(!await pg.evaluate(()=>!!window.LightweightCharts))await pg.addScriptTag({url:'/lw.js'});
  const kur=async(tip)=>pg.evaluate(async tip=>{const Lw=window.LightweightCharts,g=x=>{const d=new Date(Date.UTC(2026,8,1));let k=0;while(k<x){d.setUTCDate(d.getUTCDate()+1);if(d.getUTCDay()%6)k++}return d.toISOString().slice(0,10)};
    document.querySelectorAll('.tstest').forEach(x=>x.remove());const el=document.createElement('div');el.className='tstest';el.style.cssText='width:360px;height:300px';document.body.prepend(el);
    const n=80,B=[...Array(n)].map((_,i)=>{const c=100-30*Math.sin(Math.PI*i/(n+10));return [g(i),c,c+1,c-1,c,1000]});
    const ch=Lw.createChart(el,{width:360,height:300}),cs=ch.addSeries(Lw.CandlestickSeries);cs.setData(B.map(x=>({time:x[0],open:x[1],high:x[2],low:x[3],close:x[4]})));
    const line=(pts,c,w,d)=>{if(!pts||pts.length<2)return;const s=ch.addSeries(Lw.LineSeries,{color:c,lineWidth:w,lineStyle:d?2:0,priceLineVisible:false,lastValueVisible:false,autoscaleInfoProvider:()=>null});s.setData(pts)};
    const bi=40,fut=[...Array(6)].map((_,i)=>g(n+i)),arc=[...B.slice(bi).map(x=>[x[0],x[4]]),...fut.map((t,i)=>[t,72+5*i])],L=[];
    for(let i=0;i<arc.length-1;i++)L.push({p1:arc[i],p2:arc[i+1],color:'#4B5563',width:1.6,dashed:i>=n-bi-1,sabit:true});L.push({p1:[arc[0][0],100],p2:[arc[arc.length-1][0],100],color:'#22AB94',width:1.2,sabit:true});
    const dolgu=tip==='bozuk'?{pts:arc,ust:'x'}:tip==='yok'?undefined:{pts:arc,ust:100},f={tur:'fincan',ad:'Fincan (yuvarlak dip)',durum:'oluşuyor',seviye:100,bas:B[bi][0],cizim:{lines:L,dolgu}};
    chartObj=ch;detail=null;store.set('tsGiz',false);const o={el,cs,T:{liste:[f]}};tsCiz(ch,B,line,null,o);await new Promise(r=>setTimeout(r,700));
    const p=el.querySelector('svg.tsov path'),r0=ch.timeScale().getVisibleLogicalRange();let r1=null,pr=null,as=null;if(o.odak){o.odak(ch);await new Promise(r=>setTimeout(r,100));r1=ch.timeScale().getVisibleLogicalRange();pr=ch.priceScale('right').getVisibleRange();as=ch.priceScale('right').options().autoScale}const dip=Math.min(...arc.map(q=>q[1])),der=100-dip;
    return {path:!!p,d:p?p.getAttribute('d'):'',fill:p?p.getAttribute('fill'):'',op:p?p.getAttribute('fill-opacity'):'',clip:p?!!p.getAttribute('clip-path'):false,odak:typeof o.odak,r1,beklenen:{from:bi-.2*(n-1-bi),to:n-1+fut.length+3},pr,as,pb:{from:Math.max(0,dip-.6*der),to:100+.6*der},gen:[...ch.panes()[0].getSeries()].filter(s=>s.seriesType()==='Line').map(s=>s.options().lineWidth),ro:ch.timeScale().options().rightOffset}},tip);
  const a=await kur('iyi');
  ok('dolgu yolu çizildi',a.path,JSON.stringify(a));
  ok('yol direnç çizgisinden başlar, yaydan geçer ve kapanır',/^M-?[\d.]+ -?[\d.]+L/.test(a.d)&&a.d.endsWith('Z')&&(a.d.match(/L/g)||[]).length>=40,a.d.slice(0,80));
  ok('renk #E9B872, saydamlık .22, kenar yok, grafik alanına kırpılı',a.fill==='#E9B872'&&a.op==='.22'&&a.clip,a.fill+' '+a.op);
  ok('çanak seçiliyken grafik aralığı çanağa açılır',a.odak==='function'&&a.r1&&Math.abs(a.r1.from-a.beklenen.from)<.01&&Math.abs(a.r1.to-a.beklenen.to)<.01,JSON.stringify([a.r1,a.beklenen]));
  ok('sağ boşluk = gelecek mum sayısı + 3',a.ro===9,String(a.ro));
  ok('fiyat ekseni çanağa göre: otomatik kapalı, dip − 0,6×derinlik … kenar + 0,6×derinlik',a.as===false&&a.pr&&Math.abs(a.pr.from-a.pb.from)<.01&&Math.abs(a.pr.to-a.pb.to)<.01,JSON.stringify([a.pr,a.pb,a.as]));
  ok('sabit çizgiler motorun kalınlığıyla (yay 1,6, direnç 1,2)',a.gen.includes(1.6)&&a.gen.includes(1.2),JSON.stringify(a.gen));
  const y=await kur('yok');
  ok('dolgusu olmayan formasyonda yol yok, aralık eskisi gibi',!y.path&&y.odak!=='function',JSON.stringify(y).slice(0,120));
  const z=await kur('bozuk');
  ok('bozuk dolgu (ust sayı değil) çizilmez, hata vermez',!z.path&&z.odak!=='function',JSON.stringify(z).slice(0,120));
  ok('sayfa hatası yok',!errs.length,errs.join(' | '));
  await b.close();srv.close();console.log(fail?`${fail} KALDI`:'HEPSİ GEÇTİ');process.exit(fail?1:0)});
