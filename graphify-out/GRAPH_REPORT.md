# Graph Report - prophunt  (2026-12-21)

## Corpus Check
- 63 files · ~29,742 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 3 file(s) not represented in the graph (top: (none) 2, .bat 1)

## Summary
- 363 nodes · 499 edges · 37 communities (19 shown, 18 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 7 edges (avg confidence: 0.85)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- props_list.py
- server.js
- hunt.js
- Mode prop-hunt pour Hunt Sandbox : plan de travail
- step12_hud_countdown.py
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
- step14b_view_on_disguise.py
- step14c_view_signal_from_state.py

## God Nodes (most connected - your core abstractions)
1. `Mode prop-hunt pour Hunt Sandbox : plan de travail` - 20 edges
2. `run()` - 8 edges
3. `gui()` - 7 edges
4. `sleep()` - 7 edges
5. `hunt-sandbox : connecteur MCP pour Hunt Sandbox` - 7 edges
6. `end()` - 6 edges
7. `hdr()` - 6 edges
8. `checkLine()` - 5 edges
9. `run()` - 5 edges
10. `guiOpen()` - 5 edges

## Surprising Connections (you probably didn't know these)
- `ray()` --calls--> `run()`  [EXTRACTED]
  tools/patches/survey.js → tools/patches/hunt.js
- `ray()` --calls--> `sleep()`  [EXTRACTED]
  tools/patches/survey.js → tools/patches/hunt.js

## Import Cycles
- None detected.

## Communities (37 total, 18 thin omitted)

### Community 0 - "props_list.py"
Cohesion: 0.06
Nodes (3): FUNC(), g(), add()

### Community 1 - "server.js"
Cohesion: 0.07
Nodes (37): BLOCKED, callTool(), checkCommand(), checkLine(), fs, gui(), guiOpen(), guiPipeExists() (+29 more)

### Community 2 - "hunt.js"
Cohesion: 0.09
Nodes (25): end(), games(), p, ready, rpc(), run(), sleep(), {spawn} (+17 more)

### Community 3 - "Mode prop-hunt pour Hunt Sandbox : plan de travail"
Cohesion: 0.10
Nodes (20): 15 objets et objet caché pour soi (20/12/2026 22 h 40, EN SERVICE), Armes visibles (test avec le pote, 20/12/2026 14 h 30), Caméra 3e personne pour les props (20/12/2026 22 h), Compte à rebours en texte dans le HUD (20/12/2026 23 h 15, EN SERVICE), Hitbox du tonneau (20/12/2026 14 h 50), Hitbox à la forme de l'objet : piste « primitive de collision » (20/12/2026 15 h), Journal des tests (20/12/2026), Mode prop-hunt pour Hunt Sandbox : plan de travail (+12 more)

### Community 4 - "step12_hud_countdown.py"
Cohesion: 0.24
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
Nodes (5): Pièges, Prop-hunt (Hunt Sandbox), Tester, Versionner, État (21/12/2026)

## Knowledge Gaps
- **18 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Should `props_list.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05803921568627451 - nodes in this community are weakly interconnected._
- **Should `server.js` be split into smaller, more focused modules?**
  _Cohesion score 0.06570048309178744 - nodes in this community are weakly interconnected._
- **Should `hunt.js` be split into smaller, more focused modules?**
  _Cohesion score 0.09365079365079365 - nodes in this community are weakly interconnected._
- **Should `Mode prop-hunt pour Hunt Sandbox : plan de travail` be split into smaller, more focused modules?**
  _Cohesion score 0.09523809523809523 - nodes in this community are weakly interconnected._