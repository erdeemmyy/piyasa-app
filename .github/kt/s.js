// Üyelik davet akışı sınaması (sahte ağ, telefon görünümü). Çalıştırma: node tests/uyelik_davet.cjs
// Gereken: playwright (chromium). Gerçek owner.json, ntfy ya da GitHub'a dokunmaz; tüm istekler taklit edilir.
const {webkit,devices}=require('playwright');const fs=require('fs');fs.mkdirSync('../kv/ss',{recursive:true});
const URL0='https://erdeemmyy.github.io/piyasa-app/';const KOD='AAAABBBBCCCCDDDD';let fail=0;const ok=(ad,c,x='')=>{console.log((c?'GEÇTİ ':'KALDI ')+ad+(c?'':' '+x));if(!c)fail++};
(async()=>{const b=await webkit.launch();const errs=[];
 const base={pk:'QEmlNFXlWfxg3QYhOeDinAkcUL/eGq314Ltrk0nUpBQ=',topic:'t',onay:true,tekCihaz:true,davet:true,uyeler:[],kodlar:[],kodSon:{},kodKanit:{}};
 // stale = raw.githubusercontent önbelleği (yeni kod yok), fresh = GitHub API (güncel)
 let stale=structuredClone(base),fresh=structuredClone(base),ntfyDown=0,ntfyBlock=0,netDown=0,posts=[];
 const sayfa=async(opt={})=>{const c=await b.newContext({viewport:{width:390,height:844},hasTouch:true,serviceWorkers:'block',deviceScaleFactor:2,...opt});const p=await c.newPage();p.on('pageerror',e=>errs.push(e.message));await p.route(/api\.github\.com|ntfy\.sh|raw\.githubusercontent/,r=>r.abort());
  await p.route(/raw\.githubusercontent.*owner\.json|erdeemmyy\.github\.io\/piyasa-app\/owner\.json/,r=>netDown?r.abort('internetdisconnected'):r.fulfill({body:JSON.stringify(stale)}));
  await p.route(/api\.github\.com.*contents\/docs\/owner\.json/,r=>netDown?r.abort('internetdisconnected'):r.fulfill({body:JSON.stringify(fresh),contentType:'application/json'}));
  await p.route(/ntfy\.sh/,r=>{if(ntfyBlock&&r.request().method()==='POST')return r.fulfill({status:403,body:'{"code":40399,"error":"blocked"}'});if(ntfyDown){ntfyDown--;return r.fulfill({status:500,body:''})}posts.push(r.request().postData()||'');r.fulfill({body:'{}'})});return p};
 let p=await sayfa();await p.goto(URL0);await p.waitForTimeout(1200);
 const kh=await p.evaluate(k=>mHash('kod:'+k),KOD);
 fresh.kodlar=[kh];fresh.kodSon={[kh]:new Date(Date.now()+18e5).toISOString()};fresh.kodKanit={[kh]:await p.evaluate(async k=>mHash('kk:'+await mHash('kanit:'+k)),KOD)};
 // 1) Yeni kod, önbellek eski: kayıt geçmeli
 p=await sayfa();await p.goto(URL0+'?davet='+KOD);await p.waitForTimeout(1500);
 ok('link açılınca yalnız ad sorulur',await p.isVisible('#g_n')&&!(await p.isVisible('#g_e')));
 // 2) İlk gönderim hatası: "Hoş geldin" denmez, tekrar denemede aynı kimlik
 ntfyDown=1;await p.fill('#g_n','Ali Veli');await p.click('#g_go');await p.waitForTimeout(1200);
 ok('gönderim hatasında içeri alınmaz',await p.isVisible('#gate'),await p.textContent('#g_err'));
 const e1=await p.evaluate(()=>JSON.parse(localStorage.davetDeneme||'null')?.e);
 posts=[];await p.click('#g_go');await p.waitForTimeout(1500);
 ok('önbellek eskiyken yeni kodla kayıt',!(await p.isVisible('#gate')),await p.evaluate(()=>document.querySelector('#g_err')?.textContent));
 ok('tekrar denemede aynı kimlik',await p.evaluate(()=>JSON.parse(localStorage.member||'{}').email)===e1);
 ok('kod bildirimi kodu açık yazmaz',posts.some(x=>x.includes('\\"p\\"'))&&!posts.some(x=>x.includes(KOD)));
 // 3) Yeniden açılış, önbellek hâlâ eski: içeride kalmalı
 await p.reload();await p.waitForTimeout(2500);ok('yeniden açılışta içeride',!(await p.isVisible('#gate')));
 // 4) Ana ekran uygulaması: tam link yapıştırılınca kod çıkarılır (ikinci, kullanılmamış kod)
 const K2='EEEEFFFFGGGGHHHH',kh2=await p.evaluate(k=>mHash('kod:'+k),K2);fresh.kodlar.push(kh2);fresh.kodSon[kh2]=fresh.kodSon[kh];fresh.kodKanit[kh2]=await p.evaluate(async k=>mHash('kk:'+await mHash('kanit:'+k)),K2);
 p=await sayfa();await p.goto(URL0);await p.waitForTimeout(1500);
 await p.fill('#g_n','Ayşe Can');await p.fill('#g_k',URL0+'?davet='+K2);await p.click('#g_go');await p.waitForTimeout(1500);
 ok('yapıştırılan linkten kod',!(await p.isVisible('#gate')),await p.evaluate(()=>document.querySelector('#g_err')?.textContent||''));
 // 4b) Başkasının kullandığı kod reddedilir
 fresh.kullanilan={[kh]:'0000000000000000'};p=await sayfa();await p.goto(URL0);await p.waitForTimeout(1500);
 await p.fill('#g_n','Veli Can');await p.fill('#g_k',KOD);await p.click('#g_go');await p.waitForTimeout(1500);
 ok('kullanılmış kod başka kişiye verilmez',/kullanılmış/.test(await p.evaluate(()=>document.querySelector('#g_err')?.textContent||'')));
 // 5) Eski davetle kalan ekrandan çıkış
 p=await sayfa();await p.goto(URL0+'?davet=ZZZZZZZZZZZZZZZZ');await p.waitForTimeout(1500);
 await p.click('#g_clear');await p.waitForTimeout(300);ok('eski davet bırakılınca seçenekler görünür',await p.isVisible('[data-gm=giris]'));
 // 6) iPhone Safari: yönerge + çıkış düğmesi
 p=await sayfa({...devices['iPhone 13'],viewport:undefined});await p.goto(URL0+'?davet='+KOD);await p.waitForTimeout(1500);
 ok('iPhone Safari yönergesi',await p.isVisible('#g_cp')&&await p.isVisible('#g_clear'));
 // 7) Süresi dolmuş kod
 const yeniKod=async k=>{const h=await p.evaluate(x=>mHash('kod:'+x),k);fresh.kodlar.push(h);fresh.kodKanit[h]=await p.evaluate(async x=>mHash('kk:'+await mHash('kanit:'+x)),k);return h};
 const K3='JJJJKKKKLLLLMMMM',kh3=await yeniKod(K3);fresh.kodSon[kh3]=new Date(Date.now()-6e4).toISOString();
 p=await sayfa();await p.goto(URL0+'?davet='+K3);await p.waitForTimeout(1500);await p.fill('#g_n','Can Su');await p.click('#g_go');await p.waitForTimeout(1500);
 ok('süresi dolmuş kod reddedilir',/süresi dolmuş/.test(await p.evaluate(()=>document.querySelector('#g_err')?.textContent||''))&&await p.isVisible('#gate'));
 // 8) Bağlantı kesintisi: yanlış "geçersiz" denmez, bağlantı gelince aynı ekrandan girilir
 const K4='NNNNPPPPRRRRSSSS',kh4=await yeniKod(K4);fresh.kodSon[kh4]=new Date(Date.now()+18e5).toISOString();
 p=await sayfa();await p.goto(URL0+'?davet='+K4);await p.waitForTimeout(1500);netDown=1;
 await p.fill('#g_n','Ece Su');await p.click('#g_go');await p.waitForTimeout(2000);const m8=await p.evaluate(()=>document.querySelector('#g_err')?.textContent||'');
 ok('kesintide bağlantı hatası (geçersiz değil)',/ulaşılamadı/.test(m8)&&await p.isVisible('#gate'),m8);
 netDown=0;await p.click('#g_go');await p.waitForTimeout(1500);ok('bağlantı gelince tekrar denemede girilir',!(await p.isVisible('#gate')),await p.evaluate(()=>document.querySelector('#g_err')?.textContent||''));
 // 9) Gerçek durum (20 Ara): ntfy.sh başka siteden gelen tarayıcı isteklerine 403 veriyor. Önceden kayıtlı davet sunucuya bir şey göndermeden açılmalı.
 ntfyBlock=1;const K5='TTTTUUUUVVVVYYYY',kh5=await yeniKod(K5);fresh.kodSon[kh5]=new Date(Date.now()+18e5).toISOString();
 const uh5=await p.evaluate(async k=>mHash(await uyeKimlik(k)),K5);fresh.kullanilan={...(fresh.kullanilan||{}),[kh5]:uh5};fresh.uyeler=[...fresh.uyeler,uh5];fresh.ok=[...(fresh.ok||[]),uh5];stale=structuredClone(fresh);
 p=await sayfa();await p.goto(URL0+'?davet='+K5);await p.waitForTimeout(1500);await p.fill('#g_n','Hakan Er');await p.click('#g_go');await p.waitForTimeout(1500);
 ok('ntfy kapalıyken önceden kayıtlı davetle girilir',!(await p.isVisible('#gate')),await p.evaluate(()=>document.querySelector('#g_err')?.textContent||''));
 await p.reload();await p.waitForTimeout(2500);ok('yeniden açılışta içeride (ntfy kapalı)',!(await p.isVisible('#gate')));
 fresh.kodSon[kh5]=new Date(Date.now()-6e4).toISOString();stale=structuredClone(fresh);await p.reload();await p.waitForTimeout(2500);ok('süre dolunca üye içeride kalır',!(await p.isVisible('#gate')));
 const p2=await sayfa();await p2.goto(URL0+'?davet='+K5);await p2.waitForTimeout(1500);await p2.fill('#g_n','Başka Biri');await p2.click('#g_go');await p2.waitForTimeout(1500);
 ok('süresi dolan link başka telefonda açılmaz',await p2.isVisible('#gate')&&/süresi dolmuş/.test(await p2.evaluate(()=>document.querySelector('#g_err')?.textContent||'')));
 fresh.ban=[uh5];stale=structuredClone(fresh);await p.reload();await p.waitForTimeout(2500);ok('kaldırılan üye giremez',await p.isVisible('#gate')&&/kapatıldı/.test(await p.textContent('#gate')));
 // 10) Eski tür link ntfy kapalıyken: anlaşılır mesaj
 const K6='ZZZZ2222333344445',kh6=await yeniKod(K6.slice(0,16));fresh.kodSon[kh6]=new Date(Date.now()+18e5).toISOString();
 p=await sayfa();await p.goto(URL0+'?davet='+K6.slice(0,16));await p.waitForTimeout(1500);await p.fill('#g_n','Eski Tür');await p.click('#g_go');await p.waitForTimeout(1500);
 await p.screenshot({path:'../kv/ss/237_eski_link.jpg',type:'jpeg',quality:72});ok('eski tür linkte "yeni link iste" denir',/yeni bir davet linki/.test(await p.evaluate(()=>document.querySelector('#g_err')?.textContent||''))&&await p.isVisible('#gate'));
 // 11) Yönetici: link oluşturunca kişi owner.json'a önceden yazılır, ad şifreli; Üyeler listesinde görünür
 p=await sayfa();let put=null;
 await p.route(/api\.github\.com\/repos\/[^/]+\/[^/]+$/,r=>r.fulfill({body:JSON.stringify({permissions:{admin:true}}),contentType:'application/json'}));
 await p.route(/api\.github\.com.*contents\/docs\/owner\.json/,r=>{if(r.request().method()==='PUT'){put=JSON.parse(r.request().postData());fresh=JSON.parse(Buffer.from(put.content,'base64').toString());return r.fulfill({body:'{}',contentType:'application/json'})}
   const acc=r.request().headers()['accept']||'';return acc.includes('raw')?r.fulfill({body:JSON.stringify(fresh),contentType:'application/json'}):r.fulfill({body:JSON.stringify({sha:'x',content:Buffer.from(JSON.stringify(fresh)).toString('base64')}),contentType:'application/json'})});
 await p.goto(URL0);await p.waitForTimeout(800);const kp=await p.evaluate(()=>dsKeyPair());fresh.pk=kp.pk;stale=structuredClone(fresh);
 await p.evaluate(k=>{localStorage.ownerSK=JSON.stringify(k.sk);localStorage.ownerPK=JSON.stringify(k.pk);localStorage.ghtok='"x"';localStorage.mod='"uzman"'},kp);await p.reload();await p.waitForTimeout(1500);
 const uyt=()=>p.evaluate(()=>{let d=document.querySelector('#uyt');if(!d){d=document.createElement('div');d.id='uyt';d.style.cssText='position:fixed;top:0;left:0;right:0;z-index:99999;background:#fff;max-height:100vh;overflow:auto';document.body.appendChild(d)}d.innerHTML=membersHTML();bindOwner()});await uyt();
 await p.fill('#okad','Hakkı Deneme');await p.click('#okod');await p.waitForTimeout(1500);
 const yk=await p.evaluate(()=>JSON.parse(localStorage.kodlarim||'[]').slice(-1)[0]?.k);const yuh=await p.evaluate(async k=>mHash(await uyeKimlik(k.replace(/-/g,''))),yk);
 await p.evaluate(()=>{const e=document.getElementById('okad');if(e){e.scrollIntoView();}});await p.screenshot({path:'../kv/ss/237_yonetici_davet.jpg',type:'jpeg',quality:72});ok('link oluşturunca üye önceden yazılır',!!put&&fresh.uyeler.includes(yuh)&&Object.values(fresh.kullanilan).includes(yuh)&&!!fresh.kodAd?.[yuh]&&!JSON.stringify(fresh).includes('Hakkı'));
 await p.evaluate(async()=>{await loadOwnerTaze();MEMBERS=null;await loadMembers()});await uyt();
 ok('Üyeler listesinde davetlinin adı görünür',(await p.textContent('#uyt')).includes('Hakkı Deneme'));
 const q=await sayfa();await q.goto(URL0+'?davet='+yk.replace(/-/g,''));await q.waitForTimeout(1500);await q.fill('#g_n','Hakkı');await q.click('#g_go');await q.waitForTimeout(1500);
 ok('yeni oluşturulan linkle girilir (ntfy kapalı)',!(await q.isVisible('#gate')),await q.evaluate(()=>document.querySelector('#g_err')?.textContent||''));
 ok('sayfa hatası yok',errs.length===0,errs.join(' | '));
 await b.close();console.log(fail?`${fail} KALDI`:'Hepsi geçti');process.exit(0)})();
