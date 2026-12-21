'use strict';
// Serveur MCP (stdio, sans dépendance npm) pour piloter Hunt Sandbox par son « control pipe ».
// Protocole du pipe : une requête UTF-8 par connexion, une réponse texte, puis le jeu ferme.
// stdout est réservé au JSON-RPC : tout diagnostic va sur stderr.

const fs = require('fs');
const net = require('net');
const path = require('path');

const PIPE_DIR = '\\\\.\\pipe\\';
// Surchargeable uniquement pour les tests (faux jeu).
const PIPE_PREFIX = process.env.HUNT_MCP_PIPE_PREFIX || 'hunt_sandbox_session_';
const LAUNCHER_DIR = path.resolve(__dirname, '..', '..', 'launcher');
const INSTALL_DIR = path.join(LAUNCHER_DIR, 'sandbox_install');

const RUN_TIMEOUT_MS = 15000;
const ROLE_TIMEOUT_MS = 3000;
const MAX_LOG_LINES = 2000;
const MAX_LOG_BYTES = 512 * 1024;

const LOGS = {
  client: path.join(INSTALL_DIR, 'USER', 'sandbox.log'),
  server: path.join(INSTALL_DIR, 'USER_server', 'sandbox.log'),
  launcher: path.join(LAUNCHER_DIR, 'launcher.log'),
  game_client: path.join(INSTALL_DIR, 'USER', 'Game.log'),
  game_server: path.join(INSTALL_DIR, 'USER_server', 'Game.log'),
};

// ---------------------------------------------------------------- garde-fou

// ban_remove est l'équivalent console de unban.
const BLOCKED = new Set(['kick', 'kickid', 'ban', 'unban', 'ban_remove', 'stall']);
// Commandes qui exécutent une autre ligne : on contrôle aussi ce qu'elles contiennent.
const WRAPPERS = new Set(['console', 'line', 'typed']);

function refusal(what) {
  return new Error(
    `refusé par le garde-fou : « ${what} » agit sur les autres joueurs ou coupe leur connexion. ` +
    "Rien n'a été envoyé au jeu. Demande à l'utilisateur de le faire lui-même."
  );
}

function checkCommand(cmd) {
  if (typeof cmd !== 'string' || !cmd.trim()) throw new Error('commande vide');
  if (/[\x00-\x1f\x7f]/.test(cmd.trim())) {
    throw new Error('une seule ligne par commande, sans caractère de contrôle');
  }
  checkLine(cmd.trim(), false);
  return cmd.trim();
}

