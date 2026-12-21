# Mode prop-hunt pour Hunt Sandbox : plan de travail

Dossier de travail : `F:\games\huntModedSwap\prophunt\`
- `launcher\` : copie du dossier du launcher (Bureau), logs exclus. Seule modification : `hunt_sandbox_launcher.json` pointe vers `F:\games\huntModedSwap\prophunt\sandbox_install`.
- `notes\` : ce plan.
- `sandbox_install\` : sera créé par le launcher copié au premier lancement.

Le sandbox actuel (`F:\games\huntModedSwap\sandbox_install`), le dossier du Bureau et le jeu Steam ne sont jamais modifiés.

## Règles du mode (validées)
- Maps : compounds du FFA (banish_mode). Il y en a 13 sur 4 maps dans `spawns.json` (cemetery, civilwar, colorado, creek).
- 1 chasseur armé contre N cacheurs.
- Le cacheur s'approche d'un objet « prop » placé exprès (15 à 20 par compound), interagit avec lui et se transforme en cet objet.
- Vue à la première personne uniquement.
- Gadgets des cacheurs : Choke Bombs (n° 324, font tousser) et Decoys (n° 30, font du bruit).
- Toutes les 60 s, chaque cacheur émet un son de type « touché par une balle » (indice de position).
- Un cacheur trouvé (tué) devient spectateur, sans respawn.

## Étape 0 : installer le sandbox prop-hunt (toi, environ 5 min)
1. Lancer `F:\games\huntModedSwap\prophunt\launcher\hunt_sandbox_launcher.exe`.
2. Vérifier dans ses réglages que le dossier sandbox est bien `...\prophunt\sandbox_install`, et pas l'ancien.
3. Installer, puis activer **Debug features** (réglages du launcher). Sans cette option, l'éditeur ne peut rien appliquer.

## Étape 1 : test décisif, la transformation (environ 30 min)
Ce test dit si le cœur du mode est faisable.
1. Lancer une partie offline avec debug activé, puis ouvrir `hunt_sandbox_editor.exe`.
2. Dans **Objects**, sélectionner son propre chasseur (« Selects the object under the crosshair » ou recherche « Hunter »), puis ouvrir ses documents Schematyc.
3. Noter (capture d'écran pour moi) :
   - le nom de sa classe et de son document ;
   - la liste de ses **composants** (chercher Mesh, Geometry, Render, Character, Visibility, Attachment) ;
   - dans « Add a node », les fonctions disponibles qui contiennent Hide, Visible, Mesh, Attach, Audio, PlaySound, Timer.
4. Dans le **level editor**, sur un compound FFA : sélectionner un objet du décor (tonneau, caisse) et noter s'il s'agit d'une entité ou d'un simple mesh (« Meshes of this level: placing one copies a brush »).

Résultat :
- **Le chasseur a un composant mesh/visibilité utilisable** : transformation faisable, on passe à l'étape 2.
- **Non** : solution de repli « Hide & Seek ». Le cacheur devient invisible ou accroupi près d'un prop identique posé à côté, ou on cache le modèle sans afficher d'objet. À rediscuter.

## Étape 2 : construire le mode (dans le nouveau sandbox uniquement)
1. Créer un document Schematyc `PropHunt_Prop` (classe d'entité) : mesh d'un objet du jeu et interaction « Utiliser ». Au déclenchement, il envoie un signal au chasseur qui l'utilise.
2. Ajouter à la classe du chasseur (copie modifiée dans `editor\`) : réception du signal → cacher le modèle humain, afficher le mesh choisi.
3. Ajouter un minuteur de 60 s qui joue le son de blessure.
4. Placer 15 à 20 `PropHunt_Prop` par compound avec le level editor.
5. Vérifier les dégâts : tirer sur un cacheur transformé doit le toucher. C'est le point à surveiller, car sa hitbox reste humaine.

## Étape 3 : règles de partie (config)
Pistes, à valider en test :
- `gamemodes.json` (copie dans `prophunt\launcher\sandbox_data\`) : `respawn_delay` très élevé et `kill_limit` très élevé pour éviter le respawn et la fin de partie au score ; `ai: false` ; `match_minutes` à 5–8.
- Les cacheurs n'ont pas d'arme : loadout « cacheur » avec seulement Choke Bombs et Decoys. La liste de bannis du serveur s'applique à tout le monde, donc c'est une règle entre joueurs au début, puis un script plus tard.
- Mode spectateur à la mort : le sandbox le fait déjà après une extraction. Pour une mort, c'est à scripter ou à tester.

## Risques connus
- La transformation dépend du code C++ du jeu, que l'on ne peut pas modifier.
- La hitbox reste celle d'un humain : un tir sur un petit objet peut rater le joueur, ou un tir à côté peut le toucher.
- Chaque mise à jour de Hunt peut casser le sandbox, et donc le mode, jusqu'à ce que l'auteur du sandbox le mette à jour.
- Tout le monde doit avoir la même version du sandbox et posséder le jeu sur Steam. Le serveur envoie le contenu modifié aux joueurs.

## Journal des tests (20/12/2026)
- Test A (réussi) : composant **Geometry** ajouté à la classe `HunterBasic` (hunters.xml de la copie prophunt), avec une entrée dans `geometries` (tonneau `objects/props/furniture/wooden_barrel_salt_filled/wooden_barrel_salt_filled_b.cgf`). Le tonneau apparaît aux pieds de tous les chasseurs. L'éditeur ne sait pas remplir ce conteneur : on l'édite à la main dans le XML, puis File > Reload documents.
- Test B (réussi sur le vrai joueur) : action **ShowGameCharacter** (show=false, délais Immediate) sur le composant `GameCharacter`, placée dans l'état `Systems/Health/StateMachines/Server_Health/Life`. Placée à la racine de la classe, elle ne faisait rien. Résultat : vu de l'extérieur (caméra de l'éditeur), le corps du joueur disparaît et il ne reste que le tonneau. Les bras et l'arme en 1re personne restent visibles pour le joueur lui-même, ce qu'on veut.
- Les mannequins du stand de tir gardent leur corps : ce ne sont pas de vrais joueurs. Il faudra vérifier avec un 2e joueur que le corps est bien caché vu par les autres.
- Sauvegardes : `notes\backups\hunters.xml.step1` (avant les éditions XML), `hunters.xml.step2a` (avant le déplacement de l'action dans l'état Life).
- Suite : rendre la transformation **par joueur** (signal reçu en interagissant avec un objet `PropHunt_Prop`), au lieu de l'appliquer à tous les chasseurs.
- Test C (avec le pote) : avec ShowGameCharacter, le corps n'était caché qu'après une 1re mort, puis la caméra restait figée dans la pose de la mort (personnage caché = squelette plus animé). Les armes restent visibles.
- Correctif préparé : l'action est remplacée par **SetGlobalCharacterMaterial** avec le matériau `objects/default/collision/collision_proxy_players.mtl`, celui du mode cinématique des devs (Debug/Local_CinematicMode). Elle est toujours dans l'état Server_Health/Life. Sauvegarde : `hunters.xml.step2b`. À tester.

## Étape 3 : transformation par joueur (préparée le 20/12/2026, pas encore en service)
Fichier prêt : `notes\staging\hunters.xml.step3`, produit par `tools\patches\step3_per_player.py` à partir de `notes\backups\hunters.xml.step2c` (= le hunters.xml en service à 14 h 28). Le fichier en service n'a pas été touché, car une partie tournait sur le serveur.
- Nouvelle machine d'états **serveur** `HunterBasic/Systems/PropHunt/StateMachines/Server_PropHunt`, sur le modèle de `Server_CinematicMode` : états `Human` (départ) et `Disguised`.
- Deux signaux sans entrée, dans `HunterBasic/Signals/PropHunt` :
  - `PropHunt_Disguise` = `7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d2e10` (Human → Disguised)
  - `PropHunt_Undisguise` = `7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d2e11` (Disguised → Human)
- `Human` : `PropHunt_HideProp` (ShowGeometry « prop », show=false).
- `Disguised` : `PropHunt_ShowProp` (ShowGeometry show=true), `PropHunt_SetGeometry` (tonneau) et `PropHunt_InvisibleBody` (SetGlobalCharacterMaterial collision_proxy_players.mtl), ces deux dernières déplacées depuis la racine et depuis Server_Health/Life.
- On n'a pas copié le mode cinématique tel quel : son état Enabled rend aussi invulnérable (DamageHandlingModifier ×0) et change de faction.

Mise en service (partie terminée) : copier `notes\staging\hunters.xml.step3` sur `launcher\sandbox_install\editor\libs\schematyc\docs\entities\schemas\hunters\hunters.xml`, puis `editor apply libs/schematyc/docs/entities/schemas/hunters/hunters.xml restart` sur le serveur (ou relancer le serveur), et relancer la mission.

Test : dans la console du serveur, `signal player <nom> 7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d2e10`. Attendu : seul ce joueur devient tonneau et invisible, les autres restent humains. `...2e11` le rend humain.
À observer : bras en 1re personne du cacheur (sans doute cachés aussi), l'arme qui flotte, ce qui se passe après une mort, et si les dégâts passent toujours.
Retour arrière : recopier `notes\backups\hunters.xml.step2c`.
Suite : déclencher `PropHunt_Disguise` quand le cacheur interagit avec un objet prop placé sur la map, au lieu de la console.

## Armes visibles (test avec le pote, 20/12/2026 14 h 30)
Le corps invisible marche, mais on voit les armes en main. Ajout de `PropHunt_InvisibleWeapon` : action **SetWeaponMaterial** (composant Inventory) avec `collision_proxy_players.mtl`, guid `7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d2e42`. Script : `tools\patches\add_hide_weapon.py`.
- En service (`hunters.xml` = `notes\staging\hunters.xml.step2d`) : dans Server_Health/Life, donc pour tous les chasseurs comme le corps. Retour arrière : `notes\backups\hunters.xml.step2c`.
- Ajoutée aussi à l'état `Disguised` de `notes\staging\hunters.xml.step3`.
À vérifier : arme cachée vue par les autres, arme cachée aussi en 1re personne pour soi, et si une arme sortie ensuite est cachée aussi.

## Hitbox du tonneau (20/12/2026 14 h 50)
Problème : la hitbox reste le squelette humain. Tir dans le tonneau = parfois raté, tir au-dessus = headshot.
Pas de moyen trouvé de redimensionner la hitbox (le composant Geometry n'a pas de physique, les hitbox suivent le squelette).
Contournement : `PropHunt_BarrelDamage` (DamageHandlingModifier sur DamageHandler, guid `...2e43`, script `tools\patches\add_barrel_damage.py`) :
- tir sur leg_left / leg_right / legs / pelvis (zone du tonneau) : dégâts ×100, donc mort en un coup ;
- tir sur tout le reste (torse, bras, tête, au-dessus du tonneau) : dégâts ×0.
Ids des zones (BodySectionTypeId) : leg_left 2204, leg_right 2205, legs 2260, pelvis 1807976696, head 2199.
En service : `hunters.xml` = `notes\staging\hunters.xml.step2e` (dans Server_Health/Life, donc tout le monde). Appliqué au serveur en mode restart. Retour arrière : `notes\backups\hunters.xml.step2d`.
Limite : un tir dans le bord du tonneau, là où il n'y a pas de jambe, ne touche toujours rien.

## Hitbox à la forme de l'objet : piste « primitive de collision » (20/12/2026 15 h)
Le composant Physics du chasseur accepte des `additionalPrimitives` (sphère, cylindre, capsule ; pas de boîte), ajoutées à sa physique.
Idée : une ou plusieurs primitives qui reprennent la forme de l'objet (tonneau = cylindre, poutre = capsule couchée, caisse = sphères), touchables par les balles et comptées sur le joueur lui-même, sans entité séparée.
Test en service (`step2f`, script `tools\patches\hitbox_primitive_test.py`) : sphère r=0,4 centrée à 0,5 m, et nouvelle règle de dégâts : ×0 sur le haut du corps humain (tête, torse, bras, mains, cou), ×100 partout ailleurs (jambes, bassin, et la sphère si elle compte).
Appliqué au serveur en mode restart. Retour arrière : `notes\backups\hunters.xml.step2e`.
À vérifier : un tir sur le bord du tonneau tue-t-il ? Le joueur se déplace-t-il normalement (pas bloqué, pas de rebond) ?
Si les primitives ne marchent pas : piste B = entité « copie physique » attachée (EntityAttachment / AttachEntity), dégâts relayés au joueur.
Limite connue : les primitives sont des propriétés du composant, pas des actions. Les changer selon l'objet choisi demandera un profil physique par objet (ChangePhysicsProfile) ou une autre astuce.

## Pourquoi la règle de dégâts ne marchait pas (20/12/2026 15 h 05)
Les têtes faisaient toujours un one-shot. Le serveur l'indique : « hit ... left to the shooter's validated report ». C'est le **tireur** qui calcule le coup chez lui. Or `PropHunt_BarrelDamage` était dans `Server_Health/Life`, une machine qui ne tourne que sur le serveur, donc le tireur ne la voyait pas. Le mode cinématique des devs met justement son ×0 dans une machine **locale**.
Correctif `step2g` (`tools\patches\local_damage_machine.py`) : nouvelle machine locale `Local_PropHunt` (état unique `Active`, guid `...2e62`), dans laquelle on a déplacé `PropHunt_BarrelDamage`. Retour arrière : `notes\backups\hunters.xml.step2f`.
À retenir : toute règle de dégâts ou d'affichage qui doit être vue par le tireur va dans une machine `local`, pas `server`.

## Caméra 3e personne pour les props (20/12/2026 22 h)
`PropHunt_ThirdPerson` (guid `...31c0`) : action **CameraMode** (composant camera `967c4eb0...`, répliquée aux clients) dans l'état `Disguised` de Server_PropHunt, preset `cameras/hunter.thirdperson_debug` (celui de DebugCameraMode des devs), cameraMode `Always`, networkMode `LocalAuthorityOnly`. Le chasseur (non transformé) reste en 1re personne.
Script : `tools\patches\step5l_third_person.py`. En service : `hunters.xml` = `notes\staging\hunters.xml.step5l_3p` (copié à 22 h, aucun jeu ni serveur dédié en cours). Retour arrière : `notes\backups\hunters.xml.step5k_tree`.
Test offline 22 h 07 : Sylvain confirme le passage en 3e personne. Pour tester : `signal 7c0e5a31-...2e10` (déguisé), `signal ...3010` (forme tonneau, 3011 à 3017 pour les autres), et `give #1 PropHunt_Prop_<Nom>` pose un objet devant le joueur (puis `levelprobe move <id> x y z` pour les écarter).
Demande (22 h 09) : distance de caméra selon la taille de l'objet (sapin : caméra trop collée ; petit objet : pas trop loin).
- Essai 1 `step5m` (CameraModifier pivotOffsetY/Z dans Shape_tree) : aucun effet visible. Script `tools\patches\step5m_camera_per_shape.py`.
- Essai 2 `step5n` (en service, `notes\staging\hunters.xml.step5n_test`) : CameraMode par état Shape_ avec un autre preset, guid vide : sapin = `cameras/camera.thirdperson`, botte de foin = `cameras/hunter.thirdperson`, tonneau = thirdperson_debug. Script `tools\patches\step5n_camera_preset_per_shape.py`. Retour arrière : `notes\backups\hunters.xml.step5l_3p`.
- Résultat essai 2 (capture de Sylvain 22 h 26) : `camera.thirdperson` met la caméra sous le sol. Abandonné.
- Essai 3 `step5o` : CameraModifier avec gros décalage (-6, 3) sur le tonneau : aucun effet. pivotOffset ne marche pas ici.
- Essai 4 `step5p` puis `step5q` (en service, `notes\staging\hunters.xml.step5q_test`, taunt 60 s inclus) : comme le mode caméra debug des devs (CamSwitch/Third, fonction UpdateCameraDebugDistance). `PropHunt_ThirdPerson` devient une action **DebugCameraMode** (preset thirdperson_debug), et dans chaque état Shape_ un minuteur unique de 0,1 s appelle `PlayerDebug::SetCameraPositionOffset` (x, y, z, pitch, yaw), remis à 0 dans Shape_none et Human. Scripts `step5p_camera_offset_per_shape.py` (+ remplacement de l'action à la main). Valeurs d'essai : tonneau 0,-3,1 ; sapin 0,-6,3 pitch -0.3 ; seau 0,-2,0.5. Limite : Server_PropShape est une machine serveur, à déplacer en local pour le serveur dédié. Retour arrière : `notes\backups\hunters.xml.step6b_taunt`.
- Abandon (22 h 36, accord de Sylvain) : aucune méthode ne déplace la caméra. Tous les essais retirés.

## 15 objets et objet caché pour soi (20/12/2026 22 h 40, EN SERVICE)
Base `step5l_3p` (caméra 3e personne simple) + `step7_add_props.py` + `step8_hide_own_prop.py` + `step6_taunt_timer.py ... 60` = `notes\staging\hunters.xml.step8_props15_hideown`.
- `props_list.py` passe de 8 à 15 objets (ancienne liste : `props_list_v8.py`) : sack, sacks (grain_sack_stacked_a/b), gabion (gabion_a), cannon (fortification_cannon), cannonballs (cannonball_stack_d), bush (swamp_palmbush_m_01), fence (fence_plank_dmg_a). Chemins trouvés avec `physdump 40` (liste les .cgf réels autour de la caméra). 15 est le maximum du schéma de guids actuel.
- `step7_add_props.py` : copie les éléments du haybox pour chaque objet manquant (signal, état, géométrie, ShowGeometry, Become_) et régénère tout le graphe de transitions de Server_PropShape (vérifié : identique à l'original avec 8 objets).
- `step8_hide_own_prop.py` : dans Local_PropHunt/Active, minuteur 0,25 s → condition IsLocalHunter → Geometry::SetGeometryHide(prop_*, true). Le joueur ne voit pas son propre objet ; à vérifier avec un 2e joueur que les autres le voient.
- `prophunt_prop.xml` = `notes\staging\prophunt_prop.xml.v18_props15`, `prophunt_interface.xml` = `...v3_props15` (générés par make_props_doc.py / make_interface_doc.py, fins de ligne LF).
Retour arrière : `notes\backups\hunters.xml.step5q_test`, `prophunt_prop.xml.v17_tree`, `prophunt_interface.xml.v2_tree`. Appliqué par `editor apply prophunt_interface.xml restart` avec les deux includers.
- Masquage de son propre objet : ÉCHEC (22 h 50). Le minuteur tourne (vu avec `inspect`), mais ni `Geometry::SetGeometryHide` ni `SetGeometryMaterial` (collision_proxy_players.mtl) ne changent l'objet affiché, même sans condition et dans l'état serveur Disguised. Fichiers de test : `staging\hunters.xml.step8_test_*` (le live est actuellement `step8_test_showbarrel`, à remplacer).
- Constat : la caméra « 3e personne » (thirdperson_debug) reste à hauteur des yeux, corps invisible. Seuls les objets plus hauts que la tête gênent (le sapin). Proposé à Sylvain : retirer le sapin.
## Objet caché pour le joueur lui-même : RÉSOLU (20/12/2026 23 h 10, EN SERVICE)
`hunters.xml` = `notes\staging\hunters.xml.step11c_hideown_loop` (copie dans backups). Base : step9_props15_fp (15 objets, 1re personne, taunt 60 s) + `step7b_countdown_step.py 1 12`.
- Les FONCTIONS Geometry (SetGeometryHide/SetGeometryMaterial) ne font rien ; ChangeGeometryMaterial (action) non plus ; geometrie attachée à un os (boneName) = plus rendue du tout. Ce qui marche : l'ACTION ShowGeometry show=false.
- Machine LOCALE `Local_PropView` (...3500) : début → condition `IsLocalHunter` → `Mine` (seul le chasseur du joueur, vérifié : 1 objet sur 53) / `Others`. Dans Mine et Mine2 : ShowGeometry(prop_*, false) ×15 (...3510+, ...3530+). Le serveur réaffiche l'objet en changeant de forme (la dernière action gagne), donc Mine ↔ Mine2 alternent toutes les 0,2 s (minuteurs ...3509/...350a en sortie d'état) pour recacher.
- Vérifié offline : objet invisible en vue du joueur, visible sur un mannequin transformé (vu avec la caméra du level editor : `leveleditor open`, `leveleditor cam x y z cap pitch`, capture, `leveleditor close`).
- Scripts : `step11_hide_own_local.py` (machine + ChangeGeometryMaterial, ne marche pas seul), puis transformation en ShowGeometry false et boucle Mine/Mine2 faites à la main (python inline) → à intégrer au script si on reconstruit.
- À vérifier avec un 2e joueur sur serveur dédié.
- Ajouter une action change le nombre d'actions : `editor apply ... live` refuse, il faut `restart` (recharge le niveau, les objets posés disparaissent).
À vérifier encore : la vue passe en 3e personne en se transformant, revient en 1re personne au retour humain ou à la mort, et le chasseur n'est pas touché.

## Taunt automatique toutes les 60 s (20/12/2026 22 h 30, préparé, pas en service)
Le « scan » (Dark Sight Boost, stat 1052) est plafonné à 5 (`maxValue` dans hunters.xml, modifiable), mais inutile ici : on utilise un minuteur Schematyc.
`PropHunt_TauntTimer` (guid `...3200`, 60 s, AutoStart + Repeat) dans l'état `Disguised` de Server_PropHunt, et le graphe `OnPropHunt_TauntTimer` (`...3201`) : Audio::ExecuteTriggerReliable cri `painheavy` (proxy voice) puis l'impact `c_assassin_fbk_attack_melee_hit` (proxy mfx), comme OnPlayHitSound du jeu (machine serveur, donc entendu par tous).
Script : `tools\patches\step6_taunt_timer.py <entrée> <sortie> [secondes]`. Fichiers prêts à partir de step5m_test : `notes\staging\hunters.xml.step6_taunt` (60 s) et `hunters.xml.step6_taunt_test10s` (10 s, pour tester). Si le fichier en service change d'ici là, relancer le script dessus.
À vérifier : le son part bien au bout de 60 s après transformation, s'arrête en redevenant humain, et est entendu par le chasseur (2e joueur).
22 h 18 : EN SERVICE (test) `hunters.xml` = `notes\staging\hunters.xml.step6b_taunt_test10s` (step5n_test + taunt 10 s). Version 60 s prête : `hunters.xml.step6b_taunt`. Retour arrière : `notes\backups\hunters.xml.step5n_test`.
22 h 20 : remplacé par `hunters.xml.step6b_taunt` (60 s), à la demande de Sylvain.
22 h 52 : le compte à rebours est déjà inclus dans `hunters.xml.step9_props15_fp` (en service, ajouté par le fil caméra). Toute future version de hunters.xml doit garder les éléments ...3200 à ...3218.
22 h 58 : la stat 1052 est entière (+0,5 sans effet, vérifié en jeu). `step7b_countdown_step.py` : pas 1 toutes les 12 s. EN SERVICE `hunters.xml.step10b_countdown_int` (= step10_test_hide_bone du fil caméra + ce réglage). Retour : `step10_test_hide_bone`.

## Compte à rebours en texte dans le HUD (20/12/2026 23 h 15, EN SERVICE)
Décision de Sylvain : plus de ronds Dark Sight, texte « Taunt dans N s ». `tools\patches\step12_hud_countdown.py` (sur step11c_hideown_loop) :
- retire step7/7b (…3210-3218) ;
- variable `PropHunt_TauntLeft` (Int32, …3220, Sync, autorité serveur) ; Disguised : constructeur = 60, minuteur 1 s (…3221) = -1, taunt = 60 ; Human : constructeur = 0 ;
- Local_PropView Mine/Mine2 (hunter local, alternance 0,2 s) : constructeur → si TauntLeft > 0, Utils::Draw2dText jaune en haut au centre, 0,25 s.
- Piège : un Set de variable Int32 s'écrit `<Value value="60"/>`, pas `<Value><constant .../></Value>` (sinon rien n'est écrit).
Vérifié offline (inspect) : TauntLeft = 50 quand le minuteur du taunt affiche 49,8 s. Affichage à l'écran à confirmer par Sylvain ; synchro serveur → client à vérifier sur serveur dédié.
EN SERVICE `hunters.xml` = `notes\staging\hunters.xml.step12_hud_countdown`. Retour : `notes\backups\hunters.xml.step11c_hideown_loop`.
23 h 25 : Draw2dText s'exécute (vu dans inspect) mais n'affiche rien en release (le sandbox compte les appels Draw2dLabel sans les dessiner). Remplacé par `step13_server_message.py` : Utils::DisplayServerMessage (ticker, envoyé par le serveur au joueur lui-même) chaque seconde, « Taunt dans N s - Objet : <nom> » ; nom via variable PropHunt_ShapeName (…3260) remplie par un constructeur dans chaque état Shape_<nom>. step12 prend maintenant `nodraw` et règle aussi la durée du taunt (…3200).
EN SERVICE (test) `hunters.xml.step13_msg_test10s` = step12(step11c, 10, nodraw) + step13(ticker). Vérifié : compteur = minuteur du taunt, nom « Tonneau » après signal 3010, nœud du message exécuté chaque seconde. Affichage à confirmer par Sylvain.
23 h 35 : EN SERVICE `hunters.xml.step13b_msg10` = step12(step11c, 60, nodraw) + step13(ticker, message toutes les 10 s via minuteur …32f0, valeur arrondie à la dizaine). Pas encore vérifié en jeu.

