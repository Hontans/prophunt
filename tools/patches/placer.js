// Pose les objets (15 + extras de <map>_extra.json) de la zone active sur un serveur dédié, à chaque match, dès qu'un joueur est en vie.
// Usage : node placer.js <pid du serveur|auto> <map> [durée_min=180, 0 = sans fin]  (auto : trouve le serveur dédié, même s'il redémarre)     (positions : notes/staging/levels/<map>_level_edits.json)
const {run:run0,sleep,end,games}=require('./hunt.js');const fs=require('fs');
const AUTO=process.argv[2]==='auto';let pid=AUTO?0:+process.argv[2];const [map,min]=[process.argv[3],+(process.argv[4]??180)];
const run=(c,p)=>run0(c,p);
const L=__dirname+'/../../notes/staging/levels/'+map;const all=JSON.parse(fs.readFileSync(L+'_level_edits.json')).entities.added.concat(fs.existsSync(L+'_extra.json')?JSON.parse(fs.readFileSync(L+'_extra.json')).entities.added:[]);
const EL=require('path').resolve(__dirname,'../../notes/staging/elements');fs.mkdirSync(EL,{recursive:true});
const log=(...a)=>console.log(new Date().toLocaleTimeString('fr-FR'),...a);
const props=async()=>{const r=await run('entities class:PropHunt',pid);const m=r.match(/(\d+) entities of class/);return m?+m[1]:-1};
(async()=>{const stop=min>0?Date.now()+min*6e4:Infinity;let last='',fails=0;
while(Date.now()<stop){
 if(AUTO){const d=(await games()).find(g=>g.role==='dedicated');if(!d){await sleep(5000);continue}if(d.pid!==pid){pid=d.pid;log('serveur dédié pid',pid)}}
 let c;try{c=await run('compound',pid)}catch(e){c=''}
 if(/aucun pipe|n'est pas lancé/.test(c)){if(++fails>5&&!AUTO){log('serveur arrêté, fin');break}await sleep(5000);continue}fails=0;
 const z=(c.match(/^(\S*[Bb]anish\S*[Cc]ompound\S*) at/m)||[])[1];
 const pl=await run('players',pid);const ch=(pl.match(/^\s*#?(\d+)\s/m)||[])[1];
 if(pl!==last){log('players:',pl.trim().replace(/\n/g,' / ').slice(0,300));last=pl}
 if(z&&ch){const n=await props();const list=all.filter(a=>z.startsWith(a.name.split('-').pop()));
  if(n>=0&&n<list.length){
   const h=await run('health #'+ch,pid);if(/alive/.test(h)){
    log('zone',z,'joueur #'+ch,'objets présents',n);let ok=0;
    const have=(await run('entities class:PropHunt',pid));
    const cnt={};for(const l of have.split('\n')){const k=(l.match(/^(\S+) at/)||[])[1];if(k)cnt[k]=(cnt[k]||0)+1}
    for(const a of list){if(cnt[a.class]>0){cnt[a.class]--;continue}
     const g=await run(`give #${ch} ${a.class}`,pid);const id=(g.match(/entity (\d+)/)||[])[1];
     if(!id){log('give raté',a.class,g.trim().slice(0,150));continue}
     const [x,y,zz]=a.transform.pos,q=a.transform.rotation,hd=((-2*Math.atan2(q[2],q[3])*180/Math.PI)+360)%360;
     // respawn (et pas move) : l'objet est recréé au bon endroit, donc bien placé aussi chez les joueurs déjà connectés
     const f=(EL+'/placer.xml').replace(/\\/g,'/');fs.writeFileSync(f,`<Entity Name="${a.name}" Pos="${x},${y},${zz}" Rotate="${q[3]},${q[0]},${q[1]},${q[2]}" EntityClass="${a.class}" EntityGuid="${require('crypto').randomUUID()}"/>\n`);
     const m=await run(`levelprobe respawn ${id} ${f} nolinks`,pid);if(/after: entity/.test(m))ok++;else log('respawn raté',a.class,m.trim().slice(0,150));await sleep(60)}
    log('posés',ok,'/ présents',await props())}}}
 await sleep(5000)}end()})()
