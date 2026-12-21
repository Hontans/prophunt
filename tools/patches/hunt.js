// client du connecteur MCP hunt-sandbox (garde-fou conservé)
const {spawn}=require('child_process');
const p=spawn('node',['F:/games/huntModedSwap/prophunt/tools/hunt-mcp/server.js'],{stdio:['pipe','pipe','inherit']});
let buf='',id=0;const w={};
p.stdout.on('data',d=>{buf+=d;let i;while((i=buf.indexOf('\n'))>=0){const l=buf.slice(0,i);buf=buf.slice(i+1);if(l.trim()){const m=JSON.parse(l);w[m.id]&&w[m.id](m)}}});
const rpc=(method,params)=>new Promise(r=>{const n=++id;w[n]=r;p.stdin.write(JSON.stringify({jsonrpc:'2.0',id:n,method,params})+'\n')});
let ready=rpc('initialize',{protocolVersion:'2025-03-26',capabilities:{},clientInfo:{name:'s',version:'1'}});
exports.run=async(cmd,pid)=>{await ready;const m=await rpc('tools/call',{name:'run',arguments:pid?{cmd,pid}:{cmd}});return m.error?'RPCERR '+m.error.message:m.result.content.map(c=>c.text).join('\n')};
exports.games=async()=>{await ready;const m=await rpc('tools/call',{name:'games',arguments:{}});try{return JSON.parse(m.result.content.map(c=>c.text).join(''))}catch(e){return []}};
exports.sleep=ms=>new Promise(r=>setTimeout(r,ms));
exports.end=()=>p.kill();
if(require.main===module)(async()=>{for(const c of process.argv.slice(2)){if(/^sleep \d+/.test(c)){await exports.sleep(+c.slice(6));continue}const t=Date.now();const o=await exports.run(c);console.log('> '+c+' ('+(Date.now()-t)+'ms)\n'+o.slice(0,2500))}exports.end()})();
