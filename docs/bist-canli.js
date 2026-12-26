// BIST canlı fiyat (Motor – BIST/Kripto kolu). app.js'ten SONRA yüklenir; app.js'in genel işlevlerini (qApply, qBadge) ve değişkenlerini (MK, S) kullanır.
// Asıl yol: telefondan doğrudan TradingView tarayıcısı (bütün BIST hisseleri + XU100/XU030/XBANK tek istekte). Borsa İstanbul kuralı gereği veri 15 dk gecikmelidir.
// TradingView bu siteye izin veriyor (CORS); istek "text/plain" gövdeli olduğu için ön kontrol (preflight) yapılmaz.
// Yedek: seans boyunca dakikada bir çalışan bot (engine/bist_canli.py, .github/workflows/fiyat-bist.yml) 'fiyat-bist' dalına qb.json yazar; TradingView üst üste 2 kez yanıt vermezse oradan okunur.
(function(){
  if(typeof MK==='undefined'||(MK!=='bist'&&MK!=='genel'))return;
  const TV='https://scanner.tradingview.com/turkey/scan',YEDEK='https://raw.githubusercontent.com/'+(typeof REPO!=='undefined'?REPO:'erdeemmyy/piyasa-app')+'/fiyat-bist/qb.json';
  const COLS=['name','close','change_abs','update_time'],ENDEKS={XU100:'XU100.IS',XU030:'XU030.IS',XBANK:'XBANK.IS'};
  let SON=0,HATA=0,KAYNAK='',CALISIYOR=false;
  window.BIST_CANLI={son:()=>SON,kaynak:()=>KAYNAK};
  function seans(){      // İstanbul saatiyle hafta içi 09:55–18:15 (açılış öncesi ve kapanış seansı dahil)
    try{const p=new Intl.DateTimeFormat('en-US',{timeZone:'Europe/Istanbul',weekday:'short',hour:'2-digit',minute:'2-digit',hour12:false}).formatToParts(new Date()),g=k=>p.find(x=>x.type===k).value,m=(+g('hour')%24)*60+(+g('minute'));
      return !['Sat','Sun'].includes(g('weekday'))&&m>=595&&m<=1095}catch(e){return true}}
  async function tv(){
    const al=async b=>{const r=await fetch(TV,{method:'POST',body:JSON.stringify(b),headers:{'Content-Type':'text/plain;charset=UTF-8'},cache:'no-store'});if(!r.ok)throw new Error('tv '+r.status);return (await r.json()).data||[]};
    const L=[...await al({filter:[{left:'exchange',operation:'equal',right:'BIST'},{left:'type',operation:'in_range',right:['stock','dr']}],columns:COLS,range:[0,1500],markets:['turkey']}),
             ...await al({symbols:{tickers:Object.keys(ENDEKS).map(k=>'BIST:'+k)},columns:COLS})];
    const q={};for(const x of L){const d=x.d||[];if(!(d[1]>0))continue;const k=String(d[0]).toUpperCase();q[ENDEKS[k]||k+'.IS']=[d[1],typeof d[2]==='number'?+(d[1]-d[2]).toFixed(4):null,d[3]||Math.floor(Date.now()/1000)]}
    return q}
  async function yedek(){const r=await fetch(YEDEK+'?'+Math.floor(Date.now()/60000),{cache:'no-store'});if(!r.ok)throw new Error('yedek '+r.status);const j=await r.json();if(!j||!j.q||Date.now()/1000-(j.ts||0)>3*3600)throw new Error('yedek eski');return j.q}
  async function cek(){
    if(CALISIYOR||document.hidden||typeof S==='undefined'||!S)return;CALISIYOR=true;
    try{let q=null;
      if(HATA<2){try{q=await tv();KAYNAK='TradingView';HATA=0}catch(e){HATA++}}
      if(!q){try{q=await yedek();KAYNAK='bot'}catch(e){}if(HATA>=2&&HATA++%10===0)HATA=0}      // ara sıra TradingView yeniden denenir
      if(q){const n=Object.keys(q).length;if(n){Object.keys(q).forEach(t=>qApply(t,q[t]));SON=Date.now()}}
      try{qBadge()}catch(e){}
    }finally{CALISIYOR=false}}
  // rozet: BIST sekmesinde son 2 dakikada fiyat geldiyse "● ~15 dk" (gecikme Borsa İstanbul kuralı); gelmediyse app.js'in kendi rozeti
  if(typeof qBadge==='function'){const eski=qBadge;qBadge=function(){const b=document.getElementById('livebadge');
    if(MK==='bist'&&b&&SON&&Date.now()-SON<120000){const EN=(typeof LANG!=='undefined'&&LANG==='en');b.textContent=EN?'● ~15 min':'● ~15 dk';b.title=(EN?'15-minute delayed (Borsa Istanbul rule) · source: ':'15 dk gecikmeli (Borsa İstanbul kuralı) · kaynak: ')+KAYNAK;b.classList.add('on');return}
    return eski.apply(this,arguments)}}
  function dongu(){const ara=seans()?(MK==='bist'?30e3:60e3):10*60e3;setTimeout(()=>{cek().finally(dongu)},ara)}
  const ilk=()=>{if(typeof S!=='undefined'&&S){cek();dongu()}else setTimeout(ilk,1500)};ilk();
  document.addEventListener('visibilitychange',()=>{if(!document.hidden&&Date.now()-SON>25e3)cek()});
})();