function checkLine(line, isConsole) {
  // La console du moteur accepte plusieurs commandes séparées par « ; ».
  for (const part of isConsole ? line.split(';') : [line]) {
    const words = part.toLowerCase().split(/[\s"'=]+/).map((w) => w.replace(/^[^a-z0-9_]+/, '')).filter(Boolean);
    const [first, second] = words;
    if (!first) continue;
    if (BLOCKED.has(first)) throw refusal(first);
    if (first === 'bans' && second) throw refusal('bans ' + second);
    if (first === 'comms' && second && second !== 'list') throw refusal('comms ' + second);
    if (WRAPPERS.has(first)) {
      checkLine(part.trim().replace(/^\S+\s*/, ''), true);
    }
  }
}

// --------------------------------------------------------------------- pipe

function listPids() {
  return fs.readdirSync(PIPE_DIR)
    .filter((n) => n.startsWith(PIPE_PREFIX) && /^\d+$/.test(n.slice(PIPE_PREFIX.length)))
    .map((n) => Number(n.slice(PIPE_PREFIX.length)))
    .sort((a, b) => a - b);
}

function send(pid, text, timeoutMs = RUN_TIMEOUT_MS) {
  return new Promise((resolve, reject) => {
    const chunks = [];
    let sent = false;
    let settled = false;
    const socket = net.connect(PIPE_DIR + PIPE_PREFIX + pid);

    const finish = (err) => {
      if (settled) return;
      settled = true;
      clearTimeout(timer);
      socket.destroy();
      if (err) reject(err);
      else resolve(Buffer.concat(chunks).toString('utf8'));
    };
    const timer = setTimeout(() => {
      finish(new Error(sent
        ? `pas de réponse du jeu ${pid} en ${timeoutMs / 1000} s. La commande a peut-être été exécutée : vérifie avant de la renvoyer.`
        : `le pipe du jeu ${pid} est resté occupé ${timeoutMs / 1000} s ; rien n'a été envoyé.`));
    }, timeoutMs);

    socket.on('connect', () => {
      sent = true;
      socket.write(Buffer.from(text, 'utf8'));
    });
    socket.on('data', (c) => chunks.push(c));
    socket.on('end', () => finish(chunks.length ? null : new Error(`le jeu ${pid} a fermé le pipe sans répondre`)));
    socket.on('close', () => finish(chunks.length ? null : new Error(`le jeu ${pid} a fermé le pipe sans répondre`)));
    socket.on('error', (e) => {
      // Le jeu déconnecte le pipe après sa réponse : une erreur après des données est une fin normale.
      if (chunks.length) finish(null);
      else if (e.code === 'ENOENT') finish(new Error(`aucun pipe pour le pid ${pid} : ce jeu n'est pas lancé (voir l'outil games)`));
      else finish(new Error(`pipe du jeu ${pid} : ${e.message}`));
    });
  });
}

async function listGames() {
  return Promise.all(listPids().map(async (pid) => {
    const game = { pid, pipe: PIPE_DIR + PIPE_PREFIX + pid, role: null };
    try {
      const reply = await send(pid, 'role', ROLE_TIMEOUT_MS);
      const [status, role] = reply.split(/\r?\n/);
      if (status === 'ok' && role) game.role = role.trim();
      else game.error = reply.trim();
    } catch (e) {
      game.error = e.message;
    }
    return game;
  }));
}

async function resolvePid(pid) {
  if (pid !== undefined && pid !== null) {
    if (!Number.isInteger(pid) || pid <= 0) throw new Error('pid doit être un entier positif');
    return pid;
  }
  const games = await listGames();
  if (!games.length) throw new Error('aucun jeu sandbox en cours');
  const describe = () => games.map((g) => `${g.pid} (${g.role || 'rôle inconnu : ' + g.error})`).join(', ');
  // Un jeu au rôle inconnu pourrait être le client : on ne devine pas.
  const clients = games.filter((g) => g.role !== 'dedicated');
  if (clients.length === 1 && clients[0].role) return clients[0].pid;
  if (!clients.length) throw new Error(`aucun jeu client en cours, seulement : ${describe()}. Précise pid pour viser le serveur.`);
  throw new Error(`impossible de choisir le jeu, précise pid. En cours : ${describe()}`);
}

async function run(cmd, pid) {
  const line = checkCommand(cmd);
  // « gui ... » : la fenêtre du serveur dédié (hunt_sandbox_server.exe), pas un jeu.
  if (/^gui(\s|$)/i.test(line)) return gui(line.replace(/^gui\s*/i, '') || 'status');
  return send(await resolvePid(pid), line);
}

// ------------------------------------------------------- fenêtre du serveur
// hunt_sandbox_server.exe (la fenêtre qui démarre/arrête le serveur dédié) ouvre un « test pipe »
// quand on la lance avec --test-pipe : status, rows, players, chat [n], bans, match, voice,
// console [n], input, do <intent>. On l'ouvre nous-mêmes pour pouvoir la piloter.

const { spawn } = require('child_process');
const SERVER_GUI_EXE = path.join(LAUNCHER_DIR, 'hunt_sandbox_server.exe');
const SERVER_GUI_LOG = path.join(LAUNCHER_DIR, 'hunt_sandbox_server.log');
const GUI_PIPE_RE = /test pipe (\\\\\.\\pipe\\\S+)/;

function guiPipeFromLog() {
  let text;
  try { text = fs.readFileSync(SERVER_GUI_LOG, 'utf8'); } catch { return null; }
  const lines = text.split(/\r?\n/);
  // Dernier démarrage de la fenêtre, puis la ligne « test pipe ... » qui suit.
  let start = -1;
  for (let i = lines.length - 1; i >= 0; i--) if (/server GUI: started$/.test(lines[i])) { start = i; break; }
  if (start < 0) return null;
  for (let i = start; i < lines.length; i++) {
    const m = GUI_PIPE_RE.exec(lines[i]);
    if (m) return m[1];
    if (/server GUI: closed$/.test(lines[i])) return null;
  }
  return null;
}

function guiPipeExists(name) {
  if (!name) return false;
  try { return fs.readdirSync(PIPE_DIR).includes(name.slice(PIPE_DIR.length)); } catch { return false; }
}

function sendPipe(full, text, timeoutMs = RUN_TIMEOUT_MS) {
  return new Promise((resolve, reject) => {
    const chunks = [];
    let settled = false;
    const socket = net.connect(full);
    const finish = (err) => {
      if (settled) return;
      settled = true;
      clearTimeout(timer);
      socket.destroy();
      if (err) reject(err); else resolve(Buffer.concat(chunks).toString('utf8'));
    };
    const timer = setTimeout(() => finish(new Error(`pas de réponse de la fenêtre du serveur en ${timeoutMs / 1000} s`)), timeoutMs);
    socket.on('connect', () => socket.write(Buffer.from(text, 'utf8')));
    socket.on('data', (c) => chunks.push(c));
    socket.on('end', () => finish(chunks.length ? null : new Error('la fenêtre du serveur a fermé le pipe sans répondre')));
    socket.on('close', () => finish(chunks.length ? null : new Error('la fenêtre du serveur a fermé le pipe sans répondre')));
    socket.on('error', (e) => (chunks.length ? finish(null) : finish(new Error(`pipe de la fenêtre du serveur : ${e.message}`))));
  });
}

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function guiOpen() {
  const known = guiPipeFromLog();
  if (guiPipeExists(known)) return `ok\nla fenêtre du serveur tourne déjà avec son test pipe ${known}`;
  const before = fs.existsSync(SERVER_GUI_LOG) ? fs.statSync(SERVER_GUI_LOG).size : 0;
  const child = spawn(SERVER_GUI_EXE, ['--test-pipe'], { cwd: LAUNCHER_DIR, detached: true, stdio: 'ignore', windowsHide: false });
  child.unref();
  for (let i = 0; i < 40; i++) {
    await sleep(250);
    const name = guiPipeFromLog();
    if (guiPipeExists(name)) return `ok\nfenêtre du serveur ouverte (pid ${child.pid}), test pipe ${name}`;
  }
  let tail = '';
  try { tail = fs.readFileSync(SERVER_GUI_LOG, 'utf8').slice(before).trim(); } catch {}
  return 'error: la fenêtre du serveur n\'a pas ouvert de test pipe en 10 s. ' +
    "Si une fenêtre du serveur était déjà ouverte sans pipe, il faut la fermer d'abord (sans arrêter de partie en cours).\n" + tail;
}

const GUI_BLOCKED = /\b(kick|ban|unban|bans?\s+\S)/i;

async function gui(line) {
  const l = line.trim();
  if (/^open$/i.test(l)) return guiOpen();
  if (GUI_BLOCKED.test(l)) throw refusal(l);
  const name = guiPipeFromLog();
  if (!guiPipeExists(name)) throw new Error("la fenêtre du serveur n'a pas de test pipe ouvert : lance d'abord « gui open » (la fenêtre doit avoir été ouverte par le connecteur)");
  return sendPipe(name, l);
}

// --------------------------------------------------------------------- logs

function tailLog(which, lines = 100) {
  if (!Object.hasOwn(LOGS, which)) throw new Error(`which doit valoir : ${Object.keys(LOGS).join(', ')}`);
  if (!Number.isInteger(lines) || lines < 1) throw new Error('lines doit être un entier positif');
  const file = LOGS[which];
  let fd;
  try {
    fd = fs.openSync(file, 'r');
  } catch (e) {
    throw new Error(e.code === 'ENOENT' ? `journal introuvable : ${file}` : e.message);
  }
  try {
    const { size } = fs.fstatSync(fd);
    const length = Math.min(size, MAX_LOG_BYTES);
    const buffer = Buffer.alloc(length);
    const read = fs.readSync(fd, buffer, 0, length, size - length);
    const all = buffer.toString('utf8', 0, read).split(/\r?\n/);
    if (all[all.length - 1] === '') all.pop();
    if (size > length) all.shift(); // première ligne coupée
    return `${file}\n${all.slice(-Math.min(lines, MAX_LOG_LINES)).join('\n')}`;
  } finally {
    fs.closeSync(fd);
  }
}

// ------------------------------------------------------------------- outils

function token(value, name) {
  if (typeof value !== 'string' || !value.trim()) throw new Error(`${name} est obligatoire`);
  if (/\s/.test(value.trim())) throw new Error(`${name} ne doit pas contenir d'espace`);
  return value.trim();
}

const PID = { type: 'integer', description: 'pid du jeu visé (voir games). Par défaut : le seul jeu client en cours.' };
const schema = (properties, required = []) => ({ type: 'object', properties, required, additionalProperties: false });

const TOOLS = [
  {
    name: 'games',
    description: 'Liste les jeux et serveurs Hunt Sandbox en cours : pid, pipe et rôle (offline, client, dedicated...). Lecture seule.',
    inputSchema: schema({}),
    annotations: { readOnlyHint: true },
    call: async () => {
      const games = await listGames();
      return games.length ? JSON.stringify(games, null, 2) : 'aucun jeu sandbox en cours';
    },
  },
  {
    name: 'run',
    description: 'Envoie une ligne au control pipe du jeu et renvoie sa réponse. Voir help pour les commandes (en minuscules). ' +
      "Beaucoup changent l'état de la partie. Refusés : kick, kickid, ban, unban, bans <...>, comms ban/unban, stall.",
    inputSchema: schema({ cmd: { type: 'string', description: 'Commande, par exemple : game' }, pid: PID }, ['cmd']),
    annotations: { readOnlyHint: false, destructiveHint: true },
    call: (a) => run(a.cmd, a.pid),
  },
  {
    name: 'help',
    description: 'Liste les commandes acceptées par le jeu visé. Lecture seule.',
    inputSchema: schema({ pid: PID }),
    annotations: { readOnlyHint: true },
    call: (a) => run('help', a.pid),
  },
  {
    name: 'states',
    description: "Machines à états Schematyc et états du chasseur local. Lecture seule.",
    inputSchema: schema({ pid: PID }),
    annotations: { readOnlyHint: true },
    call: (a) => run('states', a.pid),
  },
  {
    name: 'inspect',
    description: "Détail d'un objet Schematyc : machines, variables, timers, actions en cours, enfants. " +
      'Les identifiants viennent de run « editor objects ». Lecture seule.',
    inputSchema: schema({ object: { type: ['string', 'integer'], description: "Identifiant de l'objet, par exemple 11011" }, pid: PID }, ['object']),
    annotations: { readOnlyHint: true },
    call: (a) => run(`editor inspect ${token(String(a.object ?? ''), 'object')}`, a.pid),
  },
  {
    name: 'apply_script',
    description: 'Fait relire et recompiler par le jeu un document Schematyc déjà enregistré sur le disque. ' +
      'live : appliqué tout de suite aux objets existants ; restart : appliqué au prochain chargement de niveau. ' +
      'Marche sur un jeu offline ou un serveur dédié.',
    inputSchema: schema({
      doc: { type: 'string', description: 'Chemin de jeu, par exemple libs/schematyc/docs/entities/schemas/hunters/hunters.xml' },
      mode: { type: 'string', enum: ['live', 'restart'] },
      includers: { type: 'array', items: { type: 'string' }, description: 'Documents qui incluent doc, à recompiler avec lui' },
      pid: PID,
    }, ['doc', 'mode']),
    annotations: { readOnlyHint: false, destructiveHint: true },
    call: async (a) => {
      if (a.mode !== 'live' && a.mode !== 'restart') throw new Error('mode doit valoir live ou restart');
      if (a.includers !== undefined && !Array.isArray(a.includers)) throw new Error('includers doit être une liste');
      const docs = [token(a.doc, 'doc'), ...(a.includers || []).map((d) => token(d, 'includers'))].map((d) => d.replace(/\\/g, '/'));
      const line = ['editor apply', docs[0], a.mode, ...docs.slice(1)].join(' ');
      if (a.mode !== 'restart' || !a.pid) return run(line, a.pid);
      // Demande de sylvain (20/12) : sur le serveur dédié, un apply restart déconnecte d'abord les joueurs.
      // Sinon leur jeu, resté sur l'ancienne version, charge en boucle quand la map revient.
      // Ils relancent ensuite par le launcher pour récupérer le nouveau contenu.
      const role = (await send(a.pid, 'role', ROLE_TIMEOUT_MS)).split(/\r?\n/)[1]?.trim();
      if (role !== 'dedicated') return run(line, a.pid);
      const kicked = [];
      for (const row of (await send(a.pid, 'players')).split(/\r?\n/).slice(1)) {
        const [channel, name] = row.split('\t');
        if (!/^\d+$/.test(channel || '')) continue;
        await send(a.pid, `kick #${channel}`);
        kicked.push(name || '#' + channel);
      }
      const reply = await run(line, a.pid);
      return reply + `\njoueurs déconnectés avant le rechargement : ${kicked.length ? kicked.join(', ') : 'aucun'}`;
    },
  },
  {
    name: 'console',
    description: "Exécute une commande de la console du moteur. Sa sortie détaillée va souvent dans Game.log (tail_log game_client). Même garde-fou que run.",
    inputSchema: schema({ command: { type: 'string' }, pid: PID }, ['command']),
    annotations: { readOnlyHint: false, destructiveHint: true },
    call: (a) => {
      if (typeof a.command !== 'string' || !a.command.trim()) throw new Error('command est obligatoire');
      return run(`console ${a.command.trim()}`, a.pid);
    },
  },
  {
    name: 'where',
    description: "Position et cap du chasseur d'un joueur. player : son nom ou #<canal>. Sans player, la commande part telle quelle et le jeu peut répondre par son usage. Lecture seule.",
    inputSchema: schema({ player: { type: 'string' }, pid: PID }),
    annotations: { readOnlyHint: true },
    call: (a) => run(a.player ? `where ${a.player}` : 'where', a.pid),
  },
  {
    name: 'server_gui',
    description: "Pilote la fenêtre du serveur dédié (hunt_sandbox_server.exe). « open » l'ouvre avec son test pipe " +
      "(il faut qu'aucune autre fenêtre du serveur ne soit ouverte). Puis : status (état, boutons possibles), rows, players, " +
      "match, voice, chat [n], console [n], input, do <intent> (par exemple les boutons que status liste). " +
      "Aussi possible par run avec « gui <requête> ». Refusés : kick, ban, unban.",
    inputSchema: schema({ request: { type: 'string', description: 'open, status, do <intent>...' } }, ['request']),
    annotations: { readOnlyHint: false, destructiveHint: true },
    call: (a) => gui(checkCommand(a.request)),
  },
  {
    name: 'tail_log',
    description: "Fin d'un journal : client et server (sandbox.log), game_client et game_server (Game.log), launcher. Lecture seule.",
    inputSchema: schema({
      which: { type: 'string', enum: Object.keys(LOGS) },
      lines: { type: 'integer', minimum: 1, maximum: MAX_LOG_LINES, default: 100 },
    }, ['which']),
    annotations: { readOnlyHint: true },
    call: async (a) => tailLog(a.which, a.lines ?? 100),
  },
];

// ----------------------------------------------------------------- JSON-RPC

async function callTool(params) {
  const tool = TOOLS.find((t) => t.name === params?.name);
  if (!tool) throw Object.assign(new Error(`outil inconnu : ${params?.name}`), { code: -32602 });
  try {
    const text = await tool.call(params.arguments || {});
    return { content: [{ type: 'text', text }], isError: /^error\b/.test(text) };
  } catch (e) {
    return { content: [{ type: 'text', text: `Erreur : ${e.message}` }], isError: true };
  }
}

async function handle(msg) {
  switch (msg.method) {
    case 'initialize':
      return {
        protocolVersion: msg.params?.protocolVersion || '2025-06-18',
        capabilities: { tools: {} },
        serverInfo: { name: 'hunt-sandbox', version: '1.0.0' },
      };
    case 'ping':
      return {};
    case 'tools/list':
      return { tools: TOOLS.map(({ call, ...tool }) => tool) };
    case 'tools/call':
      return callTool(msg.params);
    default:
      throw Object.assign(new Error(`méthode inconnue : ${msg.method}`), { code: -32601 });
  }
}

function write(msg) {
  process.stdout.write(JSON.stringify({ jsonrpc: '2.0', ...msg }) + '\n');
}

async function onLine(line) {
  if (!line.trim()) return;
  let msg;
  try {
    msg = JSON.parse(line);
  } catch {
    write({ id: null, error: { code: -32700, message: 'JSON invalide' } });
    return;
  }
  if (!msg || typeof msg !== 'object' || Array.isArray(msg)) {
    write({ id: null, error: { code: -32600, message: 'requête invalide' } });
    return;
  }
  // Notification (notifications/initialized...) ou réponse : rien à renvoyer.
  if (msg.id === undefined || typeof msg.method !== 'string') return;
  try {
    write({ id: msg.id, result: await handle(msg) });
  } catch (e) {
    write({ id: msg.id, error: { code: e.code || -32603, message: e.message } });
  }
}

function main() {
  let pending = '';
  process.stdin.setEncoding('utf8');
  process.stdin.on('data', (chunk) => {
    pending += chunk;
    const lines = pending.split('\n');
    pending = lines.pop();
    for (const line of lines) onLine(line);
  });
  process.stdin.on('end', () => onLine(pending));
}

if (require.main === module) main();
else module.exports = { checkCommand, send, resolvePid, listGames, tailLog, gui, guiPipeFromLog };
