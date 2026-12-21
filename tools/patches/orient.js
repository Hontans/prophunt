const {run,sleep,end}=require('./hunt.js');const fs=require('fs');const L='F:/games/huntModedSwap/prophunt/notes/staging/levels/';
(async()=>{const cur=JSON.parse(fs.readFileSync('F:/games/huntModedSwap/prophunt/launcher/sandbox_install/editor/levels/civilwar/level_edits.json')).entities.added;
const nw=JSON.parse(fs.readFileSync(L+'civilwar_level_edits.json')).entities.added;
await run('leveleditor open');await sleep(2000);
for(const a of cur){await run('leveleditor select '+a.id);const r=await run('leveleditor hide session');if(/^error/.test(r)){console.log(r.slice(0,200));break}}
await sleep(500);const out={};
for(const a of nw){const m=a.class.match(/_(Cannon|Fence)$/);if(!m)continue;const [x,y,z]=a.transform.pos;const d=[];
 for(let h=0;h<360;h+=15){let mn=20;for(const dz of [.6,1.1]){await run(`leveleditor cam ${x} ${y} ${z+dz} ${h} 0`);await sleep(40);const r=await run('leveleditor pick 0.5 0.5');const q=r.match(/picked .*? at ([-\d.]+) ([-\d.]+) /);mn=Math.min(mn,q?Math.hypot(q[1]-x,q[2]-y):20)}d.push(mn)}
 const s=d.map((v,i)=>Math.min(v,d[(i+1)%24],d[(i+23)%24]));const b=s.indexOf(Math.max(...s));
 const suf=m[0];const zone=JSON.parse(fs.readFileSync(L+'surv_'+['com_h_BanishModeCompound-1','com_g_BanishModeCompound-1','poi_a_banishmode_compound'].find(c=>c.startsWith(a.name.split('-')[1]))+'.json'))[0].comp;
 out[zone+'/'+suf]=b*15;console.log(zone,suf,'cap',b*15,'libre',s[b].toFixed(1),'arriere',d[(b+12)%24].toFixed(1))}
fs.writeFileSync(L+'orient_civilwar.json',JSON.stringify(out));await run('leveleditor close');end()})()
