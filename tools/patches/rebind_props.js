// Recrée sur place (levelprobe respawn) les objets prop-hunt posés par give + move : les joueurs déjà connectés
// les reçoivent alors au bon endroit. Usage : node rebind_props.js <pid serveur> [nombre max] [ids à ignorer, séparés par ,]
const {run,sleep,end}=require('./hunt.js');const fs=require('fs'),path=require('path'),crypto=require('crypto');
const pid=+process.argv[2],max=+(process.argv[3]||99),skip=new Set((process.argv[4]||'').split(','));
const el=path.resolve(__dirname,'../../notes/staging/elements');fs.mkdirSync(el,{recursive:true});
(async()=>{const l=[...(await run('entities class:PropHunt',pid)).matchAll(/^(PropHunt_\S+) at .* \(slot (\d+)\)/gm)].filter(m=>!skip.has(m[2])).slice(0,max);let ok=0;const ids=[];
for(const [,cls,id] of l){const e=await run('levelprobe entity '+id,pid);
 const p=(e.match(/^position (.+)$/m)||[])[1],r=(e.match(/^rotation (.+)$/m)||[])[1];if(!p||!r||!e.includes('class '+cls)){console.log('illisible',id);continue}
 const q=r.trim().split(/\s+/),f=path.join(el,'rebind.xml').replace(/\\/g,'/');
 fs.writeFileSync(f,`<Entity Name="${cls}-r${id}" Pos="${p.trim().split(/\s+/).join(',')}" Rotate="${q[3]},${q[0]},${q[1]},${q[2]}" EntityClass="${cls}" EntityGuid="${crypto.randomUUID()}"/>\n`);
 const a=await run(`levelprobe respawn ${id} ${f} nolinks`,pid);const n=(a.match(/after: entity (\d+)/)||[])[1];if(n){ok++;ids.push(n)}else console.log('raté',cls,id,a.slice(0,250));await sleep(80)}
console.log('recréés',ok,'/',l.length,'ids',ids.join(','));end()})();
