# Graph Report - prophunt  (2026-12-23)

## Corpus Check
- 73 files · ~33,219 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 3 file(s) not represented in the graph (top: (none) 2, .bat 1)

## Summary
- 430 nodes · 595 edges · 36 communities (21 shown, 15 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 7 edges (avg confidence: 0.85)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `14eef0a1`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- server.js
- hunt.js
- Mode prop-hunt pour Hunt Sandbox : plan de travail
- re
- sys
- step14_recheck_local.py
- step7_add_props.py
- hunt-sandbox : connecteur MCP pour Hunt Sandbox
- step13_server_message.py
- step7_taunt_countdown.py
- make_prop_doc.py
- make_prop_doc_v10_active_ability.py
- make_prop_doc_v11_interface.py
- make_prop_doc_v13_hold_use.py
- make_prop_doc_v14_softhold.py
- make_prop_doc_v15_release.py
- make_prop_doc_v6_before_shape_signal.py
- make_prop_doc_v9_send_object.py
- Prop-hunt (Hunt Sandbox)
- place_props.py
- xml_etree_elementtree
- step14b_view_on_disguise.py
- loadouts.js
- step16_roles.py
- step14g_rehide_and_cloth.py
- make_interface_doc.py

## God Nodes (most connected - your core abstractions)
1. `Mode prop-hunt pour Hunt Sandbox : plan de travail` - 21 edges
2. `run()` - 9 edges
3. `sleep()` - 8 edges
4. `gui()` - 7 edges
5. `end()` - 7 edges
6. `hunt-sandbox : connecteur MCP pour Hunt Sandbox` - 7 edges
7. `receiver()` - 6 edges
8. `hdr()` - 6 edges
9. `check()` - 5 edges
10. `Prop-hunt (Hunt Sandbox)` - 5 edges

## Surprising Connections (you probably didn't know these)
- `ray()` --calls--> `run()`  [EXTRACTED]
  tools/patches/survey.js → tools/patches/hunt.js
- `ray()` --calls--> `sleep()`  [EXTRACTED]
  tools/patches/survey.js → tools/patches/hunt.js

## Import Cycles
- None detected.

## Communities (36 total, 15 thin omitted)

### Community 1 - "server.js"
Cohesion: 0.07
Nodes (37): BLOCKED, callTool(), checkCommand(), checkLine(), fs, gui(), guiOpen(), guiPipeExists() (+29 more)

### Community 2 - "hunt.js"
Cohesion: 0.07
Nodes (31): end(), games(), p, ready, rpc(), run(), sleep(), {spawn} (+23 more)

### Community 3 - "Mode prop-hunt pour Hunt Sandbox : plan de travail"
Cohesion: 0.09
Nodes (21): 15 objets et objet caché pour soi (20/12/2026 22 h 40, EN SERVICE), 21/12 23 h 55 : step14g, objet caché pour soi et tissu rouge (vérifié par captures, en ligne, 1 joueur), Armes visibles (test avec le pote, 20/12/2026 14 h 30), Caméra 3e personne pour les props (20/12/2026 22 h), Compte à rebours en texte dans le HUD (20/12/2026 23 h 15, EN SERVICE), Hitbox du tonneau (20/12/2026 14 h 50), Hitbox à la forme de l'objet : piste « primitive de collision » (20/12/2026 15 h), Journal des tests (20/12/2026) (+13 more)

### Community 4 - "re"
Cohesion: 0.07
Nodes (6): begin(), cmp_(), fn(), get(), hdr(), set_()

### Community 7 - "step14_recheck_local.py"
Cohesion: 0.22
Nodes (3): cond(), node(), stnode()

### Community 9 - "step7_add_props.py"
Cohesion: 0.28
Nodes (4): block(), G(), outputs(), snode()

### Community 10 - "hunt-sandbox : connecteur MCP pour Hunt Sandbox"
Cohesion: 0.25
Nodes (7): Fenêtre du serveur dédié (ajout du 20/12), Garde-fou, hunt-sandbox : connecteur MCP pour Hunt Sandbox, Installation, Outils, Protocole du pipe, Tests

### Community 11 - "step13_server_message.py"
Cohesion: 0.36
Nodes (4): app(), fn(), get(), hdr()

### Community 12 - "step7_taunt_countdown.py"
Cohesion: 0.36
Nodes (5): apply_stat(), chain(), link(), my_id(), node()

### Community 13 - "make_prop_doc.py"
Cohesion: 0.38
Nodes (3): link(), make_graph(), node()

### Community 14 - "make_prop_doc_v10_active_ability.py"
Cohesion: 0.38
Nodes (3): link(), make_graph(), node()

### Community 15 - "make_prop_doc_v11_interface.py"
Cohesion: 0.38
Nodes (3): link(), make_graph(), node()

### Community 16 - "make_prop_doc_v13_hold_use.py"
Cohesion: 0.38
Nodes (3): link(), make_graph(), node()

### Community 17 - "make_prop_doc_v14_softhold.py"
Cohesion: 0.38
Nodes (3): link(), make_graph(), node()

### Community 18 - "make_prop_doc_v15_release.py"
Cohesion: 0.38
Nodes (3): link(), make_graph(), node()

### Community 19 - "make_prop_doc_v6_before_shape_signal.py"
Cohesion: 0.38
Nodes (3): link(), make_graph(), node()

### Community 20 - "make_prop_doc_v9_send_object.py"
Cohesion: 0.38
Nodes (3): link(), make_graph(), node()

### Community 21 - "Prop-hunt (Hunt Sandbox)"
Cohesion: 0.33
Nodes (5): Pièges, Prop-hunt (Hunt Sandbox), Tester, Versionner, État (22/12/2026)

### Community 23 - "xml_etree_elementtree"
Cohesion: 0.09
Nodes (3): add(), link(), node()

### Community 25 - "loadouts.js"
Cohesion: 0.21
Nodes (13): check(), cp, fs, KIT, log(), pl, reload(), role() (+5 more)

### Community 27 - "step16_roles.py"
Cohesion: 0.27
Nodes (6): G(), graph(), link(), node(), receiver(), switch()

## Knowledge Gaps
- **15 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Should `server.js` be split into smaller, more focused modules?**
  _Cohesion score 0.06570048309178744 - nodes in this community are weakly interconnected._
- **Should `hunt.js` be split into smaller, more focused modules?**
  _Cohesion score 0.07474747474747474 - nodes in this community are weakly interconnected._
- **Should `Mode prop-hunt pour Hunt Sandbox : plan de travail` be split into smaller, more focused modules?**
  _Cohesion score 0.09090909090909091 - nodes in this community are weakly interconnected._
- **Should `re` be split into smaller, more focused modules?**
  _Cohesion score 0.0677361853832442 - nodes in this community are weakly interconnected._
- **Should `sys` be split into smaller, more focused modules?**
  _Cohesion score 0.05405405405405406 - nodes in this community are weakly interconnected._
- **Should `xml_etree_elementtree` be split into smaller, more focused modules?**
  _Cohesion score 0.09420289855072464 - nodes in this community are weakly interconnected._