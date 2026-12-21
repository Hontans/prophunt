"""step5p : recul / hauteur / inclinaison de la camera 3e personne selon l'objet.
Dans chaque etat choisi, un minuteur unique (0,1 s, AutoStart) appelle PlayerDebug::SetCameraPositionOffset
(composant PlayerDebug 732d021f..., celui du mode camera debug des devs) avec un decalage fixe.
Etats : Shape_<nom> (machine Server_PropShape) et 'human' = Human de Server_PropHunt, 'none' = Shape_none (remise a 0).
ATTENTION : Server_PropShape est une machine serveur ; teste en offline. Sur serveur dedie il faudra une machine locale.
Usage : python step5p_camera_offset_per_shape.py <entree> <sortie> nom=x,y,z[,pitch,yaw] ..."""
import sys
sys.path.insert(0, __file__.rsplit('\\', 1)[0].rsplit('/', 1)[0])
from props_list import PROPS
s = open(sys.argv[1], encoding='utf-8').read()
P = '7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d'
PLAYERDEBUG = '732d021f-be5a-49da-a2fa-030ffa694f3e'
SETOFFSET = '07032093-734e-4112-b376-2799a142667a'
assert PLAYERDEBUG in s and SETOFFSET in s
STATES = {short: f'{P}{0x3030 + i:04x}' for i, (short, _, _) in enumerate(PROPS)}
STATES['none'] = P + '303f'
STATES['human'] = P + '2e30'
ORDER = list(STATES)
timers = graphs = ''
for a in sys.argv[3:]:
    n, v = a.split('=')
    vals = [float(x) for x in v.split(',')] + [0.0, 0.0]
    x, y, z, pitch, yaw = vals[:5]
    idx = ORDER.index(n)
    st = STATES[n]
    T, G, B, C = (f'{P}{0x3300 + idx * 4 + k:04x}' for k in range(4))
    for g in (T, G, B, C):
        assert g not in s, g
    timers += f'''  <timer>
   <elementType value="Timer"/>
   <extensions />
   <guid value="{T}"/>
   <scope_guid value="{st}"/>
   <name value="PropHunt_CamTimer_{n}"/>
   <timer>
    <units value="Seconds"/>
    <seconds value="0.1"/>
   </timer>
   <flags>
    <AutoStart value="true"/>
    <Repeat value="false"/>
   </flags>
  </timer>
'''
    graphs += f'''
  <Element>
   <header>
    <guid value="{G}"/>
    <scope_guid value="{st}"/>
    <name value="OnPropHunt_CamTimer_{n}"/>
    <type value="signal_receiver"/>
    <context_guid value="{T}"/>
   </header>
   <detail>
    <pos>
     <Element value="0"/>
     <Element value="0"/>
    </pos>
    <nodes>
     <Element>
      <header>
       <guid value="{B}"/>
       <type value="begin_signal_receiver"/>
       <context_guid value=""/>
       <ref_guid value=""/>
       <pos>
        <Element value="0"/>
        <Element value="0"/>
       </pos>
      </header>
      <detail>
       <nodeName value="OnPropHunt_CamTimer_{n}"/>
       <debugLabel value=""/>
      </detail>
     </Element>
     <Element>
      <header>
       <guid value="{C}"/>
       <type value="call_function"/>
       <context_guid value="{PLAYERDEBUG}"/>
       <ref_guid value="{SETOFFSET}"/>
       <pos>
        <Element value="250"/>
        <Element value="0"/>
       </pos>
      </header>
      <detail>
       <nodeName value="PlayerDebug::SetCameraPositionOffset"/>
       <debugLabel value=""/>
       <functionType value="EnvComponent"/>
       <functionMode value="imperative"/>
       <PositionOffset>
        <Element value="{x}"/>
        <Element value="{y}"/>
        <Element value="{z}"/>
       </PositionOffset>
       <RotationOffset>
        <Element value="{pitch}"/>
        <Element value="{yaw}"/>
       </RotationOffset>
      </detail>
     </Element>
    </nodes>
    <links>
     <Element>
      <src_node_guid value="{B}"/>
      <src_output_name value="Out"/>
      <dst_node_guid value="{C}"/>
      <dst_input_name value="In"/>
     </Element>
    </links>
   </detail>
  </Element>'''
assert s.count('\n </timers>') == 1 and s.count('</Element></graphs>') == 1
k = s.find('\n </timers>') + 1
s = s[:k] + timers + s[k:]
k = s.find('</graphs>')
s = s[:k] + graphs + s[k:]
open(sys.argv[2], 'w', encoding='utf-8', newline='').write(s)
print('ok', [a.split('=')[0] for a in sys.argv[3:]])
