const { chromium } = require('playwright');
(async()=>{
 const out=process.argv[2];
 const b=await chromium.launch(); const p=await b.newPage({viewport:{width:1600,height:1000},deviceScaleFactor:2.5});
 await p.route(/telegram\.org|fonts\.g|bot\.modenzo|trycloudflare|osrm|jsdelivr|cdnjs/, r=>r.abort());
 await p.addInitScript(()=>{localStorage.setItem('mz_tour_done','1');localStorage.setItem('mz_tip','1');localStorage.setItem('mz_lang2',JSON.stringify({lang:'en',bot:'en'}));});
 await p.goto('http://localhost:8765/index.html?lang=en',{waitUntil:'domcontentloaded'}); await p.waitForTimeout(3000);
 const nav=async(n)=>{await p.click(`.navbtn:has-text("${n}")`); await p.waitForTimeout(1500);};
 const card=async(text,name,minW=300)=>{
   const h=await p.evaluateHandle(([t,minW])=>{
     const it=document.evaluate(`//*[contains(text(),"${t}")]`,document,null,9,null).singleNodeValue; if(!it) return null;
     let e=it; while(e && e.parentElement){ const r=e.getBoundingClientRect(); const cs=getComputedStyle(e); if(r.width>=minW && (parseFloat(cs.borderRadius)>=12 || e.classList.contains('card'))) return e; e=e.parentElement;} return null;},[text,minW]);
   const el=h.asElement(); if(!el){console.log('miss',name);return;}
   await el.screenshot({path:`${out}/${name}.png`}); const bb=await el.boundingBox(); console.log(name,JSON.stringify(bb));
 };
 if(!process.argv[3]){await card('Good morning','ai_summary');}
 await card('Needs attention','needs',500);
 await p.screenshot({path:`${out}/home_full.png`});
 await nav('Loads'); await p.screenshot({path:`${out}/loads_full.png`}); await card('Load 1042','load1042',200);
 await nav('Tracking'); await p.screenshot({path:`${out}/map_full.png`});
 await nav('Updates'); await card('Problem: contact','todos',800);
 await p.click('.content button:has-text("Schedule")'); await p.waitForTimeout(1200); const els=await p.$$('text=/waiting for your decision/i'); console.log('found',els.length); if(els.length){ const el=await els[0].evaluateHandle(e=>{let x=e;while(x&&x.getBoundingClientRect().width<600)x=x.parentElement;return x;}); await el.asElement().screenshot({path:out+'/decision.png'}); }
 await nav('Money'); await p.screenshot({path:`${out}/money_full.png`});
 await b.close();})();
