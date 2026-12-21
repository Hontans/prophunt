"""step5l : vue a la 3e personne quand on est transforme (etat Disguised de Server_PropHunt).
Action CameraMode (repliquee aux clients) avec le preset cameras/hunter.thirdperson_debug du mode debug des devs,
cameraMode Always (pas FirstPersonOnly), seulement pour le joueur concerne (LocalAuthorityOnly).
Usage : python step5l_third_person.py <hunters.xml step5k> <sortie>"""
import sys
s = open(sys.argv[1], encoding='utf-8').read()
G = '7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d31c0'
assert G not in s
block = f'''  <action_instance>
   <guid value="{G}"/>
   <scope_guid value="7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d2e31"/>
   <name value="PropHunt_ThirdPerson"/>
   <action_guid value="53fcc396-00d1-4e90-93ea-d2d15c2c1704"/>
   <component_instance_guid value="967c4eb0-46e4-4a67-9542-c71a0d76151a"/>
   <properties>
    <parametersPreset>
     <nameId value="cameras/hunter.thirdperson_debug"/>
     <guid value="eee1ac4d-4566-000e-161f-8e2524d416c0"/>
    </parametersPreset>
    <cameraMode value="Always"/>
    <networkMode value="LocalAuthorityOnly"/>
   </properties>
   <elementType value="ActionInstance"/>
   <extensions />
  </action_instance>
'''
k = s.find(' </action_instances>'); assert s.count(' </action_instances>') == 1
s = s[:k] + block + s[k:]
open(sys.argv[2], 'w', encoding='utf-8', newline='').write(s)
print('ok')
