/* Blind tests of the instruments. Positive controls: known theorems must come out unprompted. Negative controls: nothing may come out. */
const G=require('./graph'),L=require('./laws'),S=require('./systems').all,assert=require('assert');
const FEAT=['image','eden','recurrent','cycles','fixed','maxPeriod','maxDepth','basinMax','basinMin','basinMin2'];
const law=l=>l?`${l.forms.map(([r,f])=>(l.period>1?(l.kind==='odd-part'?r+': ':`n≡${r} mod ${l.period}: `):'')+f).join(' ; ')}   [from n=${l.from}, ${l.tests} predictions correct]`:'no law';
const measure=(s,ns)=>ns.map(n=>[n,G.portrait(s.build(n).next)]),seq=(P,f)=>P.map(([n,p])=>[n,p[f]]);
/* negative: 300 random families x 10 features */
{const base=S.find(s=>s.grammar==='control');const rng=s=>()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
 let bad=0,tot=0;const ex=[];for(let k=0;k<300;k++){const P=[];for(let n=4;n<=44;n++){const r=rng(k*100003+n*17),N=n*n,x=new Int32Array(N);for(let i=0;i<N;i++)x[i]=Math.floor(r()*N);P.push([n,G.portrait(x)])}for(const f of FEAT){tot++;const l=L.find(seq(P,f));if(l){bad++;ex.push(f+': '+law(l))}}}
 console.log(`NEGATIVE  random maps: ${bad} false laws in ${tot} attempts`,ex.slice(0,3).join(' | '));
 const primes=[2,3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73,79,83,89,97,101,103,107,109,113,127,131,137,139,149,151,157,163,167,173];console.log('NEGATIVE  the primes:',law(L.find(primes.map((p,i)=>[i+1,p]))));}
/* positive */
const digit=(d,ns)=>{ /* Kaprekar at any digit count */ return ns.map(b=>{const N=b**d,x=new Int32Array(N),a=new Array(d);for(let i=0;i<N;i++){let y=i;for(let k=0;k<d;k++){a[k]=y%b;y=(y-a[k])/b}a.sort((p,q)=>q-p);let u=0,v=0;for(let k=0;k<d;k++){u=u*b+a[k];v=v*b+a[d-1-k]}x[i]=u-v}return[b,G.portrait(x)]})};
const K3=digit(3,L.ARITH&&Array.from({length:37},(_,i)=>i+4));
console.log('POSITIVE  Kaprekar 3 digits, longest fall:',law(L.find(seq(K3,'maxDepth'))));
const K5=digit(5,[8,10,12,14,16,18,20,22]);
console.log('POSITIVE  Kaprekar 5 digits, even bases, second-smallest basin (truth 40n^2-80n-10):',law(L.find(seq(K5,'basinMin2').concat([]),{maxDegree:3})));
{const s=S.find(x=>x.id==='heap/one:heap'),P=measure(s,s.sizes);const tri=P.filter(([n,p])=>p.cycles===1&&p.fixed===1).map(x=>x[0]);console.log('POSITIVE  Bulgarian solitaire: single fixed point exactly at n =',tri.join(' '),'(truth: triangular numbers); at 10:',P.find(x=>x[0]===10)[1].maxDepth,'steps');}
{const s=S.find(x=>x.id==='residue/2x'),P=measure(s,s.sizes);console.log('POSITIVE  doubling mod n, recurrent:',law(L.find(seq(P,'recurrent'))),'| longest cycle:',law(L.find(seq(P,'maxPeriod'))),'| longest fall:',law(L.find(seq(P,'maxDepth'))));}
/* 4-digit Kaprekar: states on cycles that never meet a borrow line, for all bases. Truth: unordered pairs of distinct non-zero classes of (Z/q)/+-1 */
{const P=[];const g=(x,y,b)=>{const a=y?[x,y-1,b-1-y,b-x]:x?[x-1,b-1,b-1,b-x]:[0,0,0,0];a.sort((p,q)=>q-p);return[a[0]-a[3],a[1]-a[2]]};
 for(let b=6;b<=130;b+=2){const N=b*(b+1)/2,x=new Int32Array(N),B=new Uint8Array(N);let s=0;for(let i=0;i<b;i++)for(let j=0;j<=i;j++){const[u,w]=g(i,j,b);if(j===0||Math.abs(2*i-b)===Math.abs(2*j-b))B[s]=1;x[s++]=u*(u+1)/2+w}const p=G.portrait(x,{keep:1});let c=0;p.heads.forEach((h,k)=>{let u=h,ok=true;do{if(B[u])ok=false;u=x[u]}while(u!==h);if(ok)c+=p.periods[k]});P.push([b,c])}
 console.log('POSITIVE  Kaprekar 4 digits, even bases, borrow-free recurrent states (truth C((q-1)/2,2) = q^2/8 - q/2 + 3/8):',law(L.find(P)));}
