const { chromium } = require('playwright');
(async()=>{
 const out=process.argv[2];
 const b=await chromium.launch(); const p=await b.newPage({viewport:{width:1600,height:1000},deviceScaleFactor:2.5});
 await p.route(/telegram\.org|fonts\.g|bot\.modenzo|trycloudflare|osrm|jsdelivr|cdnjs/, r=>r.abort());
 await p.addInitScript(()=>{localStorage.setItem('mz_tour_done','1');localStorage.setItem('mz_tip','1');localStorage.setItem('mz_theme','light');localStorage.setItem('mz_lang2',JSON.stringify({lang:'en',bot:'en'}));});
 await p.goto('http://localhost:8765/index.html?lang=en',{waitUntil:'domcontentloaded'}); await p.waitForTimeout(3000);
 const nav=async(n)=>{await p.click(`.navbtn:has-text("${n}")`); await p.waitForTimeout(1500);};
 const sub=async(n)=>{try{await p.click(`.content button:has-text("${n}")`,{timeout:2500}); await p.waitForTimeout(1300);}catch(e){console.log('nosub',n)}};
 const shot=async(n)=>{await p.screenshot({path:`${out}/${n}.png`});};
 try{await p.click('button:has-text("Dark")',{timeout:3000}); await p.waitForTimeout(1200);}catch(e){console.log('notheme')}
 const th=await p.evaluate(()=>document.documentElement.dataset.theme); console.log('theme',th);
 await shot('home');
 await nav('Tracking'); await shot('map');
 await nav('Loads'); await shot('loads');
 await nav('Updates'); await shot('todos'); await sub('Schedule'); await shot('schedule');
 await nav('Money'); await shot('gross'); await sub('Detention'); await shot('detention'); await sub('Scorecard'); await shot('scorecard');
 await nav('More'); await shot('more'); try{ await p.click('text=Team and access',{timeout:2500}); await p.waitForTimeout(1500); await shot('team'); }catch(e){console.log('noteam')}
 await b.close();})();
