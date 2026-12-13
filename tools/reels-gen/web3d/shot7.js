const { chromium } = require('playwright');
(async()=>{
 const out=process.argv[2];
 const b=await chromium.launch(); const p=await b.newPage({viewport:{width:1600,height:1000},deviceScaleFactor:2.5});
 await p.route(/telegram\.org|fonts\.g|bot\.modenzo|trycloudflare|osrm|jsdelivr|cdnjs/, r=>r.abort());
 await p.addInitScript(()=>{localStorage.setItem('mz_tour_done','1');localStorage.setItem('mz_tip','1');localStorage.setItem('mz_lang2',JSON.stringify({lang:'en',bot:'en'}));});
 await p.goto('http://localhost:8765/index.html?lang=en',{waitUntil:'domcontentloaded'}); await p.waitForTimeout(3000);
 const grab=async(text,name,minW=300,maxH=260,minH=40)=>{
   const h=await p.evaluateHandle(([t,minW,maxH,minH])=>{
     const it=document.evaluate(`//*[contains(normalize-space(.),"${t}") and not(*[contains(normalize-space(.),"${t}")])]`,document,null,9,null).singleNodeValue; if(!it) return null;
     let e=it; while(e && e.parentElement){ const r=e.getBoundingClientRect(); if(r.width>=minW && r.height>=minH && r.height<=maxH) { let q=e.parentElement; while(q){const rr=q.getBoundingClientRect(); if(rr.height>maxH||rr.width>r.width*1.6) break; e=q; q=q.parentElement;} return e;} e=e.parentElement;} return null;},[text,minW,maxH,minH]);
   const el=h.asElement(); if(!el){console.log('miss',name);return;}
   await el.scrollIntoViewIfNeeded(); await p.waitForTimeout(150);
   await el.screenshot({path:`${out}/${name}.png`}); const bb=await el.boundingBox(); console.log(name,Math.round(bb.width),Math.round(bb.height));
 };
 const nav=async(n)=>{await p.click(`.navbtn:has-text("${n}")`); await p.waitForTimeout(1500);};
 await grab('Good morning','aisum',400,400);
 await grab('Relay agent','f_relay',400,160); await grab('Warehouse agent','f_wh',400,160); await grab('Dispatch agent','f_disp',400,160); await grab('Road agent','f_road',400,160); await grab('Promise agent','f_prom',400,160);
 await grab('Update Board','n_ub',400,140); await grab('Detention: 2081','n_det',400,140); await grab('Promise overdue','n_prom',400,140); await grab('Chains ahead','n_chain',400,140);
 await grab('Gross today','k_gross',150,200); await grab('In transit','k_transit',150,200); await grab('Running late','k_late',150,200);
 await nav('Loads'); await grab('Load 1042','panel1042',250,700);
 await nav('Tracking'); await grab('UNIT 2080','u2080',250,120); await grab('UNIT 2081','u2081',250,120); await grab('UNIT 2090','u2090',250,120);
 await nav('Updates'); await grab('Problem: contact the driver','t1',800,140); await grab('Call the driver','t2',800,160); await grab('Wake the driver up','t3',800,160);
 await b.close();})();
