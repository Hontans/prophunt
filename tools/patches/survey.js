const {run,sleep,end}=require('./hunt.js');const fs=require('fs');
const [map,comp,out,lim]=process.argv.slice(2);
const pts=JSON.parse(fs.readFileSync('F:/games/huntModedSwap/prophunt/launcher/spawns.json'))[map][comp].slice(0,lim?+lim:999);
const D=Math.PI/180;
async function ray(x,y,z,h,p){const f=n=>n.toFixed(2);
 await run(`leveleditor cam ${f(x)} ${f(y)} ${f(z)} ${f(h)} ${p}`);await sleep(25);
 let r=await run('leveleditor pick 0.5 0.5');
 const v=r.match(/view at ([-\d.]+) ([-\d.]+) ([-\d.]+) heading ([-\d.]+) pitch ([-\d.]+)/);
 if(v&&(Math.abs(v[1]-x)>.03||Math.abs(v[2]-y)>.03||Math.abs(v[3]-z)>.03||Math.abs(v[5]-p)>.2)){await sleep(60);r=await run('leveleditor pick 0.5 0.5')}
 const m=r.match(/picked .*? at ([-\d.]+) ([-\d.]+) ([-\d.]+)/);
 if(!m)return null;const q=[+m[1],+m[2],+m[3]];return {q,d:Math.hypot(q[0]-x,q[1]-y,q[2]-z)}}
(async()=>{const res=[];
for(const p of pts){const [x,y,z]=p.pos;const c=[];
 for(let k=0;k<8;k++){const r=await ray(x,y,z+.7,k*45,0);c.push(r?Math.min(r.d,20):20)}
 const order=[...c.keys()].filter(k=>c[k]>2).sort((a,b)=>Math.min(c[b],c[(b+1)%8],c[(b+7)%8])-Math.min(c[a],c[(a+1)%8],c[(a+7)%8])).slice(0,2);
 for(const k of order){const o=Math.min(1.6,c[k]/2+.2),cx=x+Math.sin(k*45*D)*o,cy=y+Math.cos(k*45*D)*o;
  const g=await ray(cx,cy,z+1,0,-89.9);if(!g||Math.abs(g.q[2]-z)>.35)continue;
  const gz=g.q[2];let flat=0;for(const a of [0,90,180,270]){const q=await ray(cx+Math.sin(a*D)*.5,cy+Math.cos(a*D)*.5,z+1,0,-89.9);flat=Math.max(flat,q?Math.abs(q.q[2]-gz):9)}
  if(flat>.25)continue;
  let cl=20,up;for(let j=0;j<8;j++){const r=await ray(cx,cy,gz+.55,j*45+22.5,0);cl=Math.min(cl,r?r.d:20)}
  up=await ray(cx,cy,gz+.55,0,89.9);
  res.push({map,comp,pt:p.name,pos:[+cx.toFixed(3),+cy.toFixed(3),+gz.toFixed(3)],clear:+cl.toFixed(2),flat:+flat.toFixed(2),up:up?+(up.d+.55).toFixed(1):99});}
}
fs.writeFileSync(out,JSON.stringify(res));console.log(comp,pts.length,'points',res.length,'emplacements',res.map(r=>r.clear+'/'+r.up).join(' '));end()})();
