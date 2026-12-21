"""step5m : distance de la camera 3e personne selon l'objet.
Dans chaque etat Shape_<nom> (machine ...3001), une action CameraModifier (composant camera 967c4eb0...)
decale le pivot de la camera : Y (arriere si negatif) et Z (hauteur). Blend de 0,5 s.
Usage : python step5m_camera_per_shape.py <hunters.xml step5l> <sortie> [nom=y,z ...]
Sans reglage pour un objet : pas d'action pour lui."""
import sys, re
sys.path.insert(0, __file__.rsplit('\\', 1)[0].rsplit('/', 1)[0])
from props_list import PROPS
s = open(sys.argv[1], encoding='utf-8').read()
P = '7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d'
OFFS = {}
for a in sys.argv[3:]:
    n, v = a.split('='); y, z = v.split(','); OFFS[n] = (float(y), float(z))

def opt(name, v):
    if v is None:
        return f'     <{name}>\n      <enabled value="false"/>\n     </{name}>\n'
    return f'     <{name}>\n      <enabled value="true"/>\n      <value value="{v}"/>\n     </{name}>\n'

add = ''
for idx, (short, cls, model) in enumerate(PROPS):
    if short not in OFFS:
        continue
    y, z = OFFS[short]
    g = f'{P}{0x31d0 + idx:04x}'
    assert g not in s, g
    st = f'{P}{0x3030 + idx:04x}'
    add += f'''  <action_instance>
   <guid value="{g}"/>
   <scope_guid value="{st}"/>
   <name value="PropHunt_Camera_{short}"/>
   <action_guid value="0f09a8a6-7fad-44a5-be7b-0933d6dfa798"/>
   <component_instance_guid value="967c4eb0-46e4-4a67-9542-c71a0d76151a"/>
   <properties>
    <modifier>
     <fov>
      <enabled value="false"/>
     </fov>
     <nearFov>
      <enabled value="false"/>
     </nearFov>
     <nearDistance value="-1"/>
{opt('pivotOffsetX', None)}{opt('pivotOffsetY', y)}{opt('pivotOffsetZ', z)}     <pitchSpeed>
      <enabled value="false"/>
     </pitchSpeed>
     <yawSpeed>
      <enabled value="false"/>
     </yawSpeed>
     <angularSpeedLimit>
      <enabled value="false"/>
     </angularSpeedLimit>
     <blendIn>
      <time value="0.5"/>
      <interpolationMethod value="Linear"/>
     </blendIn>
     <blendOut>
      <time value="0.5"/>
      <interpolationMethod value="Linear"/>
     </blendOut>
    </modifier>
   </properties>
   <elementType value="ActionInstance"/>
   <extensions />
  </action_instance>
'''
k = s.find(' </action_instances>')
assert k > 0 and s.count(' </action_instances>') == 1
s = s[:k] + add + s[k:]
open(sys.argv[2], 'w', encoding='utf-8', newline='').write(s)
print('ok', sorted(OFFS))
