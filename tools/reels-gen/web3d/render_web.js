const { chromium } = require('playwright'); const { spawn } = require('child_process');
(async()=>{
 const [mode,a,b,out]=[process.argv[2],+process.argv[3],+process.argv[4],process.argv[5]];
 const br=await chromium.launch({args:['--disable-gpu-vsync']}); const p=await br.newPage({viewport:{width:1920,height:1200},deviceScaleFactor:1});
 p.on('pageerror',e=>console.log('ERR',e.message));
 await p.goto('http://localhost:8790/scene.html'); await p.waitForFunction(()=>window.ready); await p.evaluate(()=>document.fonts.ready);
 await p.waitForTimeout(800);
 if(mode==='preview'){ for(const t of process.argv.slice(3).map(Number)){ await p.evaluate(t=>render(t),t); await p.screenshot({path:`${process.env.OUT}/wb_${t}.jpg`,type:'jpeg',quality:85}); } await br.close(); return; }
 const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-r','30',out],{stdio:['pipe','inherit','inherit']});
 for(let i=Math.round(a*30);i<Math.round(b*30);i++){ await p.evaluate(t=>render(t),i/30); const buf=await p.screenshot({type:'jpeg',quality:93}); if(!ff.stdin.write(buf)) await new Promise(r=>ff.stdin.once('drain',r)); }
 ff.stdin.end(); await new Promise(r=>ff.on('close',r)); await br.close();
})();
