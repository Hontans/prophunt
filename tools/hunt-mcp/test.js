'use strict';
// node test.js : teste server.js contre de FAUX jeux (pipes à un autre nom). N'envoie rien au vrai jeu.

const assert = require('assert');
const net = require('net');
const path = require('path');
const { spawn } = require('child_process');

const PREFIX = `hunt_mcp_test_${process.pid}_`;
process.env.HUNT_MCP_PIPE_PREFIX = PREFIX;
const { checkCommand } = require('./server.js');

const received = [];
function fakeGame(pid, role) {
  return new Promise((resolve) => {
    const server = net.createServer((s) => {
      s.on('error', () => {});
      s.on('data', (d) => {
        const cmd = d.toString('utf8');
        if (cmd !== 'role') received.push(`${pid}:${cmd}`);
        if (cmd === 'role') s.end(`ok\n${role}`);
        else if (cmd === 'big') s.end('ok\n' + 'é'.repeat(32000));
        else if (cmd === 'hang') return;
        else if (cmd === 'bad') s.end("error: unknown command 'bad'");
        else s.end(`ok\n${cmd}`);
      });
    }).listen(`\\\\.\\pipe\\${PREFIX}${pid}`, () => resolve(server));
  });
}

function client() {
  const child = spawn(process.execPath, [path.join(__dirname, 'server.js')], { stdio: ['pipe', 'pipe', 'inherit'] });
  const waiting = new Map();
  let buffer = '';
  let id = 0;
  child.stdout.setEncoding('utf8').on('data', (c) => {
    buffer += c;
    const lines = buffer.split('\n');
    buffer = lines.pop();
    for (const l of lines) {
      const m = JSON.parse(l); // échoue si stdout contient autre chose que du JSON
      waiting.get(m.id)?.(m);
    }
  });
  const request = (method, params) => new Promise((resolve) => {
    waiting.set(++id, resolve);
    child.stdin.write(JSON.stringify({ jsonrpc: '2.0', id, method, params }) + '\n');
  });
  const call = async (name, args) => {
    const { result } = await request('tools/call', { name, arguments: args });
    return { text: result.content[0].text, isError: result.isError };
  };
  return { child, request, call };
}

(async () => {
  for (const c of ['kick Bob', 'KICK Bob', ' kickid 2', 'ban Bob', 'unban Bob', 'bans clear', 'comms ban Bob', 'comms unban Bob',
    'stall 5', 'console kick Bob', 'line ban Bob', 'typed kickid 3', 'console r_x 1; kick Bob', 'console "kick" Bob',
    'line console stall 3', 'console ban_remove 1', 'console ;;ban Bob', 'role\nkick Bob', '']) {
    assert.throws(() => checkCommand(c), undefined, `devrait être refusé : ${JSON.stringify(c)}`);
  }
  for (const c of ['role', 'bans', 'comms', 'where Bob', 'chat all pas de kick; ban', 'banitems', 'console ban_status', 'editor objects']) {
    assert.strictEqual(checkCommand(c), c);
  }

  const servers = [await fakeGame(101, 'offline'), await fakeGame(102, 'dedicated')];
  const { child, request, call } = client();

  const init = await request('initialize', { protocolVersion: '2025-03-26' });
  assert.strictEqual(init.result.protocolVersion, '2025-03-26');
  assert.strictEqual((await request('initialize', {})).result.protocolVersion, '2025-06-18');
  assert.strictEqual((await request('tools/list')).result.tools.length, 9);
  assert.strictEqual((await request('nope')).error.code, -32601);

  assert.deepStrictEqual(JSON.parse((await call('games', {})).text).map((g) => [g.pid, g.role]), [[101, 'offline'], [102, 'dedicated']]);
  assert.strictEqual((await call('help', {})).text, 'ok\nhelp');
  assert.strictEqual((await call('run', { cmd: 'game', pid: 102 })).text, 'ok\ngame');
  assert.strictEqual((await call('inspect', { object: 11011 })).text, 'ok\neditor inspect 11011');
  assert.strictEqual((await call('apply_script', { doc: 'libs\\a.xml', mode: 'restart', includers: ['libs/b.xml'] })).text,
    'ok\neditor apply libs/a.xml restart libs/b.xml');
  assert.ok((await call('apply_script', { doc: 'libs/a.xml', mode: 'x' })).isError);
  assert.ok((await call('apply_script', { doc: 'a b.xml', mode: 'live' })).isError);
  assert.strictEqual((await call('console', { command: 'r_x' })).text, 'ok\nconsole r_x');
  assert.strictEqual((await call('where', { player: '#1' })).text, 'ok\nwhere #1');
  assert.strictEqual((await call('states', {})).text, 'ok\nstates');
  assert.strictEqual((await call('run', { cmd: 'big' })).text.length, 32003);
  assert.ok((await call('run', { cmd: 'bad' })).isError);
  assert.match((await call('run', { cmd: 'role', pid: 999 })).text, /pas lancé/);

  const before = received.length;
  assert.match((await call('run', { cmd: 'kick Bob' })).text, /garde-fou/);
  assert.match((await call('console', { command: 'r_x 1;ban Bob' })).text, /garde-fou/);
  assert.strictEqual(received.length, before, 'une commande refusée est partie');

  const start = Date.now();
  assert.match((await call('run', { cmd: 'hang' })).text, /pas de réponse/);
  assert.ok(Math.abs(Date.now() - start - 15000) < 1500, 'timeout de 15 s');

  servers.push(await fakeGame(103, 'client'));
  assert.match((await call('run', { cmd: 'game' })).text, /précise pid/);
  servers[0].close(); servers[2].close();
  assert.match((await call('run', { cmd: 'game' })).text, /aucun jeu client/);
  servers[1].close();
  assert.match((await call('run', { cmd: 'game' })).text, /aucun jeu sandbox/);

  assert.ok((await call('tail_log', { which: 'nope' })).isError);
  child.stdin.end();
  console.log('tous les tests passent');
  process.exit(0);
})().catch((e) => { console.error(e); process.exit(1); });
