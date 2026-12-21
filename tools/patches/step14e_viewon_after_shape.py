"""step14e (sur step14d) : le joueur deguise voyait son propre objet. Cause : ViewOn partait au debut de
Server_PropHunt::Disguised, donc Mine cachait AVANT que Shape_<objet> ne montre le modele.
Correctif : l'action de Disguised n'envoie plus que ViewOff (a la fin) ; chaque etat Server_PropShape::Shape_<objet>
(sauf Shape_none) recoit une SendSignalAction onStart = PropHunt_ViewOn, placee apres son action Show.
Usage : python step14e_viewon_after_shape.py <entree = step14d> <sortie>"""
import re, sys
s = open(sys.argv[1], encoding='utf-8').read()
P = '7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d'
def G(n): return P + '%04x' % n
SM_SHAPE, ON, ACT = G(0x3001), G(0x3560), G(0x3564)
# 1) Disguised : plus de ViewOn au debut
i = s.find(f'<guid value="{ACT}"/>'); assert i > 0
j = s.find('<onStartSignal>', i); k = s.find('</onStartSignal>', j) + len('</onStartSignal>')
s = s[:j] + '<onStartSignal>\n     <enabled value="false"/>\n    </onStartSignal>' + s[k:]
# 2) etats Shape_* de Server_PropShape
states = re.findall(r'<state>\s*<elementType value="State"/>\s*<extensions />\s*<guid value="([^"]+)"/>\s*<scope_guid value="' + SM_SHAPE + r'"/>\s*<name value="([^"]+)"/>', s)
shapes = [(g, n) for g, n in states if n.startswith('Shape_') and n != 'Shape_none']
assert len(shapes) >= 7, states
acts = ''
for k, (g, n) in enumerate(shapes):
    a = G(0x3570 + k); assert a not in s
    acts += f'''  <action_instance>
   <guid value="{a}"/>
   <scope_guid value="{g}"/>
   <name value="PropHunt_ViewOn_{n[6:]}"/>
   <action_guid value="f5f319ea-7c93-420e-8231-934067ee3201"/>
   <component_instance_guid value=""/>
   <properties>
    <onStartSignal>
     <enabled value="true"/>
     <value>
      <name value="PropHunt_ViewOn"/>
      <guid value="{ON}"/>
     </value>
    </onStartSignal>
    <onStopSignal>
     <enabled value="false"/>
    </onStopSignal>
    <sendLocallyToo value="true"/>
   </properties>
   <elementType value="ActionInstance"/>
   <extensions />
  </action_instance>
'''
k = s.find(' </action_instances>'); assert k > 0
s = s[:k] + acts + s[k:]
open(sys.argv[2], 'w', encoding='utf-8', newline='').write(s)
print('ok', len(shapes), [n for _, n in shapes])
