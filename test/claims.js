// node test/claims.js: figures quoted in the app and DISCOVERIES.md
const E=require('../js/engine.js');
for(const b of [10,40,200]){const U=E.build(3,b);let bad=0;for(let g=1;g<b;g++){const h=U.G[U.next[g]],q=U.G[U.next[U.next[g]]];const c=x=>x-b/2;if(h>b/2&&h-q!==1)bad++;}console.log('3-digit unit fall, violations',b,bad)}
for(const b of [40,41]){const U=E.build(4,b);console.log('base',b,'depth',U.maxDepth,'H end',U.H.at(-1).toFixed(2))}
const n=(f)=>{const s=new Set();const m=f.length;(function p(a,r){if(!r.length){for(let k=0;k<1<<m;k++)s.add(a.map((v,i)=>(k>>i&1?-v:v)||0).join());return}r.forEach((v,i)=>p([...a,v],[...r.slice(0,i),...r.slice(i+1)]))})([],f);return s.size};
console.log('wells 5,7,9:',n([1,1]),n([1,1,0]),n([3,3,1,1]));
const U=E.build(5,512);console.log('5-digit depth/b',U.maxDepth/512);
let w=0;for(let b=5;b<=399;b+=2)w=Math.max(w,E.build(4,b).maxDepth);console.log('4 digits: longest fall over all odd bases 5..399:',w);
