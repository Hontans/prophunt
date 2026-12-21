"""Pose les 15 objets prop-hunt dans chaque zone d'une map, dans editor/levels/<map>/level_edits.json
(fichier que le serveur envoie aux joueurs). Entree : releves d'emplacements degages (JSON : comp, pos, clear, up).
Usage : python place_props.py <map> <sortie.json> <releve.json> [...]"""
import json, math, sys, uuid
G = '5e1f0a22-7b3c-4d9e-8a%02x-000000000002'
# suffixe de classe, indice de guid, rayon libre voulu (m), hauteur libre voulue (m)
P = [('_Cannon',0x1b,2.5,2),('_Tree',0x17,2.0,5),('_Bush',0x1d,2.0,2.8),('_Sacks',0x19,1.7,1.5),('_Workbench',0x15,1.6,1.5),
     ('_Fence',0x1e,1.4,2),('_Sack',0x18,1.3,1),('_HayBox',0x16,.9,1.5),('_Gabion',0x1a,.9,2),('_Cannonballs',0x1c,.9,1),
     ('_CrateA',0x11,.8,1),('_CrateE',0x12,.6,1.5),('',0x10,.6,1.3),('_Chair',0x13,.5,1.3),('_Bucket',0x14,.4,.8)]
# objets longs d'un seul cote : cap (degres) de leur grand cote dans leur repere ; orientes vers l'espace libre
# (fichier orient_<map>.json : {"zone/_Cannon": cap libre}, mesure par rayons)
LONG = {'_Cannon': 0, '_Fence': 90}
import os
_o = os.path.join(os.path.dirname(os.path.abspath(sys.argv[3])), f'orient_{sys.argv[1]}.json')
ORIENT = json.load(open(_o)) if os.path.exists(_o) else {}
level, out, files = sys.argv[1], sys.argv[2], sys.argv[3:]
added, nid = [], 39700
for f in files:
    spots = json.load(open(f)); used = []
    for suf, gi, r, up in P:
        ok = [c for c in spots if all(math.dist(c['pos'], u['pos']) > 3 for u in used)]
        fit = [c for c in ok if c['clear'] >= r and c['up'] >= up]
        if not fit:
            print('  PAS DE PLACE', f, suf or 'barrel'); continue
        # le plus juste suffisant pour les petits, le plus large pour les gros ; et loin des autres objets
        def score(c):
            far = min([math.dist(c['pos'], u['pos']) for u in used] or [12])
            return min(far, 12) + min(c['clear'] - r, 1)
        c = max(fit, key=score); used.append(c)
        h = (nid * 47) % 360
        k = f"{c['comp']}/{suf}"
        if suf in LONG and k in ORIENT: h = (ORIENT[k] - LONG[suf]) % 360
        a = math.radians(h) / 2
        added.append({"guid": str(uuid.uuid5(uuid.NAMESPACE_URL, f"prophunt/{level}/{c['comp']}/{suf}")), "id": nid,
            "name": f"PropHunt{suf or '_Barrel'}-{c['comp'][:5]}", "layer": "", "archetype": "", "archetypeGuid": "",
            "class": "PropHunt_Prop" + suf, "classGuid": G % gi, "copyOf": "",
            "transform": {"pos": c['pos'], "rotation": [0.0, 0.0, -math.sin(a), math.cos(a)], "scale": [1.0, 1.0, 1.0]}})
        nid += 1
        print(f"{c['comp'][:8]} {suf or '_Barrel':13} {c['pos']} libre {c['clear']} (voulu {r}) haut {c['up']}")
json.dump({"format": 6, "level": level, "entities": {"edited": [], "added": added}, "brushes": {"edited": [], "added": []},
           "editor": {"hidden": [], "locked": [], "hiddenLayers": [], "hiddenClasses": []}}, open(out, 'w'), indent=1)
print(len(added), 'objets')
