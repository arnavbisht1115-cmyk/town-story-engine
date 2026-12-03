import { chromium } from 'playwright';
import { createServer } from 'node:http';
import { createReadStream, existsSync, mkdirSync } from 'node:fs';
import { extname, join, normalize } from 'node:path';
import { spawn } from 'node:child_process';
const root=process.cwd();
const mime={'.html':'text/html','.js':'text/javascript','.json':'application/json'};
const server=createServer((req,res)=>{
 const raw=decodeURIComponent((req.url||'/').split('?')[0]);
 const path=normalize(join(root,raw));
 if(!path.startsWith(root)){res.writeHead(403);return res.end();}
 const file=raw==='/'?join(root,'index.html'):path;
 if(!existsSync(file)){res.writeHead(404);return res.end('not found');}
 res.setHeader('Content-Type',mime[extname(file)]||'application/octet-stream');createReadStream(file).pipe(res);
});
await new Promise(r=>server.listen(4173,'127.0.0.1',r));
const browser=await chromium.launch({headless:true,args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-webgl']});
try{
 const page=await browser.newPage({viewport:{width:540,height:960},deviceScaleFactor:1});
 page.on('console',m=>{if(m.type()==='error')console.error(m.text());});
 page.on('pageerror',e=>console.error(e));
 await page.goto('http://127.0.0.1:4173/',{waitUntil:'networkidle'});
 await page.waitForFunction(()=>window.__PILOT_READY__===true);
 const out=join(root,'out');mkdirSync(join(out,'frames'),{recursive:true});
 const fps=24,frames=96;
 for(let i=0;i<frames;i++){
  await page.evaluate(t=>window.renderAt(t),i/fps);
  await page.screenshot({path:join(out,'frames',String(i).padStart(4,'0')+'.png')});
 }
 const ff=spawn('ffmpeg',['-y','-framerate',String(fps),'-i',join(out,'frames','%04d.png'),'-c:v','libx264','-pix_fmt','yuv420p','-movflags','+faststart',join(out,'town-story-threejs-pilot.mp4')],{stdio:'inherit'});
 const code=await new Promise((resolve,reject)=>{ff.on('close',resolve);ff.on('error',reject);});
 if(code!==0)throw new Error('ffmpeg failed: '+code);
 console.log('PILOT_MP4='+join(out,'town-story-threejs-pilot.mp4'));
} finally {await browser.close();server.close();}