## Objets posés dans la map (21/12/2026 18 h 50, EN SERVICE pour civilwar)
`launcher\sandbox_install\editor\levels\civilwar\level_edits.json` (copie : `notes\staging\levels\civilwar_level_edits.json`) : 45 objets, les 15 dans chacune des 3 zones FFA. Chargé avec le niveau (plus besoin de `give`), le serveur l'envoie aux joueurs.
- `tools\patches\survey.js <map> <zone> <sortie.json>` : éditeur de niveau ouvert (`leveleditor open`), cherche par rayons des emplacements dégagés près des points de spawn (murs, sol plat, plafond). `hunt.js` = client du connecteur. `orient.js` : sens libre du canon et de la palissade.
- `tools\patches\place_props.py <map> <sortie> <relevés...>` : répartit les objets selon leur taille réelle. Pour une autre map : relevé puis place_props.
- Vérifié offline : 45/45 au bon endroit ; F maintenu devant le tonneau = transformé en tonneau. Pas encore vérifié sur serveur dédié.
- La fenêtre du serveur ouverte par Sylvain n'est pas pilotable : il faut qu'il la ferme, puis `server_gui open`.

## Serveur de test civilwar (21/12/2026 18 h 52)
- Le serveur dédié REFUSE level_edits.json (« its class PropHunt_Prop_Cannon is not one the level or an archetype names »). Le fichier ne marche donc qu'en offline.
- `tools\patches\placer.js <pid> <map>` (journal `notes\placer.log`) : pose en direct les 15 objets de la zone active (`give` + `levelprobe move`), à chaque match.
- LIMITE vérifiée : `levelprobe move` sur le serveur n'est PAS répliqué aux joueurs déjà connectés (seau déplacé côté serveur, inchangé chez AEzy). Ceux qui entrent APRÈS la pose ont les bonnes positions (15/15 chez AEzy). Un joueur présent avant doit se reconnecter.
- Piste : donner l'objet puis `levelprobe respawn <entité> <fichier élément>` avec la bonne position (nouveau spawn, donc répliqué). À tester hors partie.
- RÉSOLU (19 h 12) : `give` puis `levelprobe respawn <id> <élément.xml> nolinks` recrée l'objet au bon endroit, répliqué aux joueurs déjà connectés (35/35 identiques serveur / client AEzy). `placer.js` corrigé dans ce sens (ancien : `placer.js.v2_give_move`) ; le placer lancé à 19 h 07 par l'autre fil tourne encore avec l'ancien code, à relancer. Pour réparer des objets déjà posés par `move` : `node rebind_props.js <pid serveur>`.

## 21/12 23 h 55 : step14g, objet caché pour soi et tissu rouge (vérifié par captures, en ligne, 1 joueur)
- Son propre objet restait visible : le signal ViewOn arrivait au client avant le « montrer » recopié du serveur. Machine serveur `Server_PropView` (3800) : renvoie ViewOn après 0,25 s puis chaque seconde ; `Local_PropView` alterne Mine / Mine2 et recache.
- Rouge : les tissus simulés du skin (ex. Death Angel) affichent `collision_proxy_players`. Remplacé par `%ENGINE%/EngineAssets/Materials/lens_optics`, qui cache corps et tissu.
- Reste : le pendentif de l'arme se voit encore en 1re personne ; vue d'un 2e joueur à confirmer.
- `test_body_*.py` : scripts d'essai, pas pour le jeu. Après une connexion au serveur, le jeu offline garde les fichiers du serveur : `menu mods restart` avant de tester un hunters.xml local.
