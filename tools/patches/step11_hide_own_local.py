"""step11 : le joueur transforme ne voit pas son propre objet ; les autres le voient.
Les fonctions Geometry::SetGeometryHide / SetGeometryMaterial n'ont aucun effet (vu en jeu), mais les ACTIONS marchent.
Nouvelle machine LOCALE Local_PropView (s'execute sur chaque client, pour chaque chasseur) :
  debut -> condition IsLocalHunter (celle du jeu) -> True : etat Mine / False : etat Others.
  Mine : une action ChangeGeometryMaterial par objet (prop_<nom> -> collision_proxy_players.mtl, le materiau
  invisible deja utilise pour le corps). Donc sur le client du joueur lui-meme, ses objets sont invisibles ;
  sur les autres clients, son entite est dans Others et l'objet garde son materiau.
Usage : python step11_hide_own_local.py <entree> <sortie>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props_list import PROPS
s = open(sys.argv[1], encoding='utf-8').read()
P = '7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d'
def G(n): return P + '%04x' % n
SCOPE = 'e65dde78-59e0-4a8d-bb97-7aa20e4d85ca'   # groupe des machines (comme Local_PropHunt)
GEOM = '210edc9f-c082-4094-bd27-5b09f625cb03'
ISLOCAL = '2628fe66-0624-4ef1-83bf-7d999471e8aa'
CHGMAT = 'c7532da2-4099-41c5-a717-8a126d75c5f8'
MTL = 'objects/default/collision/collision_proxy_players.mtl'
SM, TR, BEG, COND, MINE, OTH, NMINE, NOTH = (G(0x3500 + k) for k in range(8))
for g in (SM, TR, BEG, COND, MINE, OTH, NMINE, NOTH):
    assert g not in s, g
for g in (SCOPE, GEOM, ISLOCAL):
    assert g in s, g

def insert_after_block(tag, guid, text):
    global s
    i = s.find(f'<guid value="{guid}"/>'); assert i > 0, guid
    k = s.find(f'</{tag}>\n', i); assert k > 0
    k += len(f'</{tag}>\n')
    s = s[:k] + text + s[k:]

insert_after_block('state_machine', P + '2e60', f'''  <state_machine>
   <elementType value="StateMachine"/>
   <extensions />
   <guid value="{SM}"/>
   <scope_guid value="{SCOPE}"/>
   <name value="Local_PropView"/>
   <lifetime value="persistent"/>
   <contextGUID value=""/>
   <transition_graph_guid value="{TR}"/>
   <netType value="local"/>
   <partnerGUID value=""/>
  </state_machine>
''')
st = ''
for g, n in ((MINE, 'Mine'), (OTH, 'Others')):
    st += f'''  <state>
   <elementType value="State"/>
   <extensions />
   <guid value="{g}"/>
   <scope_guid value="{SM}"/>
   <name value="{n}"/>
   <partnerGUID value=""/>
  </state>
'''
insert_after_block('state', P + '2e62', st)

acts = ''
for k, (short, _, _) in enumerate(PROPS):
    g = G(0x3510 + k); assert g not in s
    acts += f'''  <action_instance>
   <guid value="{g}"/>
   <scope_guid value="{MINE}"/>
   <name value="PropHunt_HideOwn_{short}"/>
   <action_guid value="{CHGMAT}"/>
   <component_instance_guid value="{GEOM}"/>
   <properties>
    <geometryRef>
     <enabled value="false"/>
    </geometryRef>
    <geometryName value="prop_{short}"/>
    <materialFileName value="{MTL}"/>
   </properties>
   <elementType value="ActionInstance"/>
   <extensions />
  </action_instance>
'''
k = s.find(' </action_instances>'); assert k > 0 and s.count(' </action_instances>') == 1
s = s[:k] + acts + s[k:]

def node(guid, typ, ref, x, y, detail):
    return f'''     <Element>
      <header>
       <guid value="{guid}"/>
       <type value="{typ}"/>
       <context_guid value=""/>
       <ref_guid value="{ref}"/>
       <pos>
        <Element value="{x}"/>
        <Element value="{y}"/>
       </pos>
      </header>
      <detail>
{detail}      </detail>
     </Element>
'''
def link(a, out, b, inp):
    return f'''     <Element>
      <src_node_guid value="{a}"/>
      <src_output_name value="{out}"/>
      <dst_node_guid value="{b}"/>
      <dst_input_name value="{inp}"/>
     </Element>
'''
nodes = node(BEG, 'begin_state', '', 0, 0, '       <nodeName value="Local_PropView"/>\n       <debugLabel value=""/>\n')
nodes += node(COND, 'call condition', ISLOCAL, 200, 0, '       <nodeName value="IsLocalHunter"/>\n       <debugLabel value=""/>\n       <conditionType value="Script"/>\n')
nodes += node(NMINE, 'state', MINE, 450, -100, '       <nodeName value="Mine"/>\n       <debugLabel value=""/>\n       <stateOutputs />\n')
nodes += node(NOTH, 'state', OTH, 450, 100, '       <nodeName value="Others"/>\n       <debugLabel value=""/>\n       <stateOutputs />\n')
links = link(BEG, 'Out', COND, 'In') + link(COND, 'True', NMINE, 'Select') + link(COND, 'False', NOTH, 'Select')
graph = f'''
  <Element>
   <header>
    <guid value="{TR}"/>
    <scope_guid value="{SM}"/>
    <name value="Transitions"/>
    <type value="transition"/>
    <context_guid value=""/>
   </header>
   <detail>
    <pos>
     <Element value="0"/>
     <Element value="0"/>
    </pos>
    <nodes>
{nodes}    </nodes>
    <links>
{links}    </links>
   </detail>
  </Element>'''
assert s.count('</Element></graphs>') == 1
k = s.find('</graphs>')
s = s[:k] + graph + s[k:]
open(sys.argv[2], 'w', encoding='utf-8', newline='').write(s)
print('ok', len(PROPS), 'props')
