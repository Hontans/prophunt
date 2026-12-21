"""step5n : preset de camera 3e personne selon l'objet.
Ajoute dans chaque etat Shape_<nom> choisi une action CameraMode (comme PropHunt_ThirdPerson) avec un autre preset.
Le guid du preset est laisse vide quand on ne le connait pas (resolution par nameId, a verifier).
Usage : python step5n_camera_preset_per_shape.py <hunters.xml step5l> <sortie> nom=preset[@guid] ..."""
import sys
sys.path.insert(0, __file__.rsplit('\\', 1)[0].rsplit('/', 1)[0])
from props_list import PROPS
s = open(sys.argv[1], encoding='utf-8').read()
P = '7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d'
CHOICE = {}
for a in sys.argv[3:]:
    n, v = a.split('=', 1)
    preset, _, guid = v.partition('@')
    CHOICE[n] = (preset, guid)
add = ''
for idx, (short, cls, model) in enumerate(PROPS):
    if short not in CHOICE:
        continue
    preset, pg = CHOICE[short]
    g = f'{P}{0x31e0 + idx:04x}'
    assert g not in s, g
    st = f'{P}{0x3030 + idx:04x}'
    add += f'''  <action_instance>
   <guid value="{g}"/>
   <scope_guid value="{st}"/>
   <name value="PropHunt_CameraPreset_{short}"/>
   <action_guid value="53fcc396-00d1-4e90-93ea-d2d15c2c1704"/>
   <component_instance_guid value="967c4eb0-46e4-4a67-9542-c71a0d76151a"/>
   <properties>
    <parametersPreset>
     <nameId value="{preset}"/>
     <guid value="{pg}"/>
    </parametersPreset>
    <cameraMode value="Always"/>
    <networkMode value="LocalAuthorityOnly"/>
   </properties>
   <elementType value="ActionInstance"/>
   <extensions />
  </action_instance>
'''
k = s.find(' </action_instances>')
assert k > 0 and s.count(' </action_instances>') == 1
s = s[:k] + add + s[k:]
open(sys.argv[2], 'w', encoding='utf-8', newline='').write(s)
print('ok', CHOICE)
