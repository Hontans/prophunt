# hunt-sandbox : connecteur MCP pour Hunt Sandbox

`server.js` permet à Claude d'envoyer des commandes à un jeu ou à un serveur sandbox en cours, et de lire les journaux, sans souris ni capture d'écran. Il ne demande que Node (testé avec la v26.13.0), sans installation npm.

## Installation

Fichier de configuration de Claude Desktop sur ce PC :

```
C:\Users\honta\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\claude_desktop_config.json
```

Il contient déjà `mcpServers` avec `davinci-resolve`. Ajouter l'entrée `hunt-sandbox` à côté, sans toucher au reste du fichier :

```json
{
  "mcpServers": {
    "hunt-sandbox": {
      "command": "node",
      "args": ["F:\\games\\huntModedSwap\\prophunt\\tools\\hunt-mcp\\server.js"]
    }
  }
}
```

Dans le fichier existant, cela revient à coller ceci juste après `"mcpServers": {` (la virgule finale est nécessaire, car `davinci-resolve` suit) :

```json
    "hunt-sandbox": {
      "command": "node",
      "args": ["F:\\games\\huntModedSwap\\prophunt\\tools\\hunt-mcp\\server.js"]
    },
```

Faire une copie du fichier avant, puis quitter complètement Claude Desktop et le relancer. Cela coupe les sessions Claude en cours sur ce PC.

## Outils

| Outil | Arguments | Effet |
|---|---|---|
| `games` | | Jeux en cours : pid, pipe, rôle |
| `run` | `cmd`, `pid?` | Envoie une commande et renvoie la réponse |
| `help` | `pid?` | Commandes acceptées par le jeu |
| `states` | `pid?` | États Schematyc du chasseur local |
| `inspect` | `object`, `pid?` | Détail d'un objet (`editor inspect`) ; les identifiants viennent de `run` avec `editor objects` |
| `apply_script` | `doc`, `mode`, `includers?`, `pid?` | Recompile un document enregistré (`editor apply`) : `live` tout de suite, `restart` au prochain chargement de niveau |
| `console` | `command`, `pid?` | Commande de la console du moteur |
| `where` | `player?`, `pid?` | Position d'un joueur (nom ou `#canal`) |
| `tail_log` | `which`, `lines?` | Fin d'un journal : `client`, `server`, `launcher`, `game_client`, `game_server` (100 lignes par défaut, 2000 au plus) |

Sans `pid`, la commande va au seul jeu qui n'est pas un serveur dédié. S'il n'y en a aucun ou plusieurs, l'outil renvoie une erreur avec la liste. Pour viser le serveur, il faut donner son `pid`.

Délai maximal : 15 s. Si le jeu ne répond pas à temps, la commande a pu être exécutée quand même.

## Garde-fou

`kick`, `kickid`, `ban`, `unban`, `bans <...>`, `comms ban/unban` et `stall` sont refusés avant l'envoi, y compris à travers `console`, `line` ou `typed`. `ban_remove`, l'équivalent console de `unban`, l'est aussi. `bans` et `comms` seuls (lecture) passent.

Limites : les autres commandes qui touchent les joueurs passent (`drop`, `stop`, `kill`, `map`, `mission`, `match end`...), et le contenu d'un fichier lancé par `console exec` n'est pas contrôlé.

## Protocole du pipe

Constaté le 20/12/2026 sur un jeu client et un serveur dédié :

- Nom : `\\.\pipe\hunt_sandbox_session_<pid>`, un par processus `HuntGame.exe`.
- Une requête par connexion : du texte UTF-8, en un seul message. Le saut de ligne final est facultatif (LF et CRLF acceptés).
- Une réponse en un seul message, 64 Ko au plus, puis le jeu ferme la connexion.
- Première ligne : `ok`, puis le résultat. En cas d'échec : `error: ...`.
- Les noms de commandes sont sensibles à la casse (`role` marche, `ROLE` non).
- Rôles constatés : `offline` et `dedicated`.

Les réponses complètes de `help` sont dans `help_client.txt` et `help_server.txt`.

## Tests

```powershell
node F:\games\huntModedSwap\prophunt\tools\hunt-mcp\test.js
```

Le test utilise de faux jeux sur des pipes d'un autre nom et n'envoie rien au vrai jeu. Il dure environ 15 s, à cause du test du délai maximal.

## Fenêtre du serveur dédié (ajout du 20/12)

`server_gui` (ou `run` avec `gui <requête>`) pilote `launcher\hunt_sandbox_server.exe` par son test pipe :

- `open` : ouvre la fenêtre avec `--test-pipe` (aucune autre fenêtre du serveur ne doit être ouverte, sinon la fermer d'abord) ;
- `status`, `rows`, `players`, `match`, `voice`, `chat [n]`, `console [n]`, `input` : lecture ;
- `do <intent>` : appuie sur un bouton (start, stop... : `status` liste ceux qui sont possibles).

Une fois le serveur démarré, il a son propre control pipe : `games` le montre avec le rôle `dedicated`, et les autres outils le visent avec `pid`.
Kick, ban et unban restent refusés. Ancienne version : `server.js.v1_before_gui`.
