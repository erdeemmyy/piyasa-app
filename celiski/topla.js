// Çelişki taraması 1. adım: uygulamayı canlı veriyle açar, her pazar/dil/ekran için
// ekrandaki metni ve her sembolün farklı yollardan aldığı rozeti toplar -> durum.json
// Kullanım: node topla.js <site_kökü_url> <çıktı.json>
const {chromium}=require('playwright');
const URL=process.argv[2]||'http://localhost:8765/', OUT=process.argv[3]||'durum.json';
const VIEWS=['home','opsiyon','gunluk','haftalik','aylik','risk','uzun','kirilim','cpf','gurus','port','news','settings'];
(async()=>{
 const b=await chromium.launch(); const res={zaman:new Date().toISOString(),pazar:{}};
 for(const mk of ['abd','bist','kripto','genel']) for(const lang of ['tr','en']){
  const ctx=await b.newContext(); const p=await ctx.newPage(); const errs=[];
  p.on('pageerror',e=>errs.push(String(e.message).slice(0,200)));
  await p.addInitScript(([mk,lang])=>{localStorage.setItem('mkt',JSON.stringify(mk));localStorage.setItem('lang',JSON.stringify(lang))},[mk,lang]);
  await p.goto(URL+'index.html'); await p.waitForTimeout(2500); await p.waitForFunction(()=>typeof S!=='undefined'&&S&&S.rows,{timeout:30000}).catch(()=>{});
  await p.waitForTimeout(1500);
  const ekran={};
  for(const v of VIEWS){try{await p.evaluate(v=>{go(v)},v);await p.waitForTimeout(['uzun','kirilim','opsiyon'].includes(v)?1500:300);ekran[v]=await p.evaluate(()=>document.querySelector('#view').innerText)}catch(e){ekran[v]='HATA '+e.message.slice(0,100)}}
  const veri= lang==='tr'? await p.evaluate(()=>{
   const out={karar:(typeof modelKarar==='function'?modelKarar():null),regime:S.regime,swing:S.swing||null,ktrend:S.ktrend?{kapali:!!S.ktrend.rejim_kapali,btc:S.ktrend.coin&&S.ktrend.coin.BTC}:null,
     yon2:S.yon2?{rozet:S.yon2.rozet,puan:S.yon2.puan}:null,appver:S.appver,APPV,built:S.built,trade_test:S.trade_test,
     liste:{},rozet:{}};
   const add=(t,src,a)=>{(out.rozet[t]=out.rozet[t]||[]).push([src,rzK(a)[1],a])};
   for(const w of ['gunluk','haftalik','aylik'])for(const[g,L]of Object.entries(S.trades[w]||{})){out.liste[w+'.'+g]=L.length;
     for(const s of L){try{add(s.t,w+'.'+g+'.'+s.side,tradeStatus(s,price(s.t,s.close))[0])}catch(e){}}}
   for(const t of Object.keys(ALL)){try{add(t,'genel',general(ALL[t],price(t))[0])}catch(e){}
     try{if(typeof birincil==='function'){const B=birincil(t,price(t));add(t,'arama',B?B[0]:general(ALL[t],price(t))[0])}}catch(e){}}
   for(const m of (S.longterm&&S.longterm.members)||[]){try{add(m.t,'uzun',ltStatus(m,price(m.t,m.close))[0])}catch(e){}}
   out.liste.uzun=((S.longterm&&S.longterm.members)||[]).length;
   if(S.claude_pf&&S.claude_pf.members)for(const m of S.claude_pf.members){try{add(m.t,'key',keyAct(m)[0])}catch(e){}}
   for(const w of ['gunluk','haftalik','aylik'])for(const x of ((S.takip&&S.takip[w]&&S.takip[w].acik)||[])){add(x.t,'takip.'+w+'.'+x.side,x.side==='LONG'?'TUT':'SHORT')}
   return out}) : null;
  res.pazar[mk+'_'+lang]={ekran,veri,hata:errs};
  await ctx.close();
 }
 await b.close(); require('fs').writeFileSync(OUT,JSON.stringify(res));console.log('ok',OUT);
})();
