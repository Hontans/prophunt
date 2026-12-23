// Répartit des objets en plus partout dans les zones de civilwar (dehors, sur le terrain dégagé), jusqu'aux points de spawn.
// Mesure par rayons avec la caméra de l'éditeur du jeu client ; réécrit les objets « -spread » de <map>_extra.json.
// Usage : node spread.js [objets par zone=45] [écart min en m=13]
const {run,sleep,end,games}=require('./hunt.js');const fs=require('fs'),crypto=require('crypto');
const N=+(process.argv[2]||45),GAP=+(process.argv[3]||13),R=125;
const L=__dirname+'/../../notes/staging/levels/civilwar';
const read=f=>JSON.parse(fs.readFileSync(f)).entities.added;
const base=read(L+'_level_edits.json'),extra=read(L+'_extra.json').filter(a=>!a.spread);
const spawns=JSON.parse(fs.readFileSync(__dirname+'/../../launcher/spawns.json')).civilwar;
// suffixe, indice de guid, gros (rayon libre 2,6 m au lieu de 1,2)
const P=[['_CrateA',0x11],['',0x10],['_HayBox',0x16],['_Bush',0x1d,1],['_CrateE',0x12],['_Sacks',0x19,1],['_Gabion',0x1a],['_Bucket',0x14],['_Workbench',0x15,1],
 ['_Sack',0x18],['_Fence',0x1e,1],['_Cannonballs',0x1c],['_Chair',0x13],['_Cannon',0x1b,1]];
let seed=7;const rnd=()=>{seed=(seed*1664525+1013904223)>>>0;return seed/4294967296};
const T=Math.tan(Math.PI/6),H=25,ASP=1600/1024;
(async()=>{const c=(await games()).find(g=>g.role!=='dedicated');if(!c){console.log('aucun jeu client');return end()}
const pid=c.pid;await run('leveleditor open',pid);
// caméra à plat vers le bas (pitch -89 : décalage de H*tan 1° vers le nord), puis visée au point (dx,dy) par rapport à elle
const cam=async(x,y,z)=>{await run(`leveleditor cam ${x.toFixed(2)} ${y.toFixed(2)} ${z.toFixed(2)} 0 -89.9`,pid);await sleep(60)};
const pick=async(dx,dy,h)=>{const u=.5+dx/(2*h*T*ASP),v=.5-(dy-h*Math.tan(Math.PI/180))/(2*h*T);
 const r=await run(`leveleditor pick ${u.toFixed(5)} ${v.toFixed(5)}`,pid);const m=r.match(/picked (.*?) at ([-\d.]+) ([-\d.]+) ([-\d.]+)/);return m?{w:m[1],q:[+m[2],+m[3],+m[4]]}:null};
const out=[];
for(const [comp,pts] of Object.entries(spawns)){const tag=comp.split('_Banish')[0].split('_banish')[0];
 const pos=pts.map(p=>p.pos),cx=pos.reduce((s,p)=>s+p[0],0)/pos.length,cy=pos.reduce((s,p)=>s+p[1],0)/pos.length,zs=pos.map(p=>p[2]).sort((a,b)=>a-b),z0=zs[zs.length>>2];
 const used=base.concat(extra).filter(a=>a.name.endsWith('-'+tag)).map(a=>a.transform.pos);const n0=used.length;
 let k=0,tries=0;const why={};const no=w=>{why[w]=(why[w]||0)+1};
 while(k<N&&tries++<900){const r=R*Math.sqrt(rnd()),t=rnd()*2*Math.PI,x=cx+r*Math.sin(t),y=cy+r*Math.cos(t);
  if(used.some(u=>Math.hypot(u[0]-x,u[1]-y)<GAP))continue;
  await cam(x,y,z0+H+15);let g=await pick(0,0,H+15);if(!g){no('rien');continue}if(!/terrain/.test(g.w)){no('couvert');continue}
  if(g.q[2]<48.8||Math.abs(g.q[2]-z0)>9){no('hauteur');continue}
  const [gx,gy,gz]=g.q,h=z0+H+15-gz;const big=!!P[k%P.length][2];let bad='';
  for(const rad of big?[1.2,2.6]:[1.2]){for(let j=0;j<8&&!bad;j++){const a=j*Math.PI/4,q=await pick(gx-x+rad*Math.sin(a),gy-y+rad*Math.cos(a),h);
   if(!q||!/terrain/.test(q.w))bad='gêné';else if(Math.abs(q.q[2]-gz)>.22*rad)bad='pente'}if(bad)break}
  if(bad){no(bad);continue}
  const [suf,gi]=P[k%P.length],a=rnd()*Math.PI;
  used.push([gx,gy,gz]);k++;
  out.push({guid:crypto.randomUUID(),id:40000+out.length,name:`PropHunt${suf||'_Barrel'}S${k}-${tag}`,spread:true,layer:'',archetype:'',archetypeGuid:'',class:'PropHunt_Prop'+suf,
   classGuid:`5e1f0a22-7b3c-4d9e-8a${gi.toString(16)}-000000000002`,copyOf:'',transform:{pos:[gx,gy,gz],rotation:[0,0,-Math.sin(a),Math.cos(a)],scale:[1,1,1]}});
 }
 const zz=out.filter(a=>a.name.endsWith('-'+tag)).map(a=>a.transform.pos[2]);
 console.log(tag,'avant',n0,'ajoutés',k,'essais',tries,'refus',JSON.stringify(why),'z',Math.min(...zz),Math.max(...zz));
}
await run('leveleditor close',pid);
fs.copyFileSync(L+'_extra.json',L+'_extra.json.bak');
fs.writeFileSync(L+'_extra.json',JSON.stringify({entities:{added:extra.concat(out)}},null,1));console.log('total en plus',extra.length+out.length);end()})();
