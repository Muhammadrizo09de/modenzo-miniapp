const { chromium } = require('playwright');
(async()=>{
 const out=process.argv[2];
 const b=await chromium.launch(); const p=await b.newPage({viewport:{width:390,height:844},deviceScaleFactor:3});
 await p.route(/telegram\.org|fonts\.g|bot\.modenzo|trycloudflare|osrm|jsdelivr|cdnjs/, r=>r.abort());
 await p.addInitScript(()=>{localStorage.setItem('mz_tour_done','1');localStorage.setItem('mz_tip','1');localStorage.setItem('mz_lang2',JSON.stringify({lang:'en',bot:'en'}));});
 await p.goto('http://localhost:8765/index.html?lang=en',{waitUntil:'domcontentloaded'}); await p.waitForTimeout(3000);
 try{await p.click('button:has-text("Dark")',{timeout:3000}); await p.waitForTimeout(1000);}catch(e){console.log('notheme')}
 const shot=async(n)=>{await p.screenshot({path:`${out}/${n}.png`});};
 await shot('home');
 await p.click('.tab:has-text("Loads")'); await p.waitForTimeout(1200); await shot('loads');
 try{ await p.click('text=Amir K.',{timeout:2500}); await p.waitForTimeout(1200); await shot('load1042'); }catch(e){console.log('noload')}
 await p.click('.tab:has-text("Updates")'); await p.waitForTimeout(1200); await shot('updates');
 try{ await p.click('.content button:has-text("Schedule")',{timeout:2500}); await p.waitForTimeout(1200); await p.evaluate(()=>{const e=[...document.querySelectorAll('*')].find(x=>/waiting for your decision/i.test(x.textContent)&&x.children.length<3); if(e) e.scrollIntoView({block:'center'});}); await p.waitForTimeout(600); await shot('decision'); }catch(e){console.log('nosched')}
 await p.click('.tab:has-text("More")'); await p.waitForTimeout(1200);
 try{ await p.click('text=Truck tracking',{timeout:2500}); await p.waitForTimeout(1500); await shot('map'); }catch(e){console.log('nomap')}
 await b.close();})();
