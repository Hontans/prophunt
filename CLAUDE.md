# Prop-hunt (Hunt Sandbox)

Réponses en français, quelques lignes. Lire seulement le nécessaire : `graphify query "<question>"` ou `graphify section "<titre>"` avant d'ouvrir un fichier. Ne jamais lire un hunters.xml en entier (8,7 Mo).

## État (22/12/2026)
- En service : `launcher/sandbox_install/editor/libs/schematyc/docs/entities/schemas/hunters/hunters.xml` = `notes/staging/hunters.xml.step16b_hunter_card` (step14g + step15 carte retour + step16 rôles). Repli : step14g.
- Props : `prophunt_prop.xml.v23_interaction_hider` (v21 + step16_props_hider_only + step17_props_interaction_hider), interface `v3_props15` (15 objets). Lueur, F et transformation seulement si le joueur a des Decoys. Repli : v21_glow_bright.
- Rôles : machine Server_PropRole `7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d3a00` (Choice 3a10, Hunter 3a11, Hider 3a12 ; signaux 3a21 hunter, 3a22 objet, 3a23 choix). The Sun = hunter, The Moon = objet, The World = rechoisir (hunter et objet).
- Équipement imposé par `tools/patches/loadouts.js` (lancé par `lancer_pose_objets.bat`, log `notes/loadouts.log`) ; balles infinies `g_unlimitedAmmo 1`.
- Objets dans la map : `editor/levels/civilwar/level_edits.json` (offline seulement). Serveur dédié : `lancer_pose_objets.bat`.
- Journal complet : `notes/PLAN_prophunt.md`.

## Pièges
- Ne travailler que dans ce dossier. Jamais le sandbox d'origine ni le jeu Steam.
- Ne jamais remplacer hunters.xml pendant qu'une partie tourne (MCP hunt-sandbox `games`).
- Le MCP ne pilote qu'une fenêtre serveur ouverte par `server_gui open`.
- Dégâts et affichage vus par le tireur : machine `local`, pas `server`.
- Fonctions Geometry sans effet, seules les actions marchent (ShowGeometry).
- `editor apply ... live` refuse si le nombre d'actions change : `restart`.
- Set Int32 : `<Value value="60"/>`.
- Toute nouvelle version de hunters.xml garde le taunt (step6) et le message serveur (step12 nodraw + step13).

## Tester
`editor apply <doc> restart` sur le serveur ; `signal <joueur> 7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d2e10` (déguisé), `...2e11` (humain), `...3010`-`...` (formes) ; `inspect` pour les valeurs. Vue externe : `leveleditor open`, `cam x y z cap pitch`, `close`.

## Versionner
Après chaque étape : mettre à jour ce fichier, `graphify update .`, commit. Les hunters.xml ne sont pas versionnés (fichiers du jeu) : on versionne les scripts `tools/patches` qui les reconstruisent.
