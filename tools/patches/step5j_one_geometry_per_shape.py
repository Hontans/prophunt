"""step5j : plus de changement de modele en jeu (SetGeometry), qui laissait l'objet invisible sur serveur dedie.
Le composant Geometry du chasseur contient un element par objet (prop_<nom>, cache au depart, charge quand meme),
et chaque etat Shape_<i> l'affiche (ShowGeometry show=true). Les actions ShowProp/HideProp/SetGeometry_* sont retirees.
Usage : python step5j_one_geometry_per_shape.py <hunters.xml step5i> <sortie>"""
import sys, re
sys.path.insert(0, __file__.rsplit('\\', 1)[0].rsplit('/', 1)[0])
from props_list import PROPS
s = open(sys.argv[1], encoding='utf-8').read()
P = '7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d'
# 1) retirer les actions sur la geometrie "prop"
names = ['PropHunt_ShowProp', 'PropHunt_HideProp'] + [f'PropHunt_SetGeometry_{p[0]}' for p in PROPS] + [f'PropHunt_ShowShape_{i}' for i in range(len(PROPS))]
for n in names:
    pat = re.compile(r'  <action_instance>\s*<guid value="[^"]+"/>\s*<scope_guid value="[^"]+"/>\s*<name value="%s"/>.*?</action_instance>\n' % re.escape(n), re.S)
    s, k = pat.subn('', s)
    assert k == 1, (n, k)
# 2) le conteneur du composant Geometry : un element par objet
i = s.find('<guid value="210edc9f-c082-4094-bd27-5b09f625cb03"/>\n   <scope_guid')
a = s.find('<geometries>', i); b = s.find('</geometries>', a)
old = s[a:b]
assert old.count('<name value="prop"/>') == 1
el = re.search(r'(\s*<Element>\s*<name value="prop"/>.*?</Element>)', old, re.S).group(1)
new_els = ''
for short, cls, model in PROPS:
    e = el.replace('<name value="prop"/>', f'<name value="prop_{short}"/>')
    e = re.sub(r'<modelFileName value="[^"]*"/>', f'<modelFileName value="{model}"/>', e)
    e = e.replace('<hide value="false"/>', '<hide value="true"/>').replace('<streamWhileHidden value="false"/>', '<streamWhileHidden value="true"/>')
    new_els += e
s = s[:a] + '<geometries>' + new_els + '\n    ' + s[b:]
# 3) Shape_i : afficher prop_<nom>
add = ''
for idx, (short, cls, model) in enumerate(PROPS):
    st = P + '%04x' % (0x3030 + idx)
    add += f'''  <action_instance>
   <guid value="{P}{0x31a0 + idx:04x}"/>
   <scope_guid value="{st}"/>
   <name value="PropHunt_Show_{short}"/>
   <action_guid value="9ec54ae4-c093-424c-9962-6bc542fe2170"/>
   <component_instance_guid value="210edc9f-c082-4094-bd27-5b09f625cb03"/>
   <properties>
    <geometryRef>
     <enabled value="false"/>
    </geometryRef>
    <name value="prop_{short}"/>
    <show value="true"/>
   </properties>
   <elementType value="ActionInstance"/>
   <extensions />
  </action_instance>
'''
k = s.find(' </action_instances>')
assert k > 0 and s.count(' </action_instances>') == 1
s = s[:k] + add + s[k:]
open(sys.argv[2], 'w', encoding='utf-8', newline='').write(s)
print('ok', len(PROPS))
