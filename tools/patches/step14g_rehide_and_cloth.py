"""step14g (sur step14e, remplace step14f). Deux causes prouvees par captures le 21/12 :
(A) le joueur voyait son propre objet : ViewOn arrive au client AVANT le Show recopie du serveur, donc le Show gagne.
    -> machine serveur Server_PropView : Off -> (Disguise) Wait 0,25 s -> Send (SendSignalAction ViewOn) 1 s -> Wait...
       et Local_PropView alterne Mine <-> Mine2 a chaque ViewOn (chaque entree recache l'objet).
(B) tissu rouge : collision_proxy_players est « nodraw » sur le corps mais les tissus simules (vertex cloth) l'affichent.
    -> materiau du corps = lens_optics du moteur : ni corps ni tissu ne s'affichent.
Usage : python step14g_rehide_and_cloth.py <entree = step14e> <sortie>"""
import sys
import xml.etree.ElementTree as ET
s = open(sys.argv[1], encoding='utf-8').read()
P = '7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d'
def G(n): return P + '%04x' % n
def sub(txt, a, b):
    assert txt.count(a) == 1, (txt.count(a), a[:80]); return txt.replace(a, b)
DIS, UNDIS, ON, OFFS = G(0x2e10), G(0x2e11), G(0x3560), G(0x3561)
SM, GR, BEG, S_OFF, S_WAIT, S_SEND = (G(0x3800 + i) for i in range(6))
N_OFF, N_WAIT, N_SEND, T_WAIT, T_SEND, ACT = (G(0x3810 + i) for i in range(6))
IDLE_N, MINE_N, MINE2, MINE2_N = G(0x3551), G(0x3506), G(0x3508), G(0x3590)
for g in (SM, GR, BEG, S_OFF, S_WAIT, S_SEND, N_OFF, N_WAIT, N_SEND, T_WAIT, T_SEND, ACT, MINE2_N): assert g not in s, g

# (B) materiau du corps
i = s.index('<name value="PropHunt_InvisibleBody"/>'); k = '<materialFileName value="objects/default/collision/collision_proxy_players.mtl"/>'
j = s.index(k, i); assert j - i < 700
s = s[:j] + '<materialFileName value="%ENGINE%/EngineAssets/Materials/lens_optics"/>' + s[j + len(k):]

# (A) machine serveur
s = sub(s, ' </state_machines>', f'''  <state_machine>
   <elementType value="StateMachine"/>
   <extensions />
   <guid value="{SM}"/>
   <scope_guid value="{G(0x2e03)}"/>
   <name value="Server_PropView"/>
   <lifetime value="persistent"/>
   <contextGUID value=""/>
   <transition_graph_guid value="{GR}"/>
   <netType value="server"/>
   <partnerGUID value=""/>
  </state_machine>
 </state_machines>''')
def state(g, n): return f'''  <state>
   <elementType value="State"/>
   <extensions />
   <guid value="{g}"/>
   <scope_guid value="{SM}"/>
   <name value="{n}"/>
   <partnerGUID value=""/>
  </state>
'''
s = sub(s, '\n </states>', '\n' + state(S_OFF, 'Off') + state(S_WAIT, 'Wait') + state(S_SEND, 'Send') + ' </states>')
def timer(g, sc, n, sec): return f'''  <timer>
   <elementType value="Timer"/>
   <extensions />
   <guid value="{g}"/>
   <scope_guid value="{sc}"/>
   <name value="{n}"/>
   <timer>
    <units value="Seconds"/>
    <seconds value="{sec}"/>
   </timer>
   <flags>
    <AutoStart value="true"/>
    <Repeat value="false"/>
   </flags>
  </timer>
'''
s = sub(s, '\n </timers>', '\n' + timer(T_WAIT, S_WAIT, 'PropHunt_ViewWait', '0.25') + timer(T_SEND, S_SEND, 'PropHunt_ViewAgain', '1') + ' </timers>')
s = sub(s, '\n </action_instances>', f'''
  <action_instance>
   <guid value="{ACT}"/>
   <scope_guid value="{S_SEND}"/>
   <name value="PropHunt_ViewOnAgain"/>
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
 </action_instances>''')
def out(n, g): return f'''        <Element>
         <name value="{n}"/>
         <guid value="{g}"/>
        </Element>
'''
def node(g, ref, n, x, y, outs): return f'''     <Element>
      <header>
       <guid value="{g}"/>
       <type value="state"/>
       <context_guid value=""/>
       <ref_guid value="{ref}"/>
       <pos>
        <Element value="{x}"/>
        <Element value="{y}"/>
       </pos>
      </header>
      <detail>
       <nodeName value="{n}"/>
       <debugLabel value=""/>
       <stateOutputs>
{''.join(out(*o) for o in outs)}       </stateOutputs>
      </detail>
     </Element>
'''
def link(a, o, b): return f'''     <Element>
      <src_node_guid value="{a}"/>
      <src_output_name value="{o}"/>
      <dst_node_guid value="{b}"/>
      <dst_input_name value="Select"/>
     </Element>
'''
U = ('PropHunt_Undisguise', UNDIS)
graph = f'''
  <Element>
   <header>
    <guid value="{GR}"/>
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
     <Element>
      <header>
       <guid value="{BEG}"/>
       <type value="begin_state"/>
       <context_guid value=""/>
       <ref_guid value=""/>
       <pos>
        <Element value="0"/>
        <Element value="0"/>
       </pos>
      </header>
      <detail>
       <nodeName value="Server_PropView"/>
       <debugLabel value=""/>
      </detail>
     </Element>
{node(N_OFF, S_OFF, 'Off', 200, 0, [('PropHunt_Disguise', DIS)])}{node(N_WAIT, S_WAIT, 'Wait', 450, 0, [('PropHunt_ViewWait', T_WAIT), U])}{node(N_SEND, S_SEND, 'Send', 700, 0, [('PropHunt_ViewAgain', T_SEND), U])}    </nodes>
    <links>
{link(BEG, 'Out', N_OFF)}{link(N_OFF, 'PropHunt_Disguise', N_WAIT)}{link(N_WAIT, 'PropHunt_ViewWait', N_SEND)}{link(N_SEND, 'PropHunt_ViewAgain', N_WAIT)}{link(N_WAIT, U[0], N_OFF)}{link(N_SEND, U[0], N_OFF)}    </links>
   </detail>
  </Element>'''
# client : Mine <-> Mine2
i = s.index('<guid value="%s"/>' % G(0x3501), s.index('<graphs>')); e = s.index('\n  </Element>', i)
g = s[i:e]
m = g.index('<guid value="%s"/>' % MINE_N); q = g.index('       </stateOutputs>', m)
g = g[:q] + out('PropHunt_ViewOn', ON) + g[q:]
g = sub(g, '\n    </nodes>', '\n' + node(MINE2_N, MINE2, 'Mine2', 900, -100, [U, ('PropHunt_ViewOff', OFFS), ('PropHunt_ViewOn', ON)]) + '    </nodes>')
g = sub(g, '\n    </links>', '\n' + link(MINE_N, 'PropHunt_ViewOn', MINE2_N) + link(MINE2_N, 'PropHunt_ViewOn', MINE_N) + link(MINE2_N, U[0], IDLE_N) + link(MINE2_N, 'PropHunt_ViewOff', IDLE_N) + '    </links>')
s = s[:i] + g + s[e:]
assert s.count('</Element></graphs>') == 1
k = s.index('</graphs>'); s = s[:k] + graph + s[k:]
ET.fromstring(s.encode('utf-8'))
open(sys.argv[2], 'w', encoding='utf-8', newline='').write(s)
print('xml ok')
