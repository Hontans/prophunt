"""step5i : dans chaque etat Shape_<i> de Server_PropShape, un ShowGeometry show=true apres le SetGeometry
(sur serveur dedie, l'objet ne se voyait plus apres le changement de modele).
Usage : python step5i_show_after_shape.py <hunters.xml step5h> <sortie>"""
import sys, re, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props_list import PROPS
s = open(sys.argv[1], encoding='utf-8').read()
P = '7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d'
for i in range(len(PROPS)):
    st = P + '%04x' % (0x3030 + i)
    m = re.search(r'(  <action_instance>\s*<guid value="[^"]+"/>\s*<scope_guid value="%s"/>.*?</action_instance>\n)' % st, s, re.S)
    assert m, st
    g = P + '%04x' % (0x3080 + i)
    assert g not in s
    new = f'''  <action_instance>
   <guid value="{g}"/>
   <scope_guid value="{st}"/>
   <name value="PropHunt_ShowShape_{i}"/>
   <action_guid value="9ec54ae4-c093-424c-9962-6bc542fe2170"/>
   <component_instance_guid value="210edc9f-c082-4094-bd27-5b09f625cb03"/>
   <properties>
    <geometryRef>
     <enabled value="false"/>
    </geometryRef>
    <name value="prop"/>
    <show value="true"/>
   </properties>
   <elementType value="ActionInstance"/>
   <extensions />
  </action_instance>
'''
    s = s[:m.end()] + new + s[m.end():]
open(sys.argv[2], 'w', encoding='utf-8', newline='').write(s)
print('ok')
