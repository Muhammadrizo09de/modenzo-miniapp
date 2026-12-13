const { chromium } = require('playwright');
(async()=>{
 const out=process.argv[2], W=+process.argv[3], H=+process.argv[4], tag=process.argv[5];
 const b=await chromium.launch(); const p=await b.newPage({viewport:{width:W,height:H},deviceScaleFactor:2});
 await p.route(/telegram\.org|fonts\.g|bot\.modenzo|trycloudflare/, r=>r.abort());
 await p.addInitScript(()=>{localStorage.setItem('mz_tour_done','1');localStorage.setItem('mz_tip','1');localStorage.setItem('mz_lang2',JSON.stringify({lang:'en',bot:'en'}));});
 await p.goto('http://localhost:8765/index.html?lang=en',{waitUntil:'domcontentloaded'}); await p.waitForTimeout(3500);
 await p.screenshot({path:`${out}/${tag}_home.png`});
 const sel = tag==='w' ? '.navbtn' : '.tab';
 const names=await p.$$eval(sel,t=>t.map(x=>x.innerText.trim().replace(/\s+/g,' ')));
 console.log(JSON.stringify(names));
 for (let i=0;i<names.length;i++){ const els=await p.$$(sel); try{await els[i].click(); await p.waitForTimeout(1500); await p.screenshot({path:`${out}/${tag}_${i}.png`});}catch(e){console.log('fail',i)} }
 await b.close();})();
