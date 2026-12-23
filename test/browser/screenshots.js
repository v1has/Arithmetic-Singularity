const {chromium}=require('playwright');const path=require('path'),URL0='file://'+path.resolve(__dirname,'../../index.html');
// node test/browser/screenshots.js <output-dir> expedition:step[:fraction[:width:height]] ...
const S=process.argv[2];
const jobs=process.argv.slice(3); // id:step[:frac[:w:h]]
(async()=>{const br=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
for(const j of jobs){const [id,n,f,w,h]=j.split(':');const p=await br.newPage({viewport:{width:+w||1440,height:+h||900},deviceScaleFactor:2});p.on('console',m=>m.type()=='error'&&!/ERR_/.test(m.text())&&console.log(id,m.text()));p.on('pageerror',e=>console.log(id,'PAGEERR',e.message));
await p.goto(URL0+'#'+id,{waitUntil:'load'});await p.evaluate(([n,f])=>{__instrument.stopSpin();__instrument.seek(+n);__instrument.setT(+f||0)},[n,f]);await p.waitForTimeout(1800);await p.screenshot({path:`${S}/${id}-step${n}${w?'-'+w:''}.jpg`,type:'jpeg',quality:86,timeout:60000});await p.close()}
await br.close()})();
