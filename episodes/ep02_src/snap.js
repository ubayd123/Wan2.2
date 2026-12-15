const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
await p.goto('file://'+__dirname+'/scene.html');await p.waitForTimeout(300);
for(const t of process.argv.slice(2)){await p.evaluate(t=>render(t),parseFloat(t));await p.screenshot({path:`snap_${t}.png`});}
console.log(errs.join('\n')||'no errors');await b.close();})();
