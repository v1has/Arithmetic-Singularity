// node test/phase2.js: main claims of INVESTIGATION_2.md, checked with the instrument's own engine (independent of the Python)
const E=require('../js/engine.js'),assert=require('assert');
const step=(g,d,b)=>E.chargeOfDigits(E.kDigits(g,d,b)),key=g=>g.join();
// ghost basin and count
for(let b=8;b<=120;b+=2){const U=E.build(5,b),h=b/2,N=U.next.length;let f=-1;for(let s=0;s<N;s++)if(U.G[2*s]===h&&U.G[2*s+1]===h-1)f=U.fate[s];
 const B=[];let n=0;for(let s=0;s<N;s++)if(U.fate[s]===f){B.push(U.G[2*s]+','+U.G[2*s+1]);n+=U.W?U.W[s]:E.weight([U.G[2*s],U.G[2*s+1]],5,b);}
 assert.deepStrictEqual(B.sort(),[`${h},0`,`${h+1},0`,`${h},${h-1}`].sort());assert.strictEqual(Math.round(n),40*b*b-80*b-10);}
console.log('ghost: three states and 40b^2-80b-10, every even base 8..120');
// nine-digit line
for(let b=4;b<=2000;b++){let c=0;for(let x=Math.ceil((4*b-1)/5);x<=Math.floor((5*b-1)/6);x++){const g=[x,2*x-b,3*x-2*b,b-x];assert.strictEqual(key(step(g,9,b)),key(g));c++;}if(b===2000)console.log('nine digits: every point of the line fixed, bases 4..2000; at base 2000 there are',c);}
// four-digit classification in even bases
const pred=(k,q)=>q===1?[...Array((k-1)>>1)].flatMap(()=>[k,k+2]).concat(k%2?[]:[k/2,k/2+1]):q===3?(k%2?[3*k+3]:[k+1,2*k+2]):q===5?(k%2?[]:k%4?[2*k+2]:[k+1]):(2**k%q===1?[k+1]:[]);
let one=[];
for(let b=4;b<=300;b+=2){let q=b,k=0;while(q%2===0){q/=2;k++;}const U=E.build(4,b),N=U.next.length,seen=new Set(),L=[];let cyc=0;
 for(let s=0;s<N;s++){if(U.depth[s]!==0||seen.has(s)||U.G[2*s]===0)continue;let t=s,len=0,irr=false;do{seen.add(t);const x=U.G[2*t],y=U.G[2*t+1];if(y===0||Math.abs(2*x-b)===Math.abs(2*y-b))irr=true;len++;t=U.next[t];}while(t!==s);cyc++;if(irr)L.push(len);}
 const n=(a,c)=>a-c;assert.deepStrictEqual(L.sort(n),pred(k,q).sort(n),'base '+b);if(cyc===1)one.push(b);}
console.log('four digits: borrow cycles as predicted, every even base 4..300; single-cycle bases:',one.join(' '));
assert.deepStrictEqual(one,[...Array(149)].map((_,i)=>4+2*i).filter(b=>{let q=b,k=0;while(q%2===0){q/=2;k++;}return (q===3||q===5)&&k%2===1||q===7&&k%3!==0;}));
console.log('phase 2 checks passed');
