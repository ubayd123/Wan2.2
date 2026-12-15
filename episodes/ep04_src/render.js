const {chromium}=require('playwright');
const [w,n]=process.argv.slice(2).map(Number);
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+__dirname+'/scene.html');await p.waitForTimeout(300);const TLDUR=await p.evaluate(()=>TL.dur);
const N=Math.round(TLDUR*30);
for(let f=w;f<N;f+=n){await p.evaluate(t=>render(t),f/30);
 await p.screenshot({path:`frames/f${String(f).padStart(5,'0')}.jpg`,type:'jpeg',quality:93});}
await b.close();})();
