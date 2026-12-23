const {chromium}=require('playwright');const path=require('path'),URL0='file://'+path.resolve(__dirname,'../../index.html');
// node test/browser/interactions.js <output-dir>  (needs Playwright + Chromium)
const S=process.argv[2]||'.';
(async()=>{const br=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await br.newPage({viewport:{width:900,height:700}});p.on('pageerror',e=>console.log('PAGEERR',e.message));
await p.goto(URL0);await p.waitForTimeout(500);
const T=s=>p.textContent(s);
await p.fill('#num','12z4');await p.press('#num','Enter');console.log('bad:',await T('#num-msg'));
await p.fill('#num','1112');await p.press('#num','Enter');console.log('path:',(await p.$$eval('#path li',e=>e.map(x=>x.textContent))).join(' '));
await p.fill('#num','1111');await p.press('#num','Enter');console.log('repdigit:',(await p.$$eval('#path li',e=>e.map(x=>x.textContent))).join(' '));
await p.click('#b-up');console.log(await T('#base-out'),await T('#fac'),await T('#stats'));
for(const d of ['2','3','5','6','7','8','9','4']){await p.click(`#digits button:text-is("${d}")`);await p.waitForTimeout(150);console.log(d,await T('#stats'))}
await p.evaluate(()=>{const b=document.getElementById('base');b.value=300;b.dispatchEvent(new Event('input'))});await p.waitForTimeout(600);console.log(await T('#base-out'),await T('#t-max'));
await p.click('#digits button:text-is("7")');await p.waitForTimeout(900);console.log('clamped base',await T('#base-out'));
await p.click('#sky',{position:{x:430,y:330}});await p.click('#mode button:nth-child(3)');await p.click('#layers button:nth-child(1)');await p.click('#layers button:nth-child(2)');console.log('layers',await p.$$eval('#layers button',b=>b.map(x=>x.ariaPressed)));
await p.focus('#sky');for(const k of ['ArrowLeft','+',' '])await p.keyboard.press(k);console.log('play btn',await T('#play'));
for(let i=0;i<9;i++){await p.click('#next');} console.log('tour wraps to',await T('#x-count'),p.url().split('#')[1]);
await p.evaluate(()=>{__instrument.setWorld(4,10);__instrument.seek(6)});await p.waitForTimeout(300);const sc=await p.evaluate(()=>[document.documentElement.scrollWidth,innerWidth]);console.log(sc);
await p.click('#open-notes');await p.waitForTimeout(300);await p.screenshot({path:S+'/notes.png'});await p.click('#close-notes');
await br.close()})();
