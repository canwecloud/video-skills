// usage: node shot.js stills t1,t2,...   |   node shot.js range a b outdir
const { chromium } = require('playwright'); const fs=require('fs');
const mode=process.argv[2];const PAGE=process.env.PAGE||'index.html';const FPS=+(process.env.FPS||30);
(async()=>{
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--disable-web-security','--font-render-hinting=none']});
 const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});
 p.on('console',m=>{if(m.type()==='error')console.log('ERR',m.text().slice(0,300))});p.on('pageerror',e=>console.log('PAGEERR',String(e).slice(0,400)));
 await p.goto('http://127.0.0.1:8765/'+PAGE,{waitUntil:'load'});
 await p.waitForFunction('window.READY===true',null,{timeout:120000});
 if(mode==='stills'){fs.mkdirSync('stills',{recursive:true});for(const t of process.argv[3].split(',')){const t0=Date.now();await p.evaluate(t=>window.seek(t),parseFloat(t));await p.screenshot({path:`stills/s_${t}.png`});console.log(t,Date.now()-t0,'ms')}}
 else{const a=+process.argv[3],e=+process.argv[4],out=process.argv[5];fs.mkdirSync(out,{recursive:true});
  for(let f=a;f<e;f++){const fn=`${out}/f_${String(f).padStart(5,'0')}.jpg`;if(fs.existsSync(fn))continue;await p.evaluate(t=>window.seek(t),f/FPS);await p.screenshot({path:fn,type:'jpeg',quality:95});if(f%50===0)console.log('frame',f)}}
 await b.close()})();
