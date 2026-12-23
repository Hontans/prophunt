// Equipement obligatoire du mode prop-hunt, applique par le serveur a tous les joueurs selon leur role (machine Server_PropRole, step16 de hunters.xml).
//   choice (a l'arrivee) = carte The Sun (devenir hunter) + carte The Moon (devenir objet)
//   hunter = Nagant + carte The World ; hider = decoys + chokes + carte The World (redevenir humain et choisir a nouveau)
// Usage : node loadouts.js [pid du serveur|auto]   (tourne sans fin ; auto : retrouve le serveur dedie s'il redemarre)
const {run:run0,sleep,games}=require(process.env.HUNT_JS||'./hunt.js');
const KIT={choice:'L2:::2216,2212:::',hunter:'L2:54::2217:::',hider:'L2::30,324:2217:::'};
const WANT={choice:'||TheMoon,TheSun',hunter:'NagantM1895||TheWorld',hider:'|ChokeBombs,Decoys|TheWorld'};
const P='7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d',MACH=P+'3a00',ST={[P+'3a10']:'choice',[P+'3a11']:'hunter',[P+'3a12']:'hider'},TICK=+(process.env.TICK||400);
const log=(...a)=>console.log(new Date().toLocaleTimeString('fr-FR'),'[loadouts]',...a);
// si ce fichier change, se relance tout seul (plus besoin de relancer le .bat)
const fs=require('fs'),cp=require('child_process');let mt=fs.statSync(__filename).mtimeMs;
function reload(){let m;try{m=fs.statSync(__filename).mtimeMs}catch(e){return}
 if(m===mt)return;mt=m;if(cp.spawnSync(process.execPath,['--check',__filename]).status!==0){log('nouvelle version invalide, ignoree');return}
 log('nouvelle version, relance');cp.spawn(process.execPath,[__filename,...process.argv.slice(2)],{stdio:'inherit',cwd:process.cwd()});process.exit(0)}
let pid=/^\d+$/.test(process.argv[2]||'')?+process.argv[2]:0;const AUTO=!pid;
const run=c=>run0(c,pid);
const pl=new Map(); // canal -> {name,ent,obj,role,bad,wait}
// « armes|outils|consommables » tries, sans les poings
function sig(t){const out={0:[],T:[],C:[]};let list=-1;
 for(const l of t.split('\n')){let m=l.match(/^list (\d+):/);if(m){list=+m[1];continue}
  m=l.match(/^\s+slot \d+ index \d+: (\S+?)#\d+/);if(!m||/Fists$/.test(m[1])||list>1)continue;
  const n=m[1].replace(/^.*W[A-Z]\d{4}/,'');out[list===0?0:/^\d.Consumable/.test(m[1])?'C':'T'].push(n)}
 return [out[0],out.T,out.C].map(a=>a.sort().join(',')).join('|')}
async function role(ch,p){ // lit l'etat Server_PropRole du chasseur de ce joueur
 for(let i=0;i<2;i++){
  if(!p.obj){const t=await run('editor objects');const m=t.match(new RegExp('^object (\\d+) 0 \\d+ '+p.ent+' HunterBasic','m'));if(!m)return null;p.obj=m[1]}
  const t=await run('editor inspect '+p.obj);
  const e=t.match(/^entity (\d+)/m),s=t.match(new RegExp('^machine '+MACH+' (\\S+)','m'));
  if(e&&+e[1]===p.ent&&s)return ST[s[1]]||null;
  p.obj=0}
 return null}
async function check(ch,p,readRole){
 const h=await run('health #'+ch),m=h.match(/\(hunter (\d+)[),]/);
 if(!m||!/alive/.test(h))return;
 if(+m[1]!==p.ent){p.ent=+m[1];p.obj=0;p.role=null}
 if(readRole||!p.role){const r=await role(ch,p);if(!r)return;if(r!==p.role){log(p.name,'->',r);p.role=r;p.bad=0;p.wait=0}}
 if(Date.now()<p.wait)return;
 const cur=sig(await run('loadout show #'+ch));if(cur===WANT[p.role]){p.bad=0;return}
 const r=await run(`loadout swap #${ch} ${KIT[p.role]}`),ok=sig(r)===WANT[p.role];
 log(p.name,'equipement',p.role,ok?'mis':'refuse : '+r.trim().slice(0,150),'(avant :',cur+')');
 if(ok)p.bad=0;else p.wait=Date.now()+Math.min(30000,1000*2**++p.bad)}
(async()=>{let turn=0,rr=0,lastCount='',tick=0,quiet=false;log('demarre');
for(;;){try{
 if(AUTO&&(!pid||tick%25===0)){const d=(await games()).find(g=>g.role==='dedicated');
  if(!d){if(!quiet)log('serveur dedie absent, attente');quiet=true;pid=0;pl.clear();await sleep(3000);continue}
  if(d.pid!==pid){pid=d.pid;quiet=false;pl.clear();lastCount='';log('serveur dedie pid',pid);await run('cvar g_unlimitedAmmo 1')}}
 tick++;if(tick%10===0)reload();
 const list=await run('players');if(/aucun pipe|n'est pas lancé/.test(list)){pid=AUTO?0:pid;pl.clear();await sleep(3000);continue}
 const seen=new Set(),fresh=[];
 for(const l of list.split('\n')){const [c,name,,st]=l.split('\t');if(!/^\d+$/.test(c||'')||st!=='playing')continue;
  seen.add(+c);if(!pl.has(+c)){pl.set(+c,{name,ent:0,obj:0,role:null,bad:0,wait:0});fresh.push(+c)}}
 for(const c of [...pl.keys()])if(!seen.has(c))pl.delete(c);
 if(pl.size){
  const t=await run(`states ${MACH} count`),n=(t.match(/^state .*$/gm)||[]).join(' ');
  const all=[...pl.keys()];
  if(n!==lastCount){lastCount=n;for(const c of all)await check(c,pl.get(c),true)}      // quelqu'un s'est transforme ou est redevenu hunter
  else{for(const c of fresh)await check(c,pl.get(c),true);
   const c=all[turn++%all.length];await check(c,pl.get(c),false);
   if(tick%10===0){const d=all[rr++%all.length];await check(d,pl.get(d),true)}}} // rattrape deux changements simultanes
 // sinon un joueur par tour
 else lastCount='';
}catch(e){log('erreur',e.message)}
await sleep(TICK)}})();
