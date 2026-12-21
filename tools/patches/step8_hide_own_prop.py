"""step8 : le joueur transforme ne voit pas son propre objet (il voit a travers), les autres le voient.
Dans l'etat Active de la machine locale Local_PropHunt (...2e62), un minuteur qui se repete (0,25 s)
lance un graphe : condition IsLocalHunter (celle du jeu) -> True -> Geometry::SetGeometryHide(prop_<nom>, true)
pour chaque objet. Machine locale : s'execute sur chaque client, mais seul le client du joueur lui-meme passe
la condition. Le serveur rend l'objet visible (ShowGeometry) en changeant de forme ; le minuteur le recache.
Usage : python step8_hide_own_prop.py <entree> <sortie> [periode]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props_list import PROPS
s = open(sys.argv[1], encoding='utf-8').read()
period = sys.argv[3] if len(sys.argv) > 3 else '0.25'
P = '7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d'
def G(n): return P + '%04x' % n
ACTIVE = P + '2e62'
GEOM = '210edc9f-c082-4094-bd27-5b09f625cb03'
SETHIDE = 'b3964966-1352-4486-b8bb-795a352588b7'
ISLOCAL = '2628fe66-0624-4ef1-83bf-7d999471e8aa'
TIMER, GRAPH, BEGIN, COND = G(0x3400), G(0x3401), G(0x3402), G(0x3403)
for g in (ACTIVE, GEOM, ISLOCAL):
    assert g in s, g
for g in (TIMER, GRAPH, BEGIN, COND):
    assert g not in s, g

timer = f'''  <timer>
   <elementType value="Timer"/>
   <extensions />
   <guid value="{TIMER}"/>
   <scope_guid value="{ACTIVE}"/>
   <name value="PropHunt_HideOwnTimer"/>
   <timer>
    <units value="Seconds"/>
    <seconds value="{period}"/>
   </timer>
   <flags>
    <AutoStart value="true"/>
    <Repeat value="true"/>
   </flags>
  </timer>
'''
def node(guid, x, body):
    return f'''     <Element>
      <header>
       <guid value="{guid}"/>
{body[0]}       <pos>
        <Element value="{x}"/>
        <Element value="0"/>
       </pos>
      </header>
      <detail>
{body[1]}      </detail>
     </Element>
'''
def link(a, out, b):
    return f'''     <Element>
      <src_node_guid value="{a}"/>
      <src_output_name value="{out}"/>
      <dst_node_guid value="{b}"/>
      <dst_input_name value="In"/>
     </Element>
'''
nodes = node(BEGIN, 0, ('       <type value="begin_signal_receiver"/>\n       <context_guid value=""/>\n       <ref_guid value=""/>\n',
                       '       <nodeName value="OnPropHunt_HideOwnTimer"/>\n       <debugLabel value=""/>\n'))
nodes += node(COND, 200, (f'       <type value="call condition"/>\n       <context_guid value=""/>\n       <ref_guid value="{ISLOCAL}"/>\n',
                          '       <nodeName value="IsLocalHunter"/>\n       <debugLabel value=""/>\n       <conditionType value="Script"/>\n'))
links = link(BEGIN, 'Out', COND)
prev, out = COND, 'True'
for k, (short, _, _) in enumerate(PROPS):
    g = G(0x3410 + k)
    assert g not in s
    nodes += node(g, 450 + 220 * k, (f'       <type value="call_function"/>\n       <context_guid value="{GEOM}"/>\n       <ref_guid value="{SETHIDE}"/>\n',
                                    f'       <nodeName value="Geometry::SetGeometryHide"/>\n       <debugLabel value=""/>\n       <functionType value="EnvComponent"/>\n       <functionMode value="imperative"/>\n       <Name value="prop_{short}"/>\n       <Hide value="true"/>\n'))
    links += link(prev, out, g)
    prev, out = g, 'Out'
graph = f'''
  <Element>
   <header>
    <guid value="{GRAPH}"/>
    <scope_guid value="{ACTIVE}"/>
    <name value="OnPropHunt_HideOwnTimer"/>
    <type value="signal_receiver"/>
    <context_guid value="{TIMER}"/>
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
assert s.count('\n </timers>') == 1 and s.count('</Element></graphs>') == 1
k = s.find('\n </timers>') + 1
s = s[:k] + timer + s[k:]
k = s.find('</graphs>')
s = s[:k] + graph + s[k:]
open(sys.argv[2], 'w', encoding='utf-8', newline='').write(s)
print('ok', len(PROPS), 'props, period', period)
